"""Ciudad completa sobre datos reales: edificios de OSM y Google, relieve, frentes, arbolado y autos estacionados.

La planta, posición y orientación de cada edificio son reales. OSM aporta pisos y uso solo en algunos;
en el resto la altura, el color, las ventanas y el tipo de techo son una interpretación según tamaño y barrio.
"""
import math
import random
from collections import defaultdict

from malla import (alt, area, caja, cinta, dentro, faldon, grupo, limpiar, losa, losa_fina, nivel, quad, tri, triangular, tubo)

CRUCE = (-46.0, 40.0, -51.0, 44.0)      # x0, x1, y0, y1: el cruce modelado a mano se conserva
ocup, vial = {}, set()                  # celdas de 1,5 m con edificio y de 1 m con calzada
CE, CV = 1.5, 1.0
edif = []
HISTORICO = (-175.0, 352.0, 44.0, 482.0)    # casco entre la avenida y la Plaza de Armas: máximo detalle
PLAZAS = {}                                 # id de OSM -> polígono que se pavimenta en plaza_armas.py
PEATONAL = set()                            # vías sin autos


def historico(x, y, m=0.0):
    return HISTORICO[0] - m < x < HISTORICO[1] + m and HISTORICO[2] - m < y < HISTORICO[3] + m


def junto_a_hito(x, y, r=9.0):
    """Hay un edificio emblemático a menos de r metros: ahí no van rejas ni postes."""
    for i in range(12):
        for k in (r, r / 2):
            e = hay_edificio(x + k * math.cos(i * .5236), y + k * math.sin(i * .5236))
            if e and edif[e - 1]['propio']:
                return True
    return False


def en_plazas(x, y):
    return any(dentro((x, y), p) for p in PLAZAS.values())


def en_cruce(x, y, m=0.0):
    return CRUCE[0] - m < x < CRUCE[1] + m and CRUCE[2] - m < y < CRUCE[3] + m


def hay_edificio(x, y):
    return ocup.get((int(x // CE), int(y // CE)))


def hay_calle(x, y):
    return (int(x // CV), int(y // CV)) in vial


ejes = []                               # (trazado, ancho) de cada calzada, para bordes exactos


def en_calzada(x, y):
    for p, w, (a, b, c, d) in ejes:
        if a < x < c and b < y < d and any(_a_tramo(x, y, q, r) < w / 2 - .04 for q, r in zip(p, p[1:])):
            return True
    return False


def _a_tramo(x, y, a, b):
    u, v = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((x - a[0]) * u + (y - a[1]) * v) / (u * u + v * v or 1)))
    return math.hypot(x - a[0] - t * u, y - a[1] - t * v)


def marcar_calle(p, w):
    ejes.append((p, w, (min(q[0] for q in p) - w, min(q[1] for q in p) - w, max(q[0] for q in p) + w, max(q[1] for q in p) + w)))
    for a, b in zip(p, p[1:]):
        L = math.dist(a, b)
        if L < .01:
            continue
        n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
        for i in range(int(L / .8) + 1):
            t = min(1, i * .8 / L)
            for j in range(-int(w / 1.6), int(w / 1.6) + 1):
                o = j * .8
                vial.add((int((a[0] + (b[0] - a[0]) * t + n[0] * o) // CV), int((a[1] + (b[1] - a[1]) * t + n[1] * o) // CV)))


def rectangulo(p):
    """Rectángulo de área mínima, antihorario, con el lado largo primero."""
    mejor = None
    for a, b in zip(p, p[1:] + p[:1]):
        L = math.dist(a, b)
        if L < .5:
            continue
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        s = [q[0] * u[0] + q[1] * u[1] for q in p]
        t = [-q[0] * u[1] + q[1] * u[0] for q in p]
        A = (max(s) - min(s)) * (max(t) - min(t))
        if mejor is None or A < mejor[0]:
            mejor = (A, u, min(s), max(s), min(t), max(t))
    A, u, s0, s1, t0, t1 = mejor
    q = [(s * u[0] - t * u[1], s * u[1] + t * u[0]) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]
    if s1 - s0 < t1 - t0:
        q = q[1:] + q[:1]
    return q, A


def preparar(vias, google, avenida, propios=()):
    """avenida(x) -> (sur, norte) de la faja pública, o None. Llena edif y las celdas ocupadas."""
    L = []
    for v in vias:
        t = v['t']
        e = t.get('building')
        if e and e != 'no' and t.get('historic') != 'monument' and len(v['p']) > 3:
            L.append((v['id'], v['p'], t))
    L += [(10 ** 7 + i, p, None) for i, p in enumerate(google)]
    for k, p, t in L:
        p = limpiar(p, .12 if t else .3)
        if len(p) < 3:
            continue
        A = area(p)
        cx, cy = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
        if A < (7 if t else 14) or cx > 2291 or not -1120 < cy < 1120 or cx < -560:
            continue
        if any(en_cruce(*q, 1) for q in p) or en_cruce(cx, cy, 1):
            continue
        f = avenida(cx)
        if f:
            if f[0] < cy < f[1]:
                continue
            # Una planta detectada por satélite puede invadir un poco la vereda: se empuja a la línea
            p = [(x, max(y, avenida(x)[1]) if cy > f[1] else min(y, avenida(x)[0])) if avenida(x) else (x, y) for x, y in p]
            p = limpiar(p, .1)
            if len(p) < 3 or area(p) < 10:
                continue
        r = None
        if not t or len(p) == 4:
            q, B = rectangulo(p)
            if A / B > .8:
                r = q
        c = [hay_edificio(q[0] + (cx - q[0]) * .12, q[1] + (cy - q[1]) * .12) for q in p] + [hay_edificio(cx, cy)]
        if not t and sum(map(bool, c)) > len(c) / 2:
            continue
        if not t and historico(cx, cy) and (any(j and edif[j - 1].get('propio') for j in c) or en_plazas(cx, cy)):
            continue
        i = len(edif) + 1
        x0, x1, y0, y1 = min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p)
        for a in range(int(x0 // CE), int(x1 // CE) + 1):
            for b in range(int(y0 // CE), int(y1 // CE) + 1):
                if dentro(((a + .5) * CE, (b + .5) * CE), p):
                    ocup.setdefault((a, b), i)
        edif.append(dict(id=k, p=p, rect=r, t=t or {}, osm=bool(t), A=A, c=(cx, cy), i=i, propio=k in propios))


CENTRO = ['MuroBlanco'] * 5 + ['MuroCrema'] * 4 + ['MuroAdobe'] * 4 + ['MuroOcre'] * 2 + ['MuroTerracota', 'MuroCeleste', 'MuroGris', 'MuroGris']
VILLA = ['MuroBlanco'] * 4 + ['MuroCrema'] * 5 + ['MuroAdobe'] * 3 + ['MuroOcre'] * 2 + ['MuroGris'] * 2 + ['MuroTerracota']


def techo(q, h, mat, forma, r, marco='MarcoBlanco', alero=.4):
    """Dos o cuatro aguas sobre un rectángulo con el lado largo primero. Devuelve la altura de cumbrera."""
    a, b, c, d = q
    L, W = math.dist(a, b), math.dist(b, c)
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    v = ((d[0] - a[0]) / W, (d[1] - a[1]) / W)
    pend = r.uniform(.2, .3) if mat.startswith('Zinc') else r.uniform(.32, .45)
    hc = W / 2 * pend

    def P(s, t, z):
        return (a[0] + u[0] * s + v[0] * t, a[1] + u[1] * s + v[1] * t, z)
    e = alero
    z0 = h - e * pend
    A, B, C, D = P(-e, -e, z0), P(L + e, -e, z0), P(L + e, W + e, z0), P(-e, W + e, z0)
    k = (W / 2 + e) if forma == 'cuatro' and L > W * 1.15 else 0
    m0, m1 = P(-e + k, W / 2, h + hc), P(L + e - k, W / 2, h + hc)
    faldon(mat, A, B, m1, m0)
    faldon(mat, C, D, m0, m1)
    if k:
        faldon(mat, B, C, m1, m1)
        faldon(mat, D, A, m0, m0)
    for i, (p, q_) in enumerate(((A, B), (C, D)) + (((B, C), (D, A)) if k else ())):
        n = (q_[1] - p[1], p[0] - q_[0], 0)
        quad(marco, (*p[:2], z0 - .16), (*q_[:2], z0 - .16), q_, p, n)
    return hc, k == 0, (P, L, W)


def vanos(a, b, hp, pisos, estilo, detalle, r, marco):
    """Ventanas y puertas de un muro. detalle: 2 cerca de la avenida, 1 medio, 0 lejos."""
    L = math.dist(a, b)
    if L < 2:
        return
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    n = (u[1], -u[0])
    N3 = (*n, 0)

    def P(t, z, s):
        return (a[0] + u[0] * t + n[0] * s, a[1] + u[1] * t + n[1] * s, z)
    ang = math.atan2(u[1], u[0])
    paso = dict(comercio=3.9, depto=3.5, colonial=2.7, publico=3.0).get(estilo, 3.2)
    m = max(1, int((L - .5) / paso))
    paso = L / m
    puerta = r.randrange(m)
    for piso in range(pisos):
        z = .15 + piso * hp
        for i in range(m):
            t = paso * (i + .5)
            mat, w, z0, al = 'Vidrio', 1.3, .95, 1.25
            if estilo == 'colonial':
                w, z0, al = 1.0, .75, min(2.1, hp - 1.4)
                if piso == 0 and (i == puerta or r.random() < .2):
                    w, z0, al, mat = 1.25, .0, min(2.75, hp - .8), r.choice(('Puerta', 'Puerta', 'Puerta', 'Porton', 'Verde'))
            elif estilo == 'comercio' and piso == 0:
                w, z0, al = min(paso - .4, 3.2), .1, min(2.7, hp - 1)
                mat = r.choice(('Vidrio', 'Vidrio', 'Porton', 'MetalClaro'))
            elif estilo == 'depto':
                w, z0, al = min(paso - .7, 2.4), (.12 if i % 2 else .95), (2.15 if i % 2 else 1.3)
            elif estilo == 'publico':
                w, z0, al = 1.7, .95, 1.6
            elif piso == 0 and i == puerta and detalle:
                w, z0, al, mat = .95, .0, 2.1, 'Puerta'
            elif r.random() < .22:
                continue
            w = min(w, paso - .3)
            if w < .5:
                continue
            if detalle == 0:
                quad(mat, P(t - w / 2, z + z0, .03), P(t + w / 2, z + z0, .03), P(t + w / 2, z + z0 + al, .03), P(t - w / 2, z + z0 + al, .03), N3)
                continue
            f = .1 if estilo != 'depto' else .06
            quad(marco, P(t - w / 2 - f, z + z0 - f * (z0 > .1), .025), P(t + w / 2 + f, z + z0 - f * (z0 > .1), .025),
                 P(t + w / 2 + f, z + z0 + al + f, .025), P(t - w / 2 - f, z + z0 + al + f, .025), N3)
            quad(mat, P(t - w / 2, z + z0, .04), P(t + w / 2, z + z0, .04), P(t + w / 2, z + z0 + al, .04), P(t - w / 2, z + z0 + al, .04), N3)
            if detalle < 2:
                continue
            # Relieve real: jambas, dintel, alféizar, travesaño y protecciones
            for s in (-1, 1):
                c = P(t + s * (w / 2 + f / 2), 0, .07)
                caja(marco, c[0], c[1], z + z0, f, .14, al, ang)
            c = P(t, 0, .08)
            caja(marco, c[0], c[1], z + z0 + al, w + 2 * f, .17, f * 1.3, ang, base=True)
            if z0 > .1:
                c = P(t, 0, .1)
                caja(marco, c[0], c[1], z + z0 - .09, w + .26, .22, .08, ang, base=True)
            if mat == 'Vidrio':
                c = P(t, 0, .06)
                caja('MetalClaro' if estilo in ('depto', 'comercio', 'publico') else marco, c[0], c[1], z + z0, .045, .045, al, ang)
                if estilo == 'colonial':
                    c = P(t, 0, .06)
                    caja(marco, c[0], c[1], z + z0 + al * .68, w, .045, .045, ang)
                if piso == 0 and estilo in ('colonial', 'casa') and r.random() < .75:
                    for k in range(int(w / .13)):
                        g = P(t - w / 2 + .065 + k * .13, 0, .13)
                        tubo('Metal', (g[0], g[1], z + z0 - .02), (g[0], g[1], z + z0 + al), .009, lados=3)
                    for y in (.12, .5, .88):
                        c = P(t, 0, .13)
                        caja('Metal', c[0], c[1], z + z0 + al * y, w + .1, .03, .025, ang)
            elif mat in ('Puerta', 'Verde'):
                for s in (-.25, .25):
                    for y, k in ((.12, .36), (.55, .36)):
                        c = P(t + s * w, 0, .05)
                        caja(mat, c[0], c[1], z + z0 + al * y, w * .34, .05, al * k, ang, base=True)
            elif mat in ('Porton', 'MetalClaro'):
                for k in range(int(al / .16)):
                    c = P(t, 0, .05)
                    caja(mat, c[0], c[1], z + z0 + k * .16, w, .03, .05, ang)
            if estilo == 'depto' and i % 2 and piso:
                c = P(t, 0, .65)
                caja('MuroBlanco', c[0], c[1], z - .1, w + .9, 1.3, .16, ang, base=True)
                c = P(t, 0, 1.27)
                caja('Vidrio', c[0], c[1], z + .08, w + .8, .03, .85, ang)
                caja('MetalClaro', c[0], c[1], z + .93, w + .9, .06, .05, ang, base=True)
            elif estilo in ('casa', 'depto', 'publico') and r.random() < .1:
                c = P(t + w / 2 + .5, 0, .22)
                caja('MarcoBlanco', c[0], c[1], z + .5, .78, .3, .55, ang, base=True)
                caja('PlasticoNegro', *P(t + w / 2 + .5, 0, .375)[:2], z + .56, .42, .02, .42, ang)


def construir(tramo, eje):
    """Levanta todos los edificios preparados."""
    cuenta = defaultdict(int)
    for E in edif:
        p, t, A, (cx, cy) = E['p'], E['t'], E['A'], E['c']
        if E['propio']:
            continue
        r = random.Random(E['id'])
        d = abs(cy - eje(cx)) if cx > -46 else math.hypot(cx, cy)
        det = 2 if d < 75 or historico(cx, cy) else 1 if d < 240 or historico(cx, cy, 90) else 0
        centro = cx < 640
        grupo('Edif_%02d_%d' % (tramo(cx), int((cy + 1200) // 300)))
        suelo = [alt(*q) for q in p]
        base = min(suelo)
        ant = nivel(max(base, max(suelo) - 1.4))
        e, nom = t.get('building', ''), t.get('name', '')
        niv = t.get('building:levels', '')
        niv = int(float(niv)) if niv.replace('.', '').isdigit() else None
        if e == 'roof':
            z = 4.6
            losa('MarcoBlanco', p, z + .5, 'FaroRojo', z)
            losa('MarcoBlanco', p, z)
            for q in p:
                caja('MetalClaro', cx + (q[0] - cx) * .85, cy + (q[1] - cy) * .85, -1, .3, .3, z + 1)
            nivel(ant)
            continue
        hp, est = 2.7, 'casa'
        if e in ('apartments', 'hotel', 'dormitory') or 'Condominio' in nom or 'Hotel' in nom:
            est, niv, hp = 'depto', niv or 5, 2.8
        elif t.get('shop') or e in ('commercial', 'retail', 'warehouse', 'industrial', 'office', 'supermarket'):
            est, hp, niv = 'comercio', (5.5 if A > 900 else 4.0), niv or (2 if A > 4000 else 1)
        elif e in ('university', 'school', 'college', 'public', 'hospital', 'church', 'government') or 'Edificio' in nom or 'Biblioteca' in nom or t.get('amenity') in ('school', 'university', 'hospital'):
            est, niv, hp = 'publico', niv or (2 if centro else 3), 3.5
        elif E['osm'] and A > 260 and not centro and niv is None and A < 900 and e == 'yes' and d < 700:
            est, niv, hp = 'depto', 4, 2.8
        elif A < 24:
            est, niv, hp = 'bodega', 1, 2.35
        elif centro:
            if A > 420:
                est, hp, niv = r.choice(('comercio', 'colonial', 'publico')), 4.2, niv or r.choice((1, 1, 2))
            else:
                est, hp = ('colonial', r.uniform(3.6, 4.3)) if r.random() < .62 else ('casa', 2.8)
                niv = niv or (2 if r.random() < .26 else 1)
                if d < 45 and r.random() < .22:
                    est, hp = 'comercio', 3.6
        else:
            niv = niv or (1 if A < 48 or r.random() < .45 else 2)
            if A > 700:
                est, hp, niv = 'comercio', 5.5, 1
        niv = min(niv or 1, 14)
        muro = r.choice(CENTRO if centro else VILLA)
        if est == 'depto':
            muro = r.choice(('MuroBlanco', 'MuroCrema', 'MuroGris', 'MuroAdobe'))
        if est == 'bodega':
            muro = r.choice(('MuroGris', 'Hormigon', 'ZincOxido', 'Zinc', 'MuroAdobe'))
        marco = 'MuroTerracota' if muro in ('MuroBlanco', 'MuroCrema', 'MuroAdobe') and r.random() < (.5 if centro else .25) else 'MarcoBlanco'
        q = E['rect'] or p
        H = niv * hp + .25
        azar = r.random()
        mat = ('Teja' if azar < .3 else 'ZincOxido' if azar < .58 else 'ZincRojo' if azar < .66 else 'Zinc') if centro else \
            ('Teja' if azar < .52 else 'Zinc' if azar < .72 else 'ZincOxido' if azar < .84 else 'ZincRojo')
        W = min(math.dist(q[0], q[1]), math.dist(q[1], q[2]))
        inclinado = E['rect'] and W < 17 and est != 'depto' and (est != 'publico' or A < 700) and r.random() < (.8 if centro else .93)
        pretil = centro and est in ('colonial', 'comercio') and det and inclinado
        for a, b in zip(q, q[1:] + q[:1]):
            L = math.dist(a, b)
            if L < .15:
                continue
            n = ((b[1] - a[1]) / L, (a[0] - b[0]) / L)
            quad(muro, (*a, -2.2), (*b, -2.2), (*b, H), (*a, H), (*n, 0))
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            otro = sum(bool(k and k != E['i']) for k in (hay_edificio(a[0] + (b[0] - a[0]) * f + n[0] * 1.5, a[1] + (b[1] - a[1]) * f + n[1] * 1.5)
                                                         for f in (.2, .5, .8)))
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            if otro < 2 and est != 'bodega':
                vanos(a, b, hp, niv, est, det, r, marco)
            if det == 2 and otro < 2:
                c = (m[0] + n[0] * .035, m[1] + n[1] * .035)
                caja('Zocalo', *c, -1.2, L + .07, .07, 1.7, ang)
                if est in ('colonial', 'publico', 'comercio'):
                    for z, s, g in ((H - .28, .2, .12), (H - .16, .3, .16)):
                        caja(marco, m[0] + n[0] * s / 2, m[1] + n[1] * s / 2, z, L + s, s, g, ang, base=True)
                    for k in range(1, niv):
                        caja(marco, m[0] + n[0] * .06, m[1] + n[1] * .06, k * hp + .02, L + .1, .12, .16, ang, base=True)
            if pretil or not inclinado:
                g = .55 if pretil else r.uniform(.35, .8)
                caja(muro, m[0] - n[0] * .1, m[1] - n[1] * .1, H, L, .2, g, ang)
                if det:
                    caja(marco, m[0] - n[0] * .08, m[1] - n[1] * .08, H + g, L + .08, .3, .07, ang, base=det == 2)
        if inclinado:
            hc, hastial, (P, L, W) = techo(q, H + (.1 if pretil else 0), mat, 'cuatro' if r.random() < (.25 if centro else .4) else 'dos', r,
                                           marco, 0.0 if pretil else .42)
            if hastial:
                for s in (0, L):
                    x, y = P(s, 0, 0), P(s, W, 0)
                    c = P(s, W / 2, H + hc)
                    tri(muro, (*x[:2], H), (*y[:2], H), c, (P(s, 0, 0)[0] - P(L / 2, 0, 0)[0], P(s, 0, 0)[1] - P(L / 2, 0, 0)[1], 0))
        else:
            losa('TechoGris' if est != 'bodega' and r.random() < .7 else 'Zinc', q, H + .05)
            if A > 120 and det:
                for _ in range(1 + int(A / 350)):
                    for _ in range(8):
                        x, y = cx + r.uniform(-.4, .4) * (max(k[0] for k in p) - min(k[0] for k in p)), cy + r.uniform(-.4, .4) * (max(k[1] for k in p) - min(k[1] for k in p))
                        if dentro((x, y), p):
                            caja(r.choice(('MetalClaro', 'Zinc', muro)), x, y, H, r.uniform(1, 2.4), r.uniform(1, 2.2), r.uniform(.8, 1.9), r.uniform(0, 3))
                            break
        # Techos con vida: estanque, chimenea, antena
        if det and est in ('casa', 'colonial', 'comercio') and r.random() < .35:
            x, y = cx + r.uniform(-1.5, 1.5), cy + r.uniform(-1.5, 1.5)
            if dentro((x, y), p):
                k = r.random()
                if k < .4:
                    caja('MetalClaro', x, y, H, .32, .32, 1.6 + W * .1)
                elif k < .75:
                    tubo('MetalClaro', (x, y, H), (x, y, H + 3), .02, lados=5)
                    for z, l in ((2.9, .9), (2.6, .7), (2.3, .5)):
                        tubo('MetalClaro', (x - l / 2, y, H + z), (x + l / 2, y, H + z), .01, lados=4)
        nivel(ant)
        cuenta[est] += 1
        E.update(H=H, est=est, det=det, muro=muro)
    print('edificios', sum(cuenta.values()), dict(cuenta), 'OSM', sum(E['osm'] for E in edif))


def terreno(borde, tramo):
    """Suelo en celdas de 10 m (20 m lejos) que siguen el relieve."""
    ant = nivel(None)
    dens = defaultdict(int)
    for (a, b) in ocup:
        dens[(int(a * CE // 30), int(b * CE // 30))] += 1

    def urbano(x, y):
        i, j = int(x // 30), int(y // 30)
        return sum(dens[(i + a, j + b)] for a in (-1, 0, 1) for b in (-1, 0, 1)) > 560
    for y0 in list(range(-1120, -600, 20)) + list(range(-600, 600, 10)) + list(range(600, 1120, 20)):
        p = 10 if -600 <= y0 < 600 else 20
        for x in range(-560, 2300, p):
            b0, b1 = borde(y0), borde(y0 + p)
            if x >= min(b0, b1):
                continue
            u0, u1 = (b0, b1) if x + p > min(b0, b1) else (x + p, x + p)
            grupo('Suelo_%d_%d' % ((x + 600) // 500, (y0 + 1120) // 560))
            quad('Patio' if x < 640 and urbano(x + p / 2, y0 + p / 2) else 'Tierra', (x, y0, -.04), (u0, y0, -.04), (u1, y0 + p, -.04), (x, y0 + p, -.04), (0, 0, 1))
    nivel(ant)


def zonas(vias, S, N, media, INI, FIN, tramo):
    """Parques, canchas, estacionamientos, piscinas y cultivos según OSM."""
    verdes, estac = [], []
    ant = nivel(None)
    k = 0
    for v in vias:
        t = v['t']
        if t.get('building') or len(v['p']) < 4 or v['p'][0] != v['p'][-1]:
            continue
        p = limpiar(v['p'], .15)
        if len(p) < 3 or v['id'] in PLAZAS:
            continue
        A = area(p)
        mat = None
        if t.get('leisure') == 'pitch':
            mat = 'Cancha' if t.get('sport') in ('tennis', 'basketball', 'multi', None) and A < 2500 else 'Pasto'
        elif t.get('landuse') in ('grass', 'meadow', 'recreation_ground', 'village_green') or t.get('leisure') in ('park', 'garden', 'playground', 'golf_course') \
                or t.get('natural') in ('wood', 'grassland', 'scrub'):
            mat = 'Pasto'
        elif t.get('landuse') in ('farmland', 'orchard', 'plant_nursery', 'farmyard'):
            mat = 'Cultivo'
        elif t.get('amenity') == 'parking':
            mat = 'Asfalto'
        elif t.get('natural') == 'water' or t.get('leisure') == 'swimming_pool':
            mat = 'AguaQuieta'
        cx, cy = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
        if not mat or A > 90000 or max(q[0] for q in p) > 2290 or min(q[0] for q in p) < -560 or max(abs(q[1]) for q in p) > 1115:
            continue
        if any(en_cruce(*q) for q in p) or en_cruce(cx, cy):
            continue
        if INI < cx < FIN and any(INI < q[0] < FIN and S(q[0]) - media(q[0]) - 3.9 < q[1] < N(q[0]) + media(q[0]) + 3.9 for q in p):
            continue
        k += 1
        z = {'Pasto': .02, 'Cultivo': .015, 'Asfalto': .034, 'Cancha': .036, 'AguaQuieta': .045}[mat] + (k % 5) * .002 + (.008 if A < 300 else 0)
        grupo('Areas_%02d' % tramo(cx))
        losa_fina(mat, p, z)
        if mat == 'Pasto' and t.get('leisure') != 'pitch' and A > 60:
            verdes.append((p, A, t))
        if mat == 'Asfalto' and A > 150:
            estac.append((p, A))
        if t.get('leisure') == 'pitch' and A > 180:
            grupo('Pintura_%02d' % tramo(cx))
            q = rectangulo(p)[0]
            g = [(cx + (a - cx) * .93, cy + (b - cy) * .93) for a, b in q]
            m0, m1 = ((g[0][0] + g[1][0]) / 2, (g[0][1] + g[1][1]) / 2), ((g[2][0] + g[3][0]) / 2, (g[2][1] + g[3][1]) / 2)
            for a, b in ((g[0], g[1]), (g[1], g[2]), (g[2], g[3]), (g[3], g[0]), (m0, m1)):
                n = max(1, int(math.dist(a, b) / 12))
                cinta('PinturaBlanca', [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)], .1, z + .018)
    nivel(ant)
    return verdes, estac


def frentes(calles, tramo, eje):
    """Muros, rejas y portones entre la vereda y las casas. Interpretativo: OSM no los registra."""
    ant = nivel(None)
    r = random.Random(77)
    n = 0
    for vid, w, p in calles:
        for lado in (-1, 1):
            s, largo = 0.0, 0.0
            lote, tipo = 0.0, None
            for a, b in zip(p, p[1:]):
                L = math.dist(a, b)
                if L < 3:
                    continue
                u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
                v = (-u[1] * lado, u[0] * lado)
                o = w / 2 + 2.25
                ang = math.atan2(u[1], u[0])
                m = int(L / 3)
                for i in range(m):
                    t = (i + .5) * L / m
                    x, y = a[0] + u[0] * t + v[0] * o, a[1] + u[1] * t + v[1] * o
                    if lote <= 0:
                        tipo = r.choice(('muro', 'muro', 'reja', 'reja', 'pandereta', 'libre'))
                        lote = r.uniform(7, 13)
                        porton = r.uniform(2, 5)
                        color = r.choice(('MuroBlanco', 'MuroCrema', 'MuroAdobe', 'MuroGris', 'MuroOcre', 'MuroTerracota', 'Hormigon'))
                    lote -= L / m
                    porton -= L / m
                    if tipo == 'libre' or en_cruce(x, y, 2) or hay_calle(x, y) or hay_edificio(x, y) or hay_edificio(x + v[0] * .8, y + v[1] * .8) or not -540 < x < 2270 \
                            or en_plazas(x, y) or historico(x, y) and (y > 235 or junto_a_hito(x, y)):
                        continue
                    if not any(hay_edificio(x + v[0] * k, y + v[1] * k) for k in (3, 5, 7.5, 10, 13)):
                        continue
                    grupo('Frentes_%02d' % tramo(x))
                    n += 1
                    l = L / m
                    cerca = abs(y - eje(x)) < 150 or historico(x, y)
                    if -l < porton <= 0:
                        caja('Porton', x, y, .1, l, .06, 2.0, ang)
                        for k in range(int(l / .3)) if cerca else ():
                            q = (x + u[0] * (k * .3 - l / 2 + .15), y + u[1] * (k * .3 - l / 2 + .15))
                            caja('Metal', *q, .1, .05, .09, 2.0, ang)
                    elif tipo == 'pandereta':
                        caja('Hormigon', x, y, -.4, l, .09, 2.35, ang)
                        caja('Hormigon', x + u[0] * l / 2, y + u[1] * l / 2, -.4, .14, .14, 2.45, ang)
                    elif tipo == 'muro':
                        caja(color, x, y, -.4, l, .15, 2.0, ang)
                        caja('MarcoBlanco' if color != 'MuroBlanco' else 'Teja', x, y, 1.6, l, .22, .07, ang, base=cerca)
                    else:
                        caja(color, x, y, -.4, l, .15, .95, ang)
                        for z in (.7, 1.75):
                            caja('Metal', x, y, z, l, .03, .035, ang)
                        for k in range(int(l / (.14 if cerca else .4))):
                            f = k * (.14 if cerca else .4) - l / 2 + .07
                            q = (x + u[0] * f, y + u[1] * f)
                            if cerca:
                                tubo('Metal', (*q, .55), (*q, 1.9), .009, lados=3)
                            else:
                                caja('Metal', *q, .55, .035, .02, 1.3, ang)
    nivel(ant)
    print('tramos de frente', n)


def arbolado(poner, verdes, calles, eje, S, N, media, INI, FIN):
    """Árboles en parques, patios y veredas, y maleza en los sitios eriazos."""
    r = random.Random(1544)
    U = r.uniform
    n = defaultdict(int)

    def planta(obj, x, y, e, dh=-.05):
        if hay_edificio(x, y) or hay_calle(x, y) or en_cruce(x, y, 3) or not -545 < x < 2284 or en_plazas(x, y):
            return
        if INI < x < FIN and S(x) - media(x) - 4.5 < y < N(x) + media(x) + 4.5:
            return
        d = 0 if historico(x, y) else abs(y - eje(x)) if x > INI else 300
        if d > 110 and obj in ('Obj_ArbolA', 'Obj_ArbolB'):
            obj = 'Obj_ArbolC'
        poner(obj, x, y, dh, U(0, 360), e)
        n[obj] += 1
    for p, A, t in verdes:
        x0, x1, y0, y1 = min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p)
        parque = t.get('leisure') in ('park', 'garden') or t.get('natural') == 'wood'
        for _ in range(int((x1 - x0) * (y1 - y0) / (95 if parque else 260))):
            q = (U(x0, x1), U(y0, y1))
            if dentro(q, p):
                planta(r.choice(('Obj_ArbolA', 'Obj_ArbolB', 'Obj_ArbolB', 'Obj_ArbolA', 'Obj_PalmaB', 'Obj_Arbusto')), *q, U(.7, 1.35))
    for vid, w, p in calles:
        for lado in (-1, 1):
            d = U(4, 12)
            for a, b in zip(p, p[1:]):
                L = math.dist(a, b)
                while d < L:
                    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
                    o = lado * (w / 2 + 1.0)
                    x, y = a[0] + u[0] * d - u[1] * o, a[1] + u[1] * d + u[0] * o
                    if r.random() < (.3 if x < 640 else .5):
                        q = (int(x // CV), int(y // CV))
                        if q not in vial:
                            planta(r.choice(('Obj_ArbolA', 'Obj_ArbolB', 'Obj_ArbolB', 'Obj_ArbolB', 'Obj_PalmaB')), x, y, U(.5, .85))
                    d += U(9, 17)
                d -= L
    # Patios interiores
    for E in edif:
        if r.random() < .3:
            a = U(0, 6.28)
            l = math.sqrt(E['A']) * .6 + U(1.5, 4)
            planta(r.choice(('Obj_ArbolB', 'Obj_ArbolA', 'Obj_Arbusto', 'Obj_PalmaB', 'Obj_Arbusto')), E['c'][0] + l * math.cos(a), E['c'][1] + l * math.sin(a), U(.45, .95))
    # Eriazos: matas en manchones, más densas cerca del recorrido
    k = 0
    while k < 2600:
        x, y = U(640, 2280), eje(1500) + r.gauss(0, 260)
        if abs(y) > 1000 or hay_edificio(x, y) or hay_calle(x, y):
            continue
        if sum(1 for a in range(8) if hay_edificio(x + 14 * math.cos(a), y + 14 * math.sin(a))) > 1:
            continue
        k += 1
        for _ in range(r.choice((1, 2, 3, 6))):
            planta(r.choice(('Obj_Matorral', 'Obj_Matorral', 'Obj_Arbusto')), x + r.gauss(0, 2.5), y + r.gauss(0, 2.5), U(.5, 1.5))
    print('arbolado', dict(n))


COLORES = ['Blanco'] * 7 + ['Plata'] * 5 + ['Grafito'] * 5 + ['Negro'] * 3 + ['Rojo'] * 3 + ['Azul'] * 2 + ['Beige'] * 2 + ['Verde']
MODELOS = ['Sedan'] * 5 + ['Hatch'] * 5 + ['SUV'] * 5 + ['Pickup'] * 4


def estacionados(poner, calles, estac, eje):
    r = random.Random(4)
    U = r.uniform
    n = 0
    puestos = []

    def auto(x, y, h, yaw):
        nonlocal n
        if any(abs(x - a) < 4.6 and abs(y - b) < 4.6 and math.hypot(x - a, y - b) < 2.3 for a, b in puestos[-400:]):
            return
        puestos.append((x, y))
        poner('Obj_%s@%s' % (r.choice(MODELOS), r.choice(COLORES)), x, y, h, yaw)
        n += 1
    for p, A in estac:
        q = rectangulo(p)[0]
        L, W = math.dist(q[0], q[1]), math.dist(q[1], q[2])
        u, v = ((q[1][0] - q[0][0]) / L, (q[1][1] - q[0][1]) / L), ((q[3][0] - q[0][0]) / W, (q[3][1] - q[0][1]) / W)
        yaw = math.degrees(math.atan2(v[1], v[0]))
        lejos = abs(sum(k[1] for k in p) / len(p) - eje(q[0][0])) > 330
        fila = 3.0
        while fila < W - 2.4:
            s = 2.0
            while s < L - 1.5:
                x, y = q[0][0] + u[0] * s + v[0] * fila, q[0][1] + u[1] * s + v[1] * fila
                if r.random() < (.18 if lejos else .5) and all(dentro((x + v[0] * k, y + v[1] * k), p) for k in (-2.4, 2.4)) and not hay_edificio(x, y):
                    auto(x + U(-.12, .12), y + U(-.12, .12), .045, yaw + r.choice((0, 180)) + r.gauss(0, 1.2))
                s += 2.65
            fila += 5.2 if int(fila) % 2 else 11.0
    for vid, w, p in calles:
        if vid in PEATONAL:
            continue
        for lado in (-1, 1):
            d = U(4, 30)
            for a, b in zip(p, p[1:]):
                L = math.dist(a, b)
                while d < L:
                    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
                    o = lado * (w / 2 - 1.05)
                    x, y = a[0] + u[0] * d - u[1] * o, a[1] + u[1] * d + u[0] * o
                    lejos = abs(y - eje(x)) > 330
                    if r.random() < (.12 if lejos else .42) and 6 < d < L - 6 and not en_cruce(x, y, 6) and -540 < x < 2280 and not hay_edificio(x, y):
                        auto(x, y, .075, math.degrees(math.atan2(u[1], u[0])) + (180 if lado > 0 else 0) + r.gauss(0, 1.5))
                    d += U(5.6, 15)
                d -= L
    print('autos estacionados', n)


def letreros(nodos, vias, rotulos, eje):
    """Nombres reales de locales y servicios (OSM) sobre la fachada más cercana a la avenida."""
    L = [(n['t'], n['p']) for n in nodos] + [(v['t'], (sum(q[0] for q in v['p']) / len(v['p']), sum(q[1] for q in v['p']) / len(v['p']))) for v in vias]
    n = 0
    usados = set()
    for t, (x, y) in L:
        nom = t.get('name', '')
        if not nom or len(nom) > 30 or not (t.get('shop') or t.get('tourism') in ('hotel', 'hostel', 'museum') or t.get('amenity') in (
                'restaurant', 'cafe', 'fast_food', 'bar', 'pub', 'pharmacy', 'bank', 'clinic', 'school', 'university', 'fuel', 'dentist', 'kindergarten')):
            continue
        viejo = historico(x, y)
        if (x < 42 or x > 2285 or abs(y - eje(x)) > 120) and not viejo:
            continue
        mejor = None
        for E in edif:
            if 'H' not in E or abs(E['c'][0] - x) > 60 or abs(E['c'][1] - y) > 60:
                continue
            q = E['rect'] or E['p']
            for a, b in zip(q, q[1:] + q[:1]):
                l = math.dist(a, b)
                if l < 3:
                    continue
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                nn = ((b[1] - a[1]) / l, (a[0] - b[0]) / l)
                hacia = nn[1] * (1 if eje(x) > y else -1)
                if viejo:
                    hacia = any(hay_calle(m[0] + nn[0] * k, m[1] + nn[1] * k) for k in (3.5, 5, 6.5, 8))
                if hacia < .5 or hay_edificio(m[0] + nn[0] * 2, m[1] + nn[1] * 2):
                    continue
                d = math.dist(m, (x, y))
                if d < 32 and (mejor is None or d < mejor[0]) and (E['i'], a) not in usados:
                    mejor = (d, E, a, b, m, nn, l)
        if not mejor:
            continue
        d, E, a, b, m, nn, l = mejor
        usados.add((E['i'], a))
        z = min(3.05, E['H'] - .8)
        w = min(l - .4, max(2.2, len(nom) * .26))
        k = max(min(alt(*q) for q in E['p']), max(alt(*q) for q in E['p']) - 1.4)
        ant = nivel(k)
        grupo('Letreros')
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        mat = ('LetreroAzul', 'LetreroRojo', 'LetreroVerde', 'Letrero')[hash_(nom) % 4]
        caja(mat, m[0] + nn[0] * .2, m[1] + nn[1] * .2, z, w, .16, .62, ang, base=True)
        nivel(ant)
        rotulos.append([nom, m[0] + nn[0] * .3, m[1] + nn[1] * .3, z + .31 + k, math.degrees(math.atan2(nn[1], nn[0])),
                        min(40, 100 * w / max(4, len(nom)) * 1.5), 1 if mat == 'Letrero' else 0])
        n += 1
    print('letreros con nombre real', n)


def hash_(s):
    k = 7
    for c in s:
        k = (k * 31 + ord(c)) % 1000003
    return k
