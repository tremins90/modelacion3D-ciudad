"""Reúne en ciudad.json los datos abiertos de la zona: calles, edificios y relieve.

Uso: python datos_reales.py <carpeta de caché>
- OpenStreetMap (ODbL), por Overpass: osm_ancho.json
- Overture Maps Foundation: edificios de Google Open Buildings (CC BY 4.0 / ODbL): overture.json.
  Se obtiene con DuckDB (pip install duckdb); solo se consulta si falta en la caché.
- Terrain Tiles de Mapzen/AWS: relieve en formato terrarium.
Coordenadas en metros con origen en Balmaceda y Francisco de Aguirre: x al oeste, y al norte.
"""
import json
import math
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

LAT, LON, R = -29.905845, -71.25016, 6371008.8
CAJA = (-29.9165, -71.2765, -29.8950, -71.2460)
H = {'User-Agent': 'asset-client/1.0'}
AQUI = Path(__file__).resolve().parent
CLAVES = ('highway', 'building', 'building:levels', 'landuse', 'leisure', 'natural', 'amenity', 'barrier', 'railway', 'man_made',
          'historic', 'tourism', 'shop', 'name', 'lanes', 'tunnel', 'area', 'artwork_type', 'sport', 'oneway', 'height', 'bridge', 'layer')


def xy(la, lo):
    return (round(-(lo - LON) * math.pi / 180 * R * math.cos(math.radians(LAT)), 2), round((la - LAT) * math.pi / 180 * R, 2))


def abrir(u, d=None):
    return urllib.request.urlopen(urllib.request.Request(u, d, H), timeout=90).read()


def osm(cache):
    f = cache / 'osm_ancho.json'
    if not f.exists():
        c = ','.join(map(str, CAJA))
        k = ''.join('way["%s"](%s);' % (t, c) for t in CLAVES[:2] + CLAVES[3:13]) + ''.join(
            'relation["%s"](%s);' % (t, c) for t in ('building', 'leisure', 'landuse')) + ''.join(
            'node["%s"](%s);' % (t, c) for t in ('natural', 'highway', 'historic', 'tourism', 'shop', 'amenity', 'man_made'))
        f.write_bytes(abrir('https://overpass-api.de/api/interpreter', urllib.parse.urlencode(
            dict(data='[out:json][timeout:80];(%s);out body;>;out skel qt;' % k)).encode()))
    E = json.loads(f.read_text(encoding='utf8'))['elements']
    N = {e['id']: xy(e['lat'], e['lon']) for e in E if e['type'] == 'node'}
    corta = lambda t: {k: v for k, v in t.items() if k in CLAVES}
    vias, W = [], {}
    for e in E:
        if e['type'] == 'way' and (e.get('tags') or e['id'] not in W):
            W[e['id']] = dict(id=e['id'], t=corta(e.get('tags', {})), p=[N[n] for n in e['nodes'] if n in N])
    for e in E:
        if e['type'] == 'relation':
            for m in e['members']:
                if m['type'] == 'way' and m.get('role') == 'outer' and m['ref'] in W and len(W[m['ref']]['p']) > 3 \
                        and W[m['ref']]['p'][0] == W[m['ref']]['p'][-1]:
                    W[m['ref']]['t'] = {**corta(e.get('tags', {})), **W[m['ref']]['t']}
    for w in W.values():
        if w['t'].get('natural') == 'coastline':
            w['p'] = [p for p in w['p'] if abs(p[1]) < 5200]
        if w['t'] and len(w['p']) > 1:
            vias.append(w)
    nodos = [dict(id=e['id'], t=corta(e['tags']), p=N[e['id']]) for e in E if e['type'] == 'node' and e.get('tags')]
    return vias, nodos


def edificios(cache):
    """Solo los de Google: los de OSM ya vienen en las vías, con sus etiquetas."""
    f = cache / 'overture.json'
    if not f.exists():
        import duckdb
        x = abrir('https://overturemaps-us-west-2.s3.amazonaws.com/?list-type=2&prefix=release/&delimiter=/').decode()
        v = sorted(set(re.findall(r'release/([0-9][^/<]+)/', x)))[-1]
        c = duckdb.connect()
        c.execute("INSTALL httpfs;LOAD httpfs;INSTALL spatial;LOAD spatial;SET s3_region='us-west-2';SET memory_limit='1200MB'")
        c.execute(f"""COPY (SELECT ST_AsGeoJSON(geometry) g, sources[1].dataset ds, sources[1].confidence cf FROM read_parquet(
            's3://overturemaps-us-west-2/release/{v}/theme=buildings/type=building/*') WHERE bbox.xmin>{CAJA[1]} AND bbox.xmax<{CAJA[3]}
            AND bbox.ymin>{CAJA[0]} AND bbox.ymax<{CAJA[2]}) TO '{f.as_posix()}' (ARRAY true)""")
    r = []
    for o in json.loads(f.read_text(encoding='utf8')):
        if o['ds'].startswith('Google'):
            g = json.loads(o['g']) if isinstance(o['g'], str) else o['g']
            for pol in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
                r.append([xy(a[1], a[0]) for a in pol[0][:-1]])
    return r


def relieve(cache):
    """Malla de 40 m suavizada y referida al cruce (0). Desde x=2250 queda pareja: explanada, playa y mar."""
    z = 14
    n = 2 ** z * 256
    D = {}

    def h(x, y):
        la, lo = LAT + math.degrees(y / R), LON - math.degrees(x / (R * math.cos(math.radians(LAT))))
        a, b = (lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
        i, j = int(a), int(b)
        k = (i // 256, j // 256)
        if k not in D:
            f = cache / ('relieve_%d_%d_%d.png' % (z, *k))
            if not f.exists():
                f.write_bytes(abrir('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png' % (z, *k)))
            D[k] = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                  capture_output=True, check=True).stdout
        q = ((j % 256) * 256 + i % 256) * 3
        t = D[k]
        return t[q] * 256 + t[q + 1] + t[q + 2] / 256 - 32768
    paso, x0, y0, nx, ny = 40, -600, -1200, 74, 61
    M = [[h(x0 + i * paso, y0 + j * paso) for i in range(nx)] for j in range(ny)]
    g = [math.exp(-(k * paso / 85) ** 2 / 2) for k in range(-6, 7)]

    def pasada(A):
        r = []
        for f in A:
            m = len(f)
            r.append([sum(w * f[min(m - 1, max(0, i + k - 6))] for k, w in enumerate(g)) / sum(g) for i in range(m)])
        return r
    M = pasada(M)
    M = list(map(list, zip(*pasada(list(map(list, zip(*M)))))))
    s = lambda t: (lambda k: k * k * (3 - 2 * k))(max(0, min(1, t)))
    cero = M[30][15]
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * paso, y0 + j * paso
            d = math.hypot(max(-85 - x, 0, x - 80), max(-95 - y, 0, y - 90))
            v = (M[j][i] - cero) * s(d / 110)
            k = s((x - 2120) / 120)
            M[j][i] = round(v * (1 - k) - 24.0 * k, 3)
    return dict(paso=paso, x0=x0, y0=y0, h=M)


if __name__ == '__main__':
    c = Path(sys.argv[1])
    vias, nodos = osm(c)
    e = edificios(c)
    r = relieve(c)
    (AQUI / 'ciudad.json').write_text(json.dumps(dict(
        credito='© OpenStreetMap contributors (ODbL); Google Open Buildings (CC BY 4.0) vía Overture Maps; Terrain Tiles (AWS/Mapzen)',
        vias=vias, nodos=nodos, edificios=e, relieve=r), ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    print(len(vias), 'vías', len(nodos), 'nodos', len(e), 'edificios')
    print('perfil de la avenida', [r['h'][30][i] for i in range(0, 74, 4)])
