"""Genera la avenida Francisco de Aguirre y su entorno, desde el cruce de Balmaceda hasta el Faro y el mar.

Entrada: ciudad.json (calles, edificios y relieve reales; ver datos_reales.py). Salida: MyProject/SourceArt/Faro con los GLB
por tramos y colocacion.json con las instancias. Uso: python aguirre_faro.py
"""
import array
import json
import math
import random
from pathlib import Path

import ciudad
import faro
import objetos
import fachadas
import plaza_armas
import vehiculos
from malla import (alt, anillo, caja, cinta, dentro, exportar, grupo, limpiar, losa_fina, mallas, nivel, plano, quad, quad_uv, relieve, tubo)

AQUI = Path(__file__).resolve().parent
SAL = AQUI.parent / 'MyProject/SourceArt/Faro'
SAL.mkdir(parents=True, exist_ok=True)
D = json.loads((AQUI / 'ciudad.json').read_text(encoding='utf8'))
VIAS, NODOS = D['vias'], D['nodos']
relieve(D['relieve'])
rng = random.Random(1950)
INI, FIN = 39.0, 2275.0
TRAMO = 230.0
inst = {}
PRADOS = []
rotulos = []


def poner(obj, x, y, h=0.0, yaw=0.0, esc=1.0):
    inst.setdefault(obj, []).append([round(x, 2), round(y, 2), round(h + alt(x, y), 3), round(yaw, 1), round(esc, 3)])


def tramo(x):
    return max(0, int((x - INI) // TRAMO))


# ---------------------------------------------------------------- ejes de la avenida
def eje_osm(norte):
    pts = {}
    for v in VIAS:
        t = v['t']
        if t.get('highway') != 'primary' or 'Aguirre' not in t.get('name', ''):
            continue
        for x, y in v['p']:
            if 380 < x < 2279 and (y > .0162 * x - 2 + (4 if x < 1200 else 0)) == norte:
                pts[x] = y
    return sorted(pts.items())


EJE = {n: eje_osm(n) for n in (True, False)}


def interp(L, x):
    if x <= L[0][0]:
        return L[0][1]
    for (a, b), (c, d) in zip(L, L[1:]):
        if x <= c:
            return b + (d - b) * (x - a) / (c - a)
    return L[-1][1]


def suave(x, a, b):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def N(x):
    return (13.52 + .013 * (x - 148)) * (1 - suave(x, 432, 500)) + interp(EJE[True], x) * suave(x, 432, 500)


def S(x):
    return (-14.2 + .0066 * x) * (1 - suave(x, 432, 500)) + interp(EJE[False], x) * suave(x, 432, 500)


def media(x):
    """Semiancho de calzada: 5,03 m en el tramo antiguo y 4,1 m después de la Ruta 5."""
    return 5.03 - .93 * suave(x, 640, 740)


def C(x):
    return (N(x) + S(x)) / 2


# Cruces del bandejón según los enlaces de OSM (inicio, fin).
CRUCES = [(622, 640), (668, 692), (832, 858), (918, 939), (1303, 1316), (1409, 1421), (1516, 1527), (1618, 1629),
          (1721, 1733), (1825, 1836), (1926, 1937), (2030, 2041), (2133, 2144)]


def cruces_centro():
    """Calles que atraviesan el bandejón entre Balmaceda y la Ruta 5, según el trazado de OSM."""
    r = []
    for v in VIAS:
        t = v['t']
        if t.get('highway') not in ('residential', 'tertiary', 'secondary', 'unclassified', 'living_street', 'trunk', 'primary', 'primary_link', 'service') \
                or 'Aguirre' in t.get('name', ''):
            continue
        for a, b in zip(v['p'], v['p'][1:]):
            fa, fb = a[1] - C(a[0]), b[1] - C(b[0])
            if fa * fb <= 0 and abs(fa - fb) > 1:
                x = a[0] + (b[0] - a[0]) * fa / (fa - fb)
                if 50 < x < 615:
                    r.append([x - 5.2, x + 5.2])
    r.sort()
    u = []
    for a, b in r:
        if u and a < u[-1][1] + 6:
            u[-1][1] = max(b, u[-1][1])
        else:
            u.append([a, b])
    return [tuple(q) for q in u]


CRUCES = cruces_centro() + CRUCES


def tramos(a, b, cortes):
    r = []
    for c, d in sorted(cortes):
        if d <= a or c >= b:
            continue
        if c > a:
            r.append((a, c))
        a = max(a, d)
    if a < b:
        r.append((a, b))
    return r


def banda(mat, a, b, y0, y1, h, canto=None, paso=8.0):
    """Superficie entre dos funciones y0(x) < y1(x)."""
    n = max(1, math.ceil((b - a) / paso))
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        grupo_x(mat, p)
        quad(mat, (p, y0(p), h), (q, y0(q), h), (q, y1(q), h), (p, y1(p), h), (0, 0, 1))
        if canto:
            for f, s in ((y0, -1), (y1, 1)):
                quad(canto, (p, f(p), 0), (q, f(q), 0), (q, f(q), h), (p, f(p), h), (0, s, 0))
    if canto:
        for x, s in ((a, -1), (b, 1)):
            quad(canto, (x, y0(x), 0), (x, y1(x), 0), (x, y1(x), h), (x, y0(x), h), (s, 0, 0))


_capa = ['Vial']


def capa(n):
    _capa[0] = n


def grupo_x(mat, x):
    nombre = 'Pintura' if mat.startswith('Pintura') else _capa[0]
    grupo('%s_%02d' % (nombre, tramo(x)))


# ---------------------------------------------------------------- calles y entradas
ANCHO = dict(trunk=11, trunk_link=6, primary=8, secondary=8, tertiary=8, residential=7, living_street=5.5,
             unclassified=7, service=4.5, pedestrian=4, footway=2, cycleway=2.2, path=1.6, track=3, steps=2)
entradas = {True: [], False: []}


CALLES = []          # (id, ancho, trazo) de las calles con frente de casas


def calles():
    """Todas las vías de OSM: calzada, veredas con solera, demarcación y línea férrea."""
    lista = []
    for v in VIAS:
        t, p = v['t'], [tuple(q) for q in v['p']]
        h = t.get('highway')
        if h not in ANCHO or t.get('tunnel') or t.get('area') == 'yes' or (h == 'pedestrian' and p[0] == p[-1]):
            continue
        av = h in ('primary', 'primary_link') and ('Aguirre' in t.get('name', '') or h == 'primary_link')
        if av and max(q[0] for q in p) > -30:
            p = [q for q in p if q[0] < -44]
            if len(p) < 2:
                continue
        if h in ('footway', 'cycleway', 'path', 'steps') and all(INI - 5 < q[0] < 2290 and S(q[0]) - 9 < q[1] < N(q[0]) + 9 for q in p):
            continue
        w = ANCHO[h]
        mitad = p[len(p) // 2]
        peatonal = h in ('living_street', 'pedestrian') and ciudad.historico(*mitad, 140)
        if peatonal:
            w = 7.2 if h == 'living_street' else w
            ciudad.PEATONAL.add(v['id'])
        if h in ('footway', 'path', 'steps') and all(ciudad.en_plazas(*q) for q in p[1:-1] or p):
            continue
        if t.get('lanes', '').isdigit() and h in ('trunk', 'primary', 'tertiary', 'residential', 'secondary'):
            w = max(w, 3.4 * int(t['lanes']) + .8)
        for q in (p[0], p[-1]):
            for n in (True, False):
                if h not in ('footway', 'cycleway', 'path', 'steps', 'pedestrian', 'track') and INI < q[0] < FIN \
                        and abs(q[1] - (N if n else S)(q[0])) < 6:
                    entradas[n].append((q[0], w if h != 'service' else 0))
        p2 = []
        for a, b in zip(p, p[1:]):
            m = max(1, int(math.dist(a, b) / 10))
            p2 += [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(m)]
        p2.append(p[-1])

        def libre(q):
            if not (-558 < q[0] < 2310 and -1118 < q[1] < 1118) or ciudad.en_cruce(*q, -1):
                return False
            return not (INI < q[0] < 2284 and S(q[0]) - media(q[0]) + .4 < q[1] < N(q[0]) + media(q[0]) - .4)
        trozo, trozos = [], []
        for q in p2 + [None]:
            if q is not None and libre(q):
                trozo.append(q)
                continue
            if len(trozo) > 1:
                trozos.append(trozo)
            trozo = []
        for q in trozos:
            lista.append((v['id'], h, w, q, t))
            if h not in ('footway', 'path', 'track', 'steps', 'cycleway'):
                ciudad.marcar_calle(q, w)
    ant = nivel(None)
    capa('Vial')
    for k, (vid, h, w, p, t) in enumerate(lista):
        z = .062 + (k % 9) * .002 + (.012 if w >= 7 else 0)
        mat = {'footway': 'Vereda', 'path': 'Tierra', 'track': 'Tierra', 'steps': 'Vereda', 'pedestrian': 'Vereda',
               'cycleway': 'Ciclovia'}.get(h, 'Asfalto')
        if vid in ciudad.PEATONAL:
            mat = 'BaldosaRoja'
        cx = sum(q[0] for q in p) / len(p)
        cy = sum(q[1] for q in p) / len(p)
        lejos = abs(cy - C(cx)) > 500 or cx < -200
        grupo_x(mat, cx)
        cinta(mat, p, w, z)
        if h in ('residential', 'living_street', 'unclassified', 'tertiary', 'secondary', 'primary') and w >= 5:
            CALLES.append((vid, w, p))
            for s in (-1, 1):
                o = s * (w / 2 + 1.1)
                f = []
                for a, b in zip(p, p[1:]):
                    L = math.dist(a, b) or 1
                    for i in range(max(1, int(L / 2.5))):
                        q = (a[0] + (b[0] - a[0]) * i * 2.5 / L, a[1] + (b[1] - a[1]) * i * 2.5 / L)
                        e = (q[0] - (b[1] - a[1]) / L * o, q[1] + (b[0] - a[0]) / L * o)
                        f.append((q, e))
                tr = []
                for q, e in f + [(None, None)]:
                    if q and not ciudad.hay_calle(*e) and not ciudad.en_cruce(*e) and not ciudad.en_plazas(*e) and libre(e):
                        tr.append(e)
                        continue
                    if len(tr) > 2:
                        tr = tr[::3 if len(tr) > 8 else 1] + [tr[-1]]
                        cinta('Vereda', tr, 2.2, z + .1, 'Solera')
                    tr = []
        if w >= 7 and not lejos and vid not in ciudad.PEATONAL:
            grupo_x('PinturaBlanca', cx)
            for a, b in zip(p, p[1:]):
                L = math.dist(a, b)
                if L > 6:
                    c = (a[0] + (b[0] - a[0]) * 3 / L, a[1] + (b[1] - a[1]) * 3 / L)
                    cinta('PinturaBlanca', [a, c], .12, z + .012)
    for v in VIAS:
        if v['t'].get('railway') == 'rail':
            p = [q for q in v['p'] if -558 < q[0] < 2280 and -1118 < q[1] < 1118 and not S(q[0]) - 6 < q[1] < N(q[0]) + 6]
            for a, b in zip(p, p[1:]):
                L = math.dist(a, b)
                if L > 160:
                    continue
                m = max(1, int(L / 12))
                q = [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(m + 1)]
                grupo_x('Balasto', a[0])
                cinta('Balasto', q, 3.4, .05)
                for o in (-.72, .72):
                    cinta('Riel', q, .07, .2, 'Riel', .05, desfase=o)
    nivel(ant)


def avenida():
    capa('Avenida')
    for f in (N, S):
        banda('Asfalto', INI, FIN + 14, lambda x: f(x) - media(x), lambda x: f(x) + media(x), .072)
        for x in range(int(INI) + 2, int(FIN) - 3, 7):
            if not any(a - 3 < x < b + 1 for a, b in CRUCES):
                banda('PinturaBlanca', x, x + 2.8, lambda q: f(q) - .06, lambda q: f(q) + .06, .083)
        for s in (-1, 1):
            for a, b in tramos(INI, FIN, CRUCES):
                banda('PinturaBlanca', a, b, lambda q: f(q) + s * (media(q) - .42) - .05,
                      lambda q: f(q) + s * (media(q) - .42) + .05, .082, paso=16)
    # Calzada que atraviesa el bandejón en cada cruce
    for a, b in CRUCES:
        banda('Asfalto', a, b, lambda x: S(x) + media(x) - .3, lambda x: N(x) - media(x) + .3, .066)
        for f in (N, S):
            for x in (a - 3.4, b + .8):
                for j in range(-4, 5):
                    y = f(x) + j * .9
                    if abs(j * .9) < media(x) - .4:
                        grupo_x('PinturaBlanca', x)
                        plano('PinturaBlanca', x, x + 2.6, y - .24, y + .24, .085)
    # Bandejón: pasto, paseo central de baldosa y ciclovías unidireccionales
    capa('Bandejon')
    for a, b in tramos(INI, FIN - 2, CRUCES):
        isla = 640 <= a < 668
        s0, n0 = (lambda x: S(x) + media(x)), (lambda x: N(x) - media(x))
        banda('Pasto', a, b, lambda x: s0(x) + .16, lambda x: n0(x) - .16, .19)
        for f, g in ((s0, lambda x: s0(x) + .16), (lambda x: n0(x) - .16, n0)):
            banda('Solera', a, b, f, g, .215, 'Solera')
        for x in (a, b - .16):
            banda('Solera', x, x + .16, s0, n0, .216, 'Solera')
        banda('Baldosa', a, b, lambda x: C(x) - 1.6, lambda x: C(x) + 1.6, .212)
        for s in (-1, 1):
            banda('Solera', a, b, lambda x: C(x) + s * 1.66 - .06, lambda x: C(x) + s * 1.66 + .06, .222)
        if a >= 690:
            banda('Ciclovia', a, b, lambda x: s0(x) + .9, lambda x: s0(x) + 2.5, .21)
            banda('Ciclovia', a, b, lambda x: n0(x) - 2.5, lambda x: n0(x) - .9, .21)
        if isla:
            continue
        # Mobiliario y arbolado
        x = a + 5
        i = 0
        while x < b - 4:
            if i % 3 == 0:
                poner('Obj_Luminaria', x, C(x) + 2.4, .2, 0)
            elif i % 3 == 1:
                s = 1 if (i // 3) % 2 else -1
                poner('Obj_Escano', x, C(x) - s * 2.15, .2, 0 if s > 0 else 180)
                poner('Obj_Basurero', x + 1.5, C(x) - s * 2.2, .2, 90)
            x += 9.5
            i += 1
        x = a + 3.5
        i = rng.randrange(3)
        while x < b - 3:
            for s in (-1, 1):
                borde = (n0(x) - C(x)) if s > 0 else (C(x) - s0(x))
                d = min(borde - (3.6 if a >= 690 else 2.2), 5.6)
                xx, yy = x + rng.uniform(-1, 1), C(x) + s * d
                if d > 2.6 and not any(math.dist((xx, yy), n['p']) < 5 for n in NODOS if n['t'].get('natural') == 'tree'):
                    obj = 'Obj_PalmaA' if (i % 4 == 0 and a > 690) else ('Obj_ArbolA' if rng.random() < .6 else 'Obj_ArbolB')
                    poner(obj, xx, yy, .15, rng.uniform(0, 360), rng.uniform(.78, 1.12))
                if rng.random() < .5:
                    poner('Obj_Arbusto', x + 4 + rng.uniform(-1, 1), C(x) + s * rng.uniform(2.6, max(2.7, d)), .17,
                          rng.uniform(0, 360), rng.uniform(.6, 1.2))
            i += 1
            x += 10.5
    # Veredas exteriores, interrumpidas en las calles que llegan
    capa('Vereda')
    for n, f, s in ((True, N, 1), (False, S, -1)):
        cortes = [(x - w / 2 - .8, x + w / 2 + .8) for x, w in entradas[n] if w]
        cortes += [(622, 640), (668, 692)]
        for a, b in tramos(INI, FIN + (0 if n else -2), cortes):
            if b - a < 1:
                continue

            def e(d):
                return lambda x: f(x) + s * (media(x) + d)
            lo, hi = (e(.16), e(3.8)) if s > 0 else (e(3.8), e(.16))
            banda('Vereda', a, b, lo, hi, .2, 'Solera')
            lo, hi = (e(0), e(.16)) if s > 0 else (e(.16), e(0))
            banda('SoleraAmarilla' if b - a < 60 else 'Solera', a, b, lo, hi, .212, 'Solera')
            x = a + 12
            while x < b - 6:
                poner('Obj_Luminaria', x, f(x) + s * (media(x) + .7), .2, 0, .92)
                x += 38


def cierres():
    """Muretes y rejas en los frentes sin edificio. Son una interpretación, OSM no los registra."""
    accesos = []
    for v in VIAS:
        if v['t'].get('highway') in ('service', 'footway', 'residential', 'tertiary', 'living_street', 'unclassified'):
            accesos += [tuple(q) for q in v['p']]
    for n, f, s in ((True, N, 1), (False, S, -1)):
        x = 60.0
        while x < 2262:
            d = media(x) + 4.6
            a, b = (x, f(x) + s * d), (x + 4, f(x + 4) + s * (media(x + 4) + 4.6))
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            ok = not any(abs(x + 2 - q) < w / 2 + 5 for q, w in entradas[n])
            ok = ok and not any(abs(q[0] - m[0]) < 5 and abs(q[1] - m[1]) < 6 for q in accesos)
            ok = ok and not any(ciudad.hay_edificio(m[0], m[1] + s * k) for k in (-1, 0, 1.5, 3, 5)) and not ciudad.hay_calle(*m)
            ok = ok and not any(p - 7 < x < q + 5 for p, q in CRUCES)
            if ok:
                grupo('Cierres_%02d' % tramo(x))
                ang = math.atan2(b[1] - a[1], b[0] - a[0])
                tipo = int(x // 92) % 3
                L = math.dist(a, b)
                if tipo == 0:
                    caja('MuroBlanco', *m, 0, L, .2, 2.0, ang)
                    caja('Teja', *m, 2.0, L, .42, .1, ang, base=True)
                else:
                    caja('Hormigon' if tipo == 1 else 'Piedra', *m, 0, L, .22, .55, ang)
                    for z in (.75, 1.85):
                        tubo('Metal', (*a, z), (*b, z), .022, lados=4)
                    for i in range(16):
                        t = i / 16
                        q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                        tubo('Metal', (*q, .55), (*q, 2.0), .012, lados=4)
                caja('Hormigon', *a, 0, .3, .3, 2.15, ang)
            x += 4


# ---------------------------------------------------------------- terreno, playa y mar
def via_del_mar(y):
    pts = sorted({(q[1], q[0]) for v in VIAS if v['t'].get('name') == 'Avenida del Mar' for q in v['p']})
    return interp(pts, y)


def costa(y):
    v = max((v for v in VIAS if v['t'].get('natural') == 'coastline'), key=lambda v: len(v['p']))
    L = sorted((q[1], q[0]) for q in v['p'] if -4200 < q[1] < 4200)
    return interp(L, y)


def borde(y):
    """Límite entre la ciudad y la arena."""
    if y < 17:
        return via_del_mar(y) + 5
    return 2292 - 7 * suave(y, 60, 140)


def playa():
    grupo('Playa')
    r = random.Random(4)
    ys = [-1000 + 12 * i for i in range(168)]
    ts = [0, .03, .08, .16, .25, .35, .45, .55, .66, .78, .9, 1.0, 1.12, 1.35, 1.8, 2.6]
    ruido = {}

    def P(i, j):
        y = ys[i]
        a = borde(y) + (0 if y > 17 else 5.5)
        b = max(costa(y), a + 42)
        t = ts[j]
        x = a + (b - a) * t
        h = -.02 - 1.55 * max(0, t) ** 1.6 if t <= 1 else -1.57 - 3.2 * (t - 1)
        if 0 < t < .95 and not (2300 < x < 2356 and 0 < y < 66):
            h += ruido.setdefault((i, j), r.uniform(-.09, .1))
        if t == 0:
            h = 0.0
        return (x, y, h)
    for i in range(len(ys) - 1):
        for j in range(len(ts) - 1):
            quad('Arena' if ts[j] < .66 else 'ArenaHumeda', P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j), (0, 0, 1))
    # Franja de espuma sobre la línea de agua
    for i in range(len(ys) - 1):
        f = []
        for k in (i, i + 1):
            a = borde(ys[k]) + (0 if ys[k] > 17 else 5.5)
            b = max(costa(ys[k]), a + 42)
            o = 1.5 * math.sin(ys[k] * .11) + 1.1 * math.sin(ys[k] * .043 + 1)
            f.append([(a + (b - a) * .885 + o * .4, ys[k]), (a + (b - a) * .9 + 9 + o, ys[k])])
        grupo('Espuma')
        quad_uv('Espuma', [(*f[0][0], -1.27), (*f[0][1], -1.3), (*f[1][1], -1.3), (*f[1][0], -1.27)], [(0, .3), (0, 1), (1, 1), (1, .3)])
        grupo('Playa')
    # Rompientes: tres líneas de espuma, como en la playa real
    grupo('Espuma')
    for d, w, f in ((22, 15, .037), (52, 12, .029), (92, 9, .023)):
        for i in range(len(ys) - 1):
            q = []
            for k in (i, i + 1):
                x = max(costa(ys[k]), borde(ys[k]) + 42) + d + 5 * math.sin(ys[k] * f + d) + 2.4 * math.sin(ys[k] * f * 3.1)
                e = w * (.55 + .45 * math.sin(ys[k] * f * 1.7 + d * 2))
                q.append(((x, ys[k]), (x + e * .4, ys[k]), (x + e, ys[k])))
            for (a, b), (g, h) in (((0, 1), (-1.28, -.62)), ((1, 2), (-.62, -1.28))):
                quad_uv('Espuma', [(*q[0][a], g), (*q[0][b], h), (*q[1][b], h), (*q[1][a], g)], [(0, a / 2), (0, b / 2), (1, b / 2), (1, a / 2)])
    grupo('Playa')
    # Costanera junto a la Avenida del Mar
    linea = [(via_del_mar(y) + 7.8, y) for y in range(-700, 12, 10)]
    cinta('Vereda', linea, 5.5, .2, 'Solera', -.6)
    for y in range(-640, 0, 32):
        poner('Obj_Luminaria', via_del_mar(y) + 6.2, y, .2, 90)
        poner('Obj_PalmaB' if (y // 32) % 2 else 'Obj_PalmaA', via_del_mar(y) + 9.6, y + 14, .1, rng.uniform(0, 360),
              rng.uniform(.8, 1.05))
    for y in range(-620, 0, 64):
        poner('Obj_Escano', via_del_mar(y) + 9.4, y, .2, 90)


def mar():
    grupo('Mar')
    for a, b, c, d in ((2290, 2700, -1200, 1200), (2290, 2700, -5200, -1200), (2290, 2700, 1200, 5200),
                       (2700, 9500, -5200, 5200)):
        n = 8
        for i in range(n):
            for j in range(n):
                plano('Mar', a + (b - a) * i / n, a + (b - a) * (i + 1) / n, c + (d - c) * j / n, c + (d - c) * (j + 1) / n,
                      -1.32)


def horizonte():
    """Relieve lejano simplificado: cordillera de la costa al oriente y Coquimbo al suroeste."""
    grupo('Horizonte')

    def ruido(x, y):
        return (math.sin(x * .0011 + 1.7) * math.cos(y * .0009) + .55 * math.sin(x * .0023 + y * .0017)
                + .3 * math.sin(x * .0051 - y * .0043 + 2) + .15 * math.sin(x * .011 + y * .009))
    m = 26
    for i in range(m):
        for j in range(44):
            def P(i, j):
                x, y = -1300 - i * 330, -7400 + j * 335
                k = suave(-x, 1300, 6500)
                return (x, y, -3 + k * (330 + 150 * ruido(x, y)) + k * 18 * math.sin(j * 1.7 + i * 2.3))
            quad('Cerro', P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), (0, 0, 1))
    for x in range(-1400, 2280, 160):
        for y in list(range(-7360, -1120, 160)) + list(range(1120, 7360, 160)):
            plano('Cerro', x, min(x + 160, 2284), y, y + 160, -.3)
    for x in range(-1400, -560, 120):
        for y in range(-1120, 1120, 160):
            plano('Cerro', x, x + 120, y, y + 160, -.3)
    for i in range(18):
        for j in range(18):
            def Q(i, j):
                x, y = 7000 + i * 210, -6600 + j * 200
                d = math.hypot((x - 8700) / 1700, (y + 4900) / 1600)
                return (x, y, -8 + 150 * max(0, 1 - d * d) * (1 + .35 * math.sin(x * .006) * math.cos(y * .007)))
            quad('Cerro', Q(i, j), Q(i + 1, j), Q(i + 1, j + 1), Q(i, j + 1), (0, 0, 1))


def frente_del_faro():
    """Avenida del Mar, estacionamiento y paso de cebra frente a la escalinata."""
    capa('Avenida')
    cinta_mar = [(via_del_mar(y), y) for y in range(-700, 18, 8)]
    grupo('Avenida_%02d' % tramo(2280))
    cinta('Asfalto', cinta_mar, 9, .07)
    plano('Asfalto', 2272, 2306.4, S(2275) - 5, N(2275) + 5, .074)
    plano('Baldosa', 2306.4, 2310.6, 10, 55, .1)
    plano('Asfalto', 2284, 2306.4, N(2275) + 4.9, 60, .073)
    grupo('Pintura_%02d' % tramo(2280))
    for i in range(9):
        plano('PinturaBlanca', 2277 + i * 1.0, 2277.5 + i * 1.0, 30.6, 34.4, .087)
    for i in range(14):
        y = 14 + i * 2.7
        if not 28 < y < 36.5:
            plano('PinturaBlanca', 2300.8, 2306, y, y + .12, .087)
    grupo('Avenida_%02d' % tramo(2280))
    for a, b in ((12, 28.4), (36.6, 53)):
        caja('SoleraAmarilla', 2291.5, (a + b) / 2, .07, 1.6, b - a, .17)
    for obj, y, yaw in (('Obj_Sedan@Grafito', 16.6, 4), ('Obj_Hatch@Blanco', 22.1, 180), ('Obj_Pickup@Azul', 38.6, 182),
                        ('Obj_SUV@Rojo', 46.8, 2)):
        poner(obj, 2303.3, y, .075, yaw)
    for y in (9, 57):
        poner('Obj_PalmaA', 2296, y, 0, rng.uniform(0, 360), 1.05)
    # Rompeolas de roca al poniente de la explanada
    grupo('Rompeolas')
    v = next(v for v in VIAS if v['t'].get('man_made') == 'breakwater')
    for a, b in zip(v['p'], v['p'][1:]):
        m = int(math.dist(a, b) / .8)
        for i in range(m):
            for _ in range(3):
                x = a[0] + (b[0] - a[0]) * i / m + rng.gauss(0, 1.0)
                y = a[1] + (b[1] - a[1]) * i / m + rng.gauss(0, 1.0)
                R = rng.uniform(.4, .95)
                f = rng.uniform(0, 6)
                h = -1.55 + rng.uniform(0, .5)
                anillo('Roca', x, y, [(R * .8, h), (R, h + R * .45), (R * .72, h + R * .95), (.001, h + R * 1.1)],
                       rng.choice((5, 6, 7)), f, False)


def detalles_osm():
    nombres = []
    for n in NODOS:
        t, (x, y) = n['t'], n['p']
        if t.get('natural') == 'tree' and INI + 2 < x < 2284 and abs(y) < 1100:
            if S(x) - 1 - media(x) < y < N(x) + media(x) + 1 and x < FIN and \
                    (abs(y - N(x)) < media(x) + .5 or abs(y - S(x)) < media(x) + .5 or abs(y - C(x)) < 1.9
                     or any(a - 1 < x < b + 1 for a, b in CRUCES)):
                continue
            if ciudad.hay_edificio(x, y) or ciudad.hay_calle(x, y):
                continue
            if plaza_armas.en_plaza(x, y):
                obj, e = plaza_armas.especie(x, y)
                poner(obj, x, y, .24, rng.uniform(0, 360), e * rng.uniform(.9, 1.1))
                continue
            poner(rng.choice(('Obj_ArbolA', 'Obj_ArbolB', 'Obj_ArbolA', 'Obj_ArbolB' if ciudad.historico(x, y) else 'Obj_PalmaB')), x, y, 0, rng.uniform(0, 360),
                  rng.uniform(.75, 1.1))
        elif t.get('artwork_type') == 'bust' and ciudad.historico(x, y):
            poner('Obj_Busto', x, y, .17, 90)
            poner('BustoMarmol', x, y, .17 + 1.45, 90, 1.35)
            rotulos.append([t.get('name', ''), x, y - .315, .93 + alt(x, y), -90, 7])
        elif t.get('artwork_type') == 'bust' or (t.get('historic') == 'memorial' and 700 < x < 1100):
            lado = 1 if y > C(x) else -1
            y = C(x) + lado * 3.0
            poner('Obj_Busto', x, y, .19, 90 * lado)
            poner('BustoMarmol', x, y, .19 + 1.45, 90 * lado, 1.35)
            rotulos.append([t.get('name', ''), x, y - lado * .315, .95 + alt(x, y), -90 * lado, 7])
            nombres.append(t.get('name'))
        elif t.get('artwork_type') in ('sculpture', 'statue') and x > 20 and t.get('name') != '4 Estaciones':
            if abs(y - C(x)) < 1.9:
                y = C(x) + (3.0 if y > C(x) else -3.0)
            if 'Videla' in t.get('name', ''):
                poner('Obj_Escultura6', 267.4, 325.0, .16 + 4.8, 180, 1.45)
                rotulos.append(['GABRIEL GONZÁLEZ VIDELA', 266.2, 325.0, 1.11 + alt(267.4, 325), 180, 7])
                continue
            poner('Obj_Pedestal', x, y, .12, 0, 1.35 if t.get('name') else 1)
            poner('Obj_Escultura%d' % (1 + sum(len(v) for k, v in inst.items() if 'Escultura' in k) % 5), x, y, .12 + 1.45 * (1.35 if t.get('name') else 1), 90 if y < C(x) else -90,
                  1.35 if t.get('name') else 1.05)
            if t.get('name'):
                rotulos.append(['GABRIEL GONZÁLEZ VIDELA' if 'Videla' in t['name'] else 'FRANCISCO DE AGUIRRE', x, y - .6, 1.15 + alt(x, y), -90, 7])
        elif t.get('man_made') == 'obelisk':
            poner('Obj_Obelisco', x, C(x) + 4, .19)
        elif t.get('highway') == 'traffic_signals' and 560 < x < 2280 and S(x) - 8 < y < N(x) + 8:
            s = 1 if y > C(x) else -1
            poner('Obj_Semaforo', x, (N(x) if s > 0 else S(x)) + s * (media(x) + .8), .2, 0 if s < 0 else 180)
        elif t.get('highway') == 'bus_stop' and x > INI:
            s = 1 if y > C(x) else -1
            f = N if s > 0 else S
            poner('Obj_Paradero', x, f(x) + s * (media(x) + 2.4), .2, 0 if s > 0 else 180)
    print('bustos', nombres)
    calles_ = {}
    for v in VIAS:
        t = v['t']
        if t.get('highway') in ('residential', 'tertiary', 'trunk') and t.get('name') and 'Aguirre' not in t['name']:
            for q in (v['p'][0], v['p'][-1]):
                for f, s in ((N, 1), (S, -1)):
                    if INI < q[0] < FIN and abs(q[1] - f(q[0])) < 5:
                        calles_[(t['name'], s)] = q[0]
    grupo('Senales')
    for (nombre, s), x in calles_.items():
        f = N if s > 0 else S
        x -= 6.5
        y = f(x) + s * (media(x) + .9)
        tubo('Metal', (x, y, .2), (x, y, 3.0), .035)
        caja('Verde', x, y, 2.62, .04, 1.7, .34, base=True)
        caja('Verde', x, y, 2.22, 1.7, .04, .34, base=True)
        rotulos.append([nombre, x - .03, y, 2.79 + alt(x, y), 180, 15])
        rotulos.append(['Av. Fco. de Aguirre', x, y - s * .03, 2.39 + alt(x, y), -90 * s, 15])


def tendido():
    """Postes y cables por la vereda norte, visibles en las capturas de referencia."""
    for f, s in ((N, 1), (S, -1)):
        capa('Cables')
        ant, x = None, INI + 14
        while x < 2235:
            if any(a - 2 < x < b + 2 for a, b in CRUCES):
                x += 5
                continue
            y = f(x) + s * (media(x) + 3.45)
            p = (x, y)
            poner('Obj_Poste', x, y, .2)
            if ant and math.dist(ant, p) < 60:
                for z, l in ((9.5, 1.9), (8.7, 1.5), (7.0, .2)):
                    for d in ((-l / 2 + .1, 0, l / 2 - .1) if l > 1 else (0,)):
                        q = [(ant[0] + (p[0] - ant[0]) * t / 8, ant[1] + d + (p[1] - ant[1]) * t / 8,
                              z - .75 * (1 - (t / 4 - 1) ** 2) * (1.4 if l < 1 else 1)) for t in range(9)]
                        for a, b in zip(q, q[1:]):
                            tubo('Goma', a, b, .012 if l > 1 else .028, lados=3)
            ant = p
            x += 38


def pasto():
    """Matas de pasto del bandejón, a un archivo binario aparte (x, y, altura, giro, escala)."""
    r = random.Random(5)
    d = array.array('f')
    for a, b in tramos(INI, FIN - 2, CRUCES):
        n = 0
        while n < (b - a) * 60:
            n += 1
            x = r.uniform(a + .3, b - .3)
            s0, n0 = S(x) + media(x) + .3, N(x) - media(x) - .3
            y = r.uniform(s0, n0)
            if abs(y - C(x)) < 1.85 or (a >= 690 and (.5 < y - s0 < 2.35 or .5 < n0 - y < 2.35)):
                continue
            d.extend((x, y, .19 + alt(x, y), r.uniform(0, 360), r.uniform(.7, 1.35)))
    for p in PRADOS:
        x0, x1, y0, y1 = min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p)
        for _ in range(int((x1 - x0) * (y1 - y0) * 7)):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if dentro((x, y), p) and not 5.2 < math.dist((x, y), (214.7, 325.3)) < 0:
                d.extend((x, y, .29 + alt(x, y), r.uniform(0, 360), r.uniform(.7, 1.35)))
    (SAL / 'pasto.bin').write_bytes(d.tobytes())
    print('matas de pasto', len(d) // 5)


def hitos():
    """Punta de isla con hito reflectante donde la calzada del cruce empalma con la avenida."""
    for x, y in ((35.7, -11.5), (38.4, 12.0)):
        grupo('Senales')
        caja('SoleraAmarilla', x, y, -.4, 1.6, 1.6, .62)
        caja('Hormigon', x, y, .22, 1.45, 1.45, .05)
        tubo('Ambar', (x, y, .3), (x, y, 1.15), .07, lados=10)
        for z in (.62, .9):
            tubo('PinturaBlanca', (x, y, z), (x, y, z + .1), .074, lados=10)


def ruta():
    """Dos circuitos de tránsito (pista interior y exterior): por la calzada norte se va al mar y por la sur se vuelve.

    Al oriente del cruce siguen el trazado de OSM; en Avenida del Mar dan la vuelta. Se conduce por la derecha.
    """
    def via(*ids):
        return [tuple(q) for i in ids for q in next(v['p'] for v in VIAS if v['id'] == i)]
    ida = [q for q in via(188284075, 188284072, 1208204768, 529138613) if q[0] > -540] + [q for q in via(996690302) if q[0] < 50]
    vuelta = [q for q in via(225572435) if q[0] < 34]
    n, s, x = N(2264), S(2264), 2264
    giro = [(x + 16 * math.sin(math.pi * i / 10), (n + s) / 2 + (n - s) / 2 * math.cos(math.pi * i / 10)) for i in range(1, 10)]
    eje = ida + [(x, N(x)) for x in range(60, 2265, 15)] + giro + [(x, S(x)) for x in range(2264, 45, -15)] + vuelta
    r = []
    for k in (-1, 1):
        f = []
        for i, q in enumerate(eje):
            a, b = eje[max(0, i - 1)], eje[min(len(eje) - 1, i + 1)]
            L = math.dist(a, b) or 1
            if f and math.dist(q, ult) < 1.5:
                continue
            ult = q
            o = k * 1.2 + 1 if 22 < q[0] < 62 else k * 1.8      # cerca del cruce la calzada se angosta por la isla
            f.append((q[0] - (b[1] - a[1]) / L * o, q[1] + (b[0] - a[0]) / L * o))
        r.append([[round(x, 2), round(y, 2), round(alt(x, y) + .075, 3)] for x, y in f])
    # Circuito del centro: Los Carrera al sur, De la Barra y Matta al norte, en el sentido real de cada calle
    LC, MA = via(85361685)[::1], via(85361420)
    c = [q for q in LC if q[1] < 820] + [q for q in via(100549567) if q[1] > 155]
    c += [q for q in via(85361623) if 132 < q[0] < 250] + [q for q in MA if q[1] > 150] + [q for q in via(100549568) if q[1] < 815]
    d = [c[0]]
    for a, b in zip(c, c[1:]):
        m = max(1, int(math.dist(a, b) / 11))
        d += [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(1, m + 1)]
    for _ in range(2):
        d = [d[0]] + [q for a, b in zip(d, d[1:]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))] + [d[-1]]
    r.append([[round(x, 2), round(y, 2), round(alt(x, y) + .075, 3)] for x, y in d[::2]])
    return r


def postes_centro():
    """Postes y cables por las calles que unen la avenida con el casco."""
    for vid, w, p in CALLES:
        nom = next(v['t'].get('name', '') for v in VIAS if v['id'] == vid)
        if not any(k in nom for k in ('Los Carrera', 'Matta', 'Balmaceda', 'Cienfuegos', 'Barra')) or vid in ciudad.PEATONAL:
            continue
        ant, d = None, 6.0
        for a, b in zip(p, p[1:]):
            L = math.dist(a, b) or 1
            u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            while d < L:
                x, y = a[0] + u[0] * d - u[1] * (w / 2 + 1.9), a[1] + u[1] * d + u[0] * (w / 2 + 1.9)
                d += 30
                if not (ciudad.historico(x, y) and y < 268) or ciudad.hay_calle(x, y) or ciudad.hay_edificio(x, y) or ciudad.en_plazas(x, y) or ciudad.junto_a_hito(x, y, 14):
                    continue
                poner('Obj_Poste', x, y, .1, math.degrees(math.atan2(u[1], u[0])))
                if ant and math.dist(ant, (x, y)) < 65:
                    grupo('Cables_Centro')
                    for z, l in ((9.5, 1.9), (8.7, 1.5), (7.0, .2)):
                        for o in ((-l / 2 + .1, 0, l / 2 - .1) if l > 1 else (0,)):
                            q = [(ant[0] + (x - ant[0]) * t / 8 - u[1] * o, ant[1] + (y - ant[1]) * t / 8 + u[0] * o, z - .6 * (1 - (t / 4 - 1) ** 2)) for t in range(9)]
                            for e, f in zip(q, q[1:]):
                                tubo('Goma', e, f, .012 if l > 1 else .028, lados=3)
                ant = (x, y)
            d -= L


if __name__ == '__main__':
    import sys
    nivel(None)
    ciudad.PLAZAS.update({v['id']: limpiar(v['p'], .15) for v in VIAS if v['id'] in plaza_armas.PLAZOLETAS})
    calles()
    avenida()
    faja = lambda x: (S(x) - media(x) - 3.95, N(x) + media(x) + 3.95) if INI <= x < 2284 else None
    ciudad.preparar(fachadas.vias(VIAS), D['edificios'], faja, plaza_armas.PROPIOS | fachadas.PROPIOS)
    ciudad.construir(tramo, C)
    fachadas.todas(rotulos)
    ciudad.terreno(borde, tramo)
    verdes, estac = ciudad.zonas(VIAS, S, N, media, INI, FIN, tramo)
    ciudad.frentes(CALLES, tramo, C)
    ciudad.arbolado(poner, verdes, CALLES, C, S, N, media, INI, FIN)
    ciudad.estacionados(poner, CALLES, estac, C)
    otros = lambda L: [v for v in L if v['t'].get('name') not in fachadas.CON_ROTULO]
    ciudad.letreros(otros(NODOS), otros(VIAS), rotulos, C)
    cierres()
    playa()
    mar()
    horizonte()
    pol = limpiar(next(v['p'] for v in VIAS if v['id'] == 720376423), .015)
    faro.construir(pol)
    frente_del_faro()
    PRADOS += plaza_armas.todos()
    plaza_armas.plazoletas()
    plaza_armas.bordes(ciudad)
    plaza_armas.mobiliario(poner, [c for c in CALLES if c[0] in ciudad.PEATONAL or ciudad.historico(*c[2][len(c[2]) // 2])], ciudad)
    detalles_osm()
    tendido()
    postes_centro()
    hitos()
    pasto()
    calle_c = lambda q: -130 < q[0] < 105 and 235 < q[1] < 432        # en las calles del centro no hay palmeras de vereda
    inst['Obj_ArbolB'] += [q for q in inst['Obj_PalmaB'] if calle_c(q)]
    inst['Obj_PalmaB'] = [q for q in inst['Obj_PalmaB'] if not calle_c(q)]
    for k, v in inst.items():
        if k.startswith(('Obj_Arbol', 'Obj_Palma')):
            v[:] = [q for q in v if not any(math.dist(q[:2], p) < 7.5 for p in fachadas.PORTADAS)]
    nivel(0.0)
    objetos.todos()
    objetos.centro()
    vehiculos.todos()
    r = exportar(SAL, credito=D['credito'])
    (SAL / 'colocacion.json').write_text(json.dumps(dict(
        instancias=inst, rotulos=rotulos, mallas=[k for k in r if not k.startswith('Obj_')], ruta=ruta(), paseo=plaza_armas.paseos(),
        cota_faro=alt(2330, 32)), ensure_ascii=False), encoding='utf8')
    print('cruces', CRUCES[:9], 'rótulos', len(rotulos))
    print(len(r), 'mallas', sum(r.values()), 'triángulos')
    c = {}
    for k, v in r.items():
        c[k.split('_')[0] if not k.startswith('Obj') else k] = c.get(k.split('_')[0] if not k.startswith('Obj') else k, 0) + v
    print(c)
    print({k: len(v) for k, v in inst.items() if '@' not in k}, 'autos', sum(len(v) for k, v in inst.items() if '@' in k))
    print('materiales', sorted({m for g in mallas.values() for m in g}))
