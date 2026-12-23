"""Fotos por cuadra: qué fachadas tienen referencia real, cuáles faltan y a cuál corresponde cada foto.

  python cuadras.py            fotos propias (../Fotos_calles) y las abiertas ya consultadas
  python cuadras.py --buscar   vuelve a consultar Wikimedia Commons, Panoramax y, si existe la variable de entorno MAPILLARY_TOKEN, Mapillary

Salida: Cuadras_plaza.md (informe) y Cuadras_plaza.svg (plano numerado, se abre en el navegador).
Una foto propia se asigna por el GPS y el rumbo que guarda el teléfono. Si no los trae, basta con que el nombre empiece por el número
de la fachada en el plano: 23.jpg, 23_puerta.jpg. Las fotos abiertas solo se listan con su autor y licencia; no se descargan.
"""
import json
import math
import os
import re
import struct
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

AQUI = Path(__file__).parent
FOTOS = AQUI.parent / 'Fotos_calles'
CACHE = AQUI / 'fotos_abiertas.json'
LAT, LON, RT = -29.905845, -71.25016, 6371008.8
ZONA = (-100, 330, 150, 492)            # x0, x1, y0, y1: plaza y cuadras que la rodean
AGENTE = {'User-Agent': 'asset-client/1.0'}


def a_xy(lat, lon):
    return -math.radians(lon - LON) * RT * math.cos(math.radians(LAT)), math.radians(lat - LAT) * RT


def a_geo(x, y):
    return LAT + math.degrees(y / RT), LON - math.degrees(x / RT / math.cos(math.radians(LAT)))


# ---------------------------------------------------------------- EXIF
def exif(f):
    """(lat, lon, rumbo) de un JPEG; None en lo que falte."""
    b = open(f, 'rb').read(400000)
    i = b.find(b'Exif\0\0')
    if b[:2] != b'\xff\xd8' or i < 0:
        return None, None, None
    b = b[i + 6:]
    o = '<' if b[:2] == b'II' else '>'
    tam = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8}

    def ifd(p):
        r = {}
        for k in range(struct.unpack_from(o + 'H', b, p)[0]):
            t, c, n = struct.unpack_from(o + 'HHI', b, p + 2 + 12 * k)
            q = p + 10 + 12 * k
            if tam.get(c, 1) * n > 4:
                q = struct.unpack_from(o + 'I', b, q)[0]
            r[t] = [b[q:q + n].split(b'\0')[0].decode('latin1')] if c == 2 else \
                [x / (y or 1) for x, y in (struct.unpack_from(o + 'II', b, q + 8 * j) for j in range(n))] if c == 5 else \
                list(struct.unpack_from(o + 'I', b, q)) if c == 4 else []
        return r
    try:
        g = ifd(ifd(struct.unpack_from(o + 'I', b, 4)[0]).get(0x8825, [0])[0])
        gr = lambda k: g[k][0] + g[k][1] / 60 + g[k][2] / 3600
        la, lo = gr(2) * (-1 if g[1][0] == 'S' else 1), gr(4) * (-1 if g[3][0] == 'W' else 1)
        return la, lo, (g.get(17) or [None])[0]
    except (KeyError, IndexError, struct.error):
        return None, None, None


# ---------------------------------------------------------------- fuentes abiertas
def pedir(u):
    for i in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=AGENTE), timeout=40))
        except Exception as e:
            err = e
            time.sleep(2 + 3 * i)
    print('sin respuesta:', urllib.parse.urlsplit(u).netloc, str(err)[:80])
    return {}


def limpio(s):
    return re.sub(r'\s+', ' ', re.sub('<[^>]*>', '', s or '')).strip()


def buscar():
    R = {}
    for x, y in ((0, 300), (0, 430), (110, 300), (110, 430), (230, 300), (230, 430)):
        la, lo = a_geo(x, y)
        q = dict(action='query', format='json', generator='geosearch', ggscoord='%f|%f' % (la, lo), ggsradius=120, ggslimit=200, ggsnamespace=6,
                 prop='imageinfo|coordinates', iiprop='url|extmetadata', iiextmetadatafilter='Artist|LicenseShortName', colimit=200)
        for p in pedir('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q)).get('query', {}).get('pages', {}).values():
            if 'coordinates' in p and 'imageinfo' in p:
                i, c = p['imageinfo'][0], p['coordinates'][0]
                m = i.get('extmetadata', {})
                R[p['title']] = dict(fuente='Commons', titulo=p['title'][5:], lat=c['lat'], lon=c['lon'], rumbo=None, url=i['descriptionurl'],
                                     autor=limpio(m.get('Artist', {}).get('value')), licencia=m.get('LicenseShortName', {}).get('value', ''))
        time.sleep(.5)
    la0, lo0 = a_geo(ZONA[1], ZONA[2])
    la1, lo1 = a_geo(ZONA[0], ZONA[3])
    for f in pedir('https://api.panoramax.xyz/api/search?limit=500&bbox=%f,%f,%f,%f' % (lo0, la0, lo1, la1)).get('features', []):
        lo, la = f['geometry']['coordinates'][:2]
        p = f.get('properties', {})
        R[f['id']] = dict(fuente='Panoramax', titulo=f['id'], lat=la, lon=lo, rumbo=p.get('view:azimuth'), url='https://panoramax.xyz/#focus=pic&pic=' + f['id'],
                          autor=(f.get('providers') or [{}])[0].get('name', ''), licencia=p.get('license', ''))
    clave = os.environ.get('MAPILLARY_TOKEN')
    if clave:
        n = 3
        for i in range(n):
            for j in range(n):
                q = dict(access_token=clave, fields='id,computed_geometry,geometry,compass_angle,creator', limit=2000,
                         bbox=','.join('%f' % v for v in (lo0 + (lo1 - lo0) * i / n, la0 + (la1 - la0) * j / n, lo0 + (lo1 - lo0) * (i + 1) / n, la0 + (la1 - la0) * (j + 1) / n)))
                for p in pedir('https://graph.mapillary.com/images?' + urllib.parse.urlencode(q)).get('data', []):
                    lo, la = (p.get('computed_geometry') or p['geometry'])['coordinates']
                    R['m' + p['id']] = dict(fuente='Mapillary', titulo=p['id'], lat=la, lon=lo, rumbo=p.get('compass_angle'), url='https://www.mapillary.com/app/?pKey=' + p['id'],
                                            autor=(p.get('creator') or {}).get('username', ''), licencia='CC BY-SA 4.0')
    else:
        print('Mapillary omitido: no hay variable de entorno MAPILLARY_TOKEN')
    if R:
        CACHE.write_text(json.dumps(sorted(R.values(), key=lambda r: (r['fuente'], r['titulo'])), ensure_ascii=False, indent=0), encoding='utf8')


# ---------------------------------------------------------------- fachadas
def frentes():
    """Una entrada por edificio con cara a la calle: número, calle, caras, fuente."""
    import aguirre_faro as g
    import ciudad
    import fachadas
    import plaza_armas
    g.nivel(None)
    ciudad.PLAZAS.update({v['id']: g.limpiar(v['p'], .15) for v in g.VIAS if v['id'] in plaza_armas.PLAZOLETAS})
    g.calles()
    x0, x1, y0, y1 = ZONA
    cerca = lambda p: x0 - 90 < p[0][0] < x1 + 90 and y0 - 90 < p[0][1] < y1 + 90
    ciudad.preparar([v for v in fachadas.vias(g.VIAS) if cerca(v['p'])], [p for p in g.D['edificios'] if cerca(p)], lambda x: None, plaza_armas.PROPIOS | fachadas.PROPIOS)
    calles = [(v['t']['name'], v['p']) for v in g.VIAS if v['t'].get('highway') and v['t'].get('name') and any(x0 - 60 < q[0] < x1 + 60 and y0 - 60 < q[1] < y1 + 60 for q in v['p'])]

    def calle(x, y):
        return min((min(ciudad._a_tramo(x, y, a, b) for a, b in zip(p, p[1:])), n) for n, p in calles)[1]
    R = []
    for E in ciudad.edif:
        cx, cy = E['c']
        if not (x0 < cx < x1 and y0 < cy < y1) or E['A'] < 45:
            continue
        p = g.limpiar(E['p'], .12)
        C = [plaza_armas.Cara(b, a) for a, b in zip(p, p[1:] + p[:1])]
        F = [c for c in C if c.L > 2.5 and fachadas.tipo(c, E['i']) == 'calle']
        if not F:
            continue
        f = max(F, key=lambda c: c.L)
        e = fachadas.CATALOGO.get(E['id'])
        hito = E['id'] in plaza_armas.PROPIOS
        R.append(dict(id=E['id'], p=p, c=E['c'], caras=F, calle=calle(*f.P(f.L / 2, 0, 6)[:2]), nom=(e or {}).get('nom') or E['t'].get('name') or 'Sin nombre',
                      fuente=e['fuente'] if e else 'Fotos (Referencias_centro.md)' if hito else '', fotos=[], abiertas=[]))
    R.sort(key=lambda r: (r['calle'], round(r['c'][1] if r['calle'] in ('Balmaceda', 'Los Carrera', 'Manuel Antonio Matta') else r['c'][0])))
    for i, r in enumerate(R, 1):
        r['n'] = i
        r['estado'] = 'real' if r['fuente'] and r['fuente'] != 'OSM' and 'borde' not in r['fuente'] else 'interpretada' if r['fuente'] else 'generica'
    return R


def asignar(R, x, y, rumbo):
    """Fachada que mira la cámara: la primera que corta el rumbo; sin rumbo, la más cercana."""
    mejor = None
    for r in R:
        for c in r['caras']:
            if rumbo is not None:
                g = math.radians(rumbo)
                d = (-math.sin(g), math.cos(g))              # x crece hacia el oeste
                k = d[0] * c.n[0] + d[1] * c.n[1]
                if k > -.25:
                    continue
                s = ((c.a[0] - x) * c.n[0] + (c.a[1] - y) * c.n[1]) / k
                t = (x + d[0] * s - c.a[0]) * c.u[0] + (y + d[1] * s - c.a[1]) * c.u[1]
                if not (.5 < s < 45 and -1 < t < c.L + 1):
                    continue
            else:
                t = max(0, min(c.L, (x - c.a[0]) * c.u[0] + (y - c.a[1]) * c.u[1]))
                s = math.dist((x, y), c.P(t, 0)[:2])
                if s > 22:
                    continue
            if mejor is None or s < mejor[0]:
                mejor = (s, r)
    return mejor and mejor[1]


def plano(R):
    x0, x1, y0, y1 = ZONA
    e = 3.2
    P = lambda q: '%.1f,%.1f' % ((x1 - q[0]) * e, (y1 - q[1]) * e)
    col = dict(real='#4f9d69', interpretada='#e0b040', generica='#cf5b4b')
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -60 %d %d" font-family="Arial">' % ((x1 - x0) * e, (y1 - y0) * e + 60),
         '<rect y="-60" width="100%" height="110%" fill="#f4f1ea"/><text x="10" y="-34" font-size="22">Fachadas de la Plaza de Armas y sus alrededores (norte arriba)</text>']
    for i, (k, t) in enumerate((('real', 'modelada con foto'), ('interpretada', 'planta real, aspecto supuesto'), ('generica', 'falta foto'))):
        s.append('<rect x="%d" y="-22" width="16" height="16" fill="%s"/><text x="%d" y="-9" font-size="15">%s</text>' % (10 + i * 270, col[k], 32 + i * 270, t))
    for r in R:
        s.append('<polygon points="%s" fill="%s" stroke="#333" stroke-width=".8"/>' % (' '.join(P(q) for q in r['p']), col[r['estado']]))
    for r in R:
        x, y = P(r['c']).split(',')
        s.append('<text x="%s" y="%s" font-size="14" font-weight="bold" text-anchor="middle" dy="5" fill="#111">%d</text>' % (x, y, r['n']))
    vistas = set()
    for r in R:
        if r['calle'] not in vistas:
            vistas.add(r['calle'])
            c = max(r['caras'], key=lambda c: c.L)
            x, y = P(c.P(c.L / 2, 0, 6)[:2]).split(',')
            g = -90 if abs(c.n[0]) > .7 else 0
            s.append('<text x="%s" y="%s" font-size="13" fill="#335" text-anchor="middle" transform="rotate(%d %s %s)">%s</text>' % (x, y, g, x, y, r['calle']))
    (AQUI / 'Cuadras_plaza.svg').write_text('\n'.join(s + ['</svg>']), encoding='utf8')


def informe(R, sueltas):
    n = {k: sum(r['estado'] == k for r in R) for k in ('real', 'interpretada', 'generica')}
    tx = dict(real='Con referencia', interpretada='**Aspecto supuesto**', generica='**Falta foto**')
    L = ['# Fachadas por cuadra: Plaza de Armas y alrededores', '',
         'Generado por `cuadras.py`. El número de cada fachada está en `Cuadras_plaza.svg` (ábrelo en el navegador).', '',
         '| Estado | Edificios |', '|---|---|', '| Modelados con foto real | %d |' % n['real'], '| Planta real, aspecto supuesto | %d |' % n['interpretada'], '| Genéricos, falta foto | %d |' % n['generica'], '',
         '## Cómo sacar las fotos que faltan', '',
         '1. Activa la ubicación en la cámara del teléfono.',
         '2. Desde la vereda de enfrente, una foto por fachada, de frente, horizontal, con el edificio completo desde el suelo hasta el techo.',
         '3. Otra de la puerta o vitrina y una tercera del remate si tiene adornos. Mejor temprano o nublado, con poca gente y sin contraluz.',
         '4. Copia los originales a `Unreal/Fotos_calles/`. Por WhatsApp se pierde el GPS; en ese caso empieza el nombre con el número del plano: `23.jpg`, `23_puerta.jpg`.',
         '5. Ejecuta `python cuadras.py`: asigna cada foto a su edificio y actualiza esta lista.', '',
         'Esa carpeta no se sube al repositorio, porque las fotos pueden mostrar personas y patentes.', '']
    for calle in dict.fromkeys(r['calle'] for r in R):
        L += ['## ' + calle, '', '| N.º | Edificio | Estado | Referencia | Fotos propias | Fotos abiertas cerca |', '|---|---|---|---|---|---|']
        for r in R:
            if r['calle'] == calle:
                L.append('| %d | %s | %s | %s | %s | %s |' % (r['n'], r['nom'], tx[r['estado']], r['fuente'] or '—', ', '.join(r['fotos']) or '—', len(r['abiertas']) or '—'))
        L.append('')
    if sueltas:
        L += ['## Fotos propias sin asignar', '', 'Sin GPS útil ni número en el nombre:', ''] + ['- `%s`' % s for s in sueltas] + ['']
    (AQUI / 'Cuadras_plaza.md').write_text('\n'.join(L), encoding='utf8')
    return n


if __name__ == '__main__':
    if '--buscar' in sys.argv or not CACHE.exists():
        buscar()
    R = frentes()
    abiertas = json.loads(CACHE.read_text(encoding='utf8')) if CACHE.exists() else []
    for a in abiertas:
        r = asignar(R, *a_xy(a['lat'], a['lon']), a['rumbo'])
        if r:
            r['abiertas'].append(a['titulo'])
    FOTOS.mkdir(exist_ok=True)
    if not (FOTOS / '.gitignore').exists():
        (FOTOS / '.gitignore').write_text('*\n!.gitignore\n', encoding='utf8')
    sueltas, propias = [], 0
    num = {r['n']: r for r in R}
    for f in sorted(FOTOS.rglob('*')):
        if f.suffix.lower() not in ('.jpg', '.jpeg', '.png', '.heic', '.webp'):
            continue
        propias += 1
        m = re.match(r'(\d{1,3})(?=[_ .\-(])', f.name)
        r = num.get(int(m.group(1))) if m else None
        if not r and f.suffix.lower() in ('.jpg', '.jpeg'):
            la, lo, g = exif(f)
            r = asignar(R, *a_xy(la, lo), g) if la else None
        if r:
            r['fotos'].append(f.name)
        else:
            sueltas.append(f.name)
    plano(R)
    print(informe(R, sueltas), 'abiertas', len(abiertas), {k: sum(a['fuente'] == k for a in abiertas) for k in {a['fuente'] for a in abiertas}}, 'propias', propias, 'sin asignar', len(sueltas))
