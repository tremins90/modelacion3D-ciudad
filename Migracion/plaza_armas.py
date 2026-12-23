"""Casco histórico de La Serena: Plaza de Armas y edificios emblemáticos, modelados mirando fotografías.

Plantas y posiciones: OpenStreetMap. Fachadas: fotografías de Wikimedia Commons (ver Referencias_centro.md).
Las alturas se estiman por proporción en las fotos; la Intendencia (12,5 m) y la Municipalidad (12 m) figuran en sus fichas municipales.
"""
import math

from malla import (alt, anillo, caja, cinta, dentro, faldon, grupo, limpiar, losa, losa_fina, nivel, quad, torno, tri, triangular, tubo)
from vehiculos import elipsoide

pi, cos, sin = math.pi, math.cos, math.sin
# Edificios de OSM que se construyen aquí y no en ciudad.py
PROPIOS = {225570452, 1462983256, 225571164, 1578342293, 1578342295, 90937552, 557853143, 543555139, 1457625831, 1457625833, 543555136, 557858842,
           565162504, 225571160, 1009729360, 591314400}
C0 = (172.9, 347.3)                     # centro de la pileta


class Cara:
    """Plano de fachada. t va de la izquierda a la derecha de quien la mira; z es altura; s, saliente hacia afuera."""

    def __init__(s, a, b):
        s.a, s.L = a, math.dist(a, b)
        s.u = ((b[0] - a[0]) / s.L, (b[1] - a[1]) / s.L)
        s.n = (-s.u[1], s.u[0])
        s.N = (*s.n, 0)
        s.g = math.atan2(s.u[1], s.u[0])

    def P(s, t, z, q=0.0):
        return (s.a[0] + s.u[0] * t + s.n[0] * q, s.a[1] + s.u[1] * t + s.n[1] * q, z)

    def lado(s, k):
        return (s.u[0] * k, s.u[1] * k, 0)

    def muro(s, m, t0, t1, z0, z1, q=0.0):
        quad(m, s.P(t0, z0, q), s.P(t1, z0, q), s.P(t1, z1, q), s.P(t0, z1, q), s.N)

    def bloque(s, m, t0, t1, z0, z1, q0, q1):
        s.muro(m, t0, t1, z0, z1, q1)
        for t, k in ((t0, -1), (t1, 1)):
            quad(m, s.P(t, z0, q0), s.P(t, z0, q1), s.P(t, z1, q1), s.P(t, z1, q0), s.lado(k))
        for z, k in ((z0, -1), (z1, 1)):
            quad(m, s.P(t0, z, q0), s.P(t1, z, q0), s.P(t1, z, q1), s.P(t0, z, q1), (0, 0, k))

    def silueta(s, m, pts, q0, q1, atras=True):
        """Polígono (t, z) extruido entre dos salientes."""
        p = limpiar(pts, .004)
        for a, b, c in triangular(p):
            tri(m, s.P(*a, q1), s.P(*b, q1), s.P(*c, q1), s.N)
            if atras:
                tri(m, s.P(*a, q0), s.P(*b, q0), s.P(*c, q0), tuple(-k for k in s.N))
        for a, b in zip(p, p[1:] + p[:1]):
            d = (b[1] - a[1], a[0] - b[0])
            quad(m, s.P(*a, q0), s.P(*b, q0), s.P(*b, q1), s.P(*a, q1), (s.u[0] * d[0], s.u[1] * d[0], d[1]))

    def cornisa(s, m, t0, t1, z, alto=.4, vuelo=.35, q=0.0):
        """Tres molduras escalonadas."""
        for k, (h0, h1, v) in enumerate(((0, .35, .35), (.35, .7, .7), (.7, 1, 1))):
            s.bloque(m, t0 - vuelo * v * .5, t1 + vuelo * v * .5, z + alto * h0, z + alto * h1, q, q + vuelo * v)

    @staticmethod
    def contorno(t, z, w, h, arco, m=12):
        """Borde del vano, desde abajo a la izquierda hasta abajo a la derecha."""
        r = w / 2
        if arco == 'punto':
            return [(t - r, z)] + [(t - r * cos(pi * i / m), z + h - r + r * sin(pi * i / m)) for i in range(m + 1)] + [(t + r, z)]
        if arco == 'rebajado':
            f = w * .2
            return [(t - r, z)] + [(t - r + w * i / m, z + h - f + f * sin(pi * i / m)) for i in range(m + 1)] + [(t + r, z)]
        return [(t - r, z), (t - r, z + h), (t + r, z + h), (t + r, z)]

    def vano(s, mat, t, z, w, h, arco=None, marco='MarcoBlanco', bm=.16, sal=.1, q=0.0, hojas=2, carp='MaderaBarniz', reja=False, alf=True, cuadros=2):
        """Ventana o puerta con marco en relieve, carpintería, alféizar y reja opcional."""
        c = s.contorno(t, z, w, h, arco)
        ct = (t, z + h * .4)
        for a, b in zip(c, c[1:] + c[:1]):
            tri(mat, s.P(*ct, q + .02), s.P(*a, q + .02), s.P(*b, q + .02), s.N)
        if bm:
            e = s.contorno(t, z, w + 2 * bm, h + bm, arco)
            for a, b, d, f in zip(c, c[1:], e, e[1:]):
                quad(marco, s.P(*a, q + sal), s.P(*b, q + sal), s.P(*f, q + sal), s.P(*d, q + sal), s.N)
                quad(marco, s.P(*a, q), s.P(*b, q), s.P(*b, q + sal), s.P(*a, q + sal), s.lado(1 if a[0] < t else -1) if abs(a[0] - b[0]) < .01 else (0, 0, -1))
                quad(marco, s.P(*d, q), s.P(*f, q), s.P(*f, q + sal), s.P(*d, q + sal), s.lado(-1 if a[0] < t else 1) if abs(a[0] - b[0]) < .01 else (0, 0, 1))
        r = w / 2
        zi = z + h - (r if arco == 'punto' else w * .2 if arco else 0)
        if mat == 'Vidrio':
            for k in range(hojas + 1):
                x = t - r + w * k / hojas
                s.bloque(carp, max(t - r, x - .035), min(t + r, x + .035), z, zi if arco else z + h, q + .02, q + .07)
            for k in range(cuadros + 1):
                y = z + (zi - z) * k / cuadros
                s.bloque(carp, t - r, t + r, max(z, y - .03), y + .03, q + .02, q + .06)
            if arco == 'punto' and r > .4:
                for g in (pi / 4, pi / 2, 3 * pi / 4):
                    tubo(carp, s.P(t, zi, q + .05), s.P(t + r * cos(g), zi + r * sin(g), q + .05), .025, lados=4)
        elif mat != 'Hueco':       # puerta: tableros
            for k in range(hojas):
                x0, x1 = t - r + w * k / hojas, t - r + w * (k + 1) / hojas
                for y0, y1 in ((.05, .3), (.36, .64), (.7, .97)):
                    s.bloque(mat, x0 + w * .05, x1 - w * .05, z + (zi - z) * y0, z + (zi - z) * y1, q + .02, q + .06)
                s.bloque(mat, x0 - .02 if k else x0, x0 + .02, z, zi, q + .02, q + .075)
        if alf and z > .6 and mat == 'Vidrio':
            s.bloque(marco, t - r - bm - .08, t + r + bm + .08, z - .13, z, q, q + sal + .1)
        if reja:
            v = .3
            for k in range(int((w + .1) / .13) + 1):
                x = t - r - .05 + k * .13
                tubo('Metal', s.P(x, z - .1, q + v), s.P(x, zi + .1, q + v), .011, lados=4)
            for y in (z - .05, (z + zi) / 2, zi + .05):
                s.bloque('Metal', t - r - .12, t + r + .12, y - .015, y + .015, q + v - .012, q + v + .012)
                for k in (-1, 1):
                    tubo('Metal', s.P(t + k * (r + .1), y, q), s.P(t + k * (r + .1), y, q + v), .012, lados=4)
            for k in range(9):
                a, b = pi * k / 9, pi * (k + 1) / 9
                f = min(.5, r * .6)
                tubo('Metal', s.P(t - (r + .05) * cos(a), zi + .05 + f * sin(a), q + v), s.P(t - (r + .05) * cos(b), zi + .05 + f * sin(b), q + v), .014, lados=4)
            tubo('Metal', s.P(t, zi + f, q + v), s.P(t, zi + f + .4, q + v), .016, .003, 4)

    def balaustres(s, m, t0, t1, z, h=.8, q=0.0, paso=.24, gros=.16):
        s.bloque(m, t0, t1, z, z + h * .13, q - gros / 2, q + gros / 2)
        s.bloque(m, t0, t1, z + h * .86, z + h, q - gros * .65, q + gros * .65)
        n = max(1, int((t1 - t0) / paso))
        for i in range(n):
            t = t0 + (t1 - t0) * (i + .5) / n
            torno(m, s.P(t, z + h * .13, q), (0, 0, 1), [(.035, 0), (.065, h * .2), (.03, h * .48), (.05, h * .73)], 7)

    def pinaculo(s, m, t, z, h=1.0, q=0.0):
        s.bloque(m, t - .17, t + .17, z, z + h * .3, q - .17, q + .17)
        torno(m, s.P(t, z + h * .3, q), (0, 0, 1), [(.13, 0), (.17, h * .08), (.11, h * .16), (.1, h * .5), (.05, h * .62), (.08, h * .67), (.001, h * .74)], 10)

    def columna(s, m, t, z, h, r=.2, q=0.3):
        s.bloque(m, t - r * 1.35, t + r * 1.35, z, z + r * .9, q - r * 1.35, q + r * 1.35)
        torno(m, s.P(t, z + r * .9, q), (0, 0, 1), [(r * 1.2, 0), (r, r * .4), (r * .96, h * .5), (r * .84, h - r * 2.6), (r * 1.15, h - r * 2.1)], 14)
        s.bloque(m, t - r * 1.35, t + r * 1.35, z + h - r * 1.3, z + h, q - r * 1.35, q + r * 1.35)

    def pilastra(s, m, t, z0, z1, w=.6, q=0.0, sal=.16):
        s.bloque(m, t - w / 2, t + w / 2, z0, z1, q, q + sal)
        s.bloque(m, t - w * .62, t + w * .62, z0, z0 + .4, q, q + sal * 1.5)
        s.bloque(m, t - w * .6, t + w * .6, z1 - .5, z1 - .36, q, q + sal * 1.4)
        s.bloque(m, t - w * .68, t + w * .68, z1 - .2, z1, q, q + sal * 1.7)

    def arqueria(s, m, t0, t1, z0, z1, n, w, h, q0, q1, clave=None):
        """Muro perforado por n arcos de medio punto, con intradós."""
        paso = (t1 - t0) / n
        r, k = w / 2, 14
        for i in range(n):
            c = t0 + paso * (i + .5)
            e = s.contorno(c, z0, w, h, 'punto', k)
            for q, nn in ((q1, s.N), (q0, tuple(-j for j in s.N))):
                for a, b in ((c - paso / 2, c - r), (c + r, c + paso / 2)):
                    quad(m, s.P(a, z0, q), s.P(b, z0, q), s.P(b, z1, q), s.P(a, z1, q), nn)
                for a, b in zip(e[1:-1], e[2:-1]):
                    quad(m, s.P(*a, q), s.P(*b, q), s.P(b[0], z1, q), s.P(a[0], z1, q), nn)
            for a, b in zip(e, e[1:]):
                quad(m, s.P(*a, q0), s.P(*b, q0), s.P(*b, q1), s.P(*a, q1), (s.u[0] * (c - (a[0] + b[0]) / 2), s.u[1] * (c - (a[0] + b[0]) / 2), z0 + h * .5 - (a[1] + b[1]) / 2))
            if clave:
                f = s.contorno(c, z0, w + .5, h + .25, 'punto', k)
                for a, b, d, g in zip(e[1:-1], e[2:-1], f[1:-1], f[2:-1]):
                    quad(clave, s.P(*a, q1 + .05), s.P(*b, q1 + .05), s.P(*g, q1 + .05), s.P(*d, q1 + .05), s.N)
        quad(m, s.P(t0, z1, q0), s.P(t1, z1, q0), s.P(t1, z1, q1), s.P(t0, z1, q1), (0, 0, 1))

    def farol(s, t, z, q=0.0):
        tubo('Metal', s.P(t, z + .5, q), s.P(t, z + .5, q + .55), .02, lados=5)
        c = s.P(t, z, q + .55)
        torno('Metal', c, (0, 0, 1), [(.05, -.05), (.09, 0)], 6, False)
        torno('Lampara', c, (0, 0, 1), [(.09, 0), (.17, .34)], 6, False)
        torno('Metal', c, (0, 0, 1), [(.2, .34), (.12, .46), (.03, .52), (.001, .56)], 6, False)


def base_de(p, extra=.05):
    z = [alt(*q) for q in p]
    return max(min(z), max(z) - .5) + extra


def caras(p):
    """Caras de una planta, miradas desde afuera."""
    p = limpiar(p, .08)
    return [Cara(b, a) for a, b in zip(p, p[1:] + p[:1])]


def cuerpo(p, H, mat, techo='TechoGris', z0=-2.0, zoc=None, pretil=0.0):
    p = limpiar(p, .08)
    for c in caras(p):
        c.muro(mat, 0, c.L, z0, H)
        if zoc:
            c.bloque(zoc, 0, c.L, z0, .7, 0, .06)
        if pretil:
            c.bloque(mat, 0, c.L, H, H + pretil, -.22, 0)
            c.bloque('MarcoBlanco', -.05, c.L + .05, H + pretil, H + pretil + .09, -.3, .1)
    losa(techo, p, H)


def tejado(a, b, c, d, h, pend=.32, mat='Teja', vuelo=.7, canes=True):
    """Cuatro aguas sobre a-b-c-d con alero y canecillos de madera."""
    if math.dist(a, b) < math.dist(b, c):
        a, b, c, d = b, c, d, a
    L, W = math.dist(a, b), math.dist(b, c)
    u, v = ((b[0] - a[0]) / L, (b[1] - a[1]) / L), ((d[0] - a[0]) / W, (d[1] - a[1]) / W)
    P = lambda s, t, z: (a[0] + u[0] * s + v[0] * t, a[1] + u[1] * s + v[1] * t, z)
    e = vuelo
    A, B, C, D = P(-e, -e, h), P(L + e, -e, h), P(L + e, W + e, h), P(-e, W + e, h)
    k = W / 2 + e
    z = h + k * pend
    if L > W + .5:
        m0, m1 = P(k - e, W / 2, z), P(L + e - k, W / 2, z)
    else:
        m0 = m1 = P(L / 2, W / 2, z)
    faldon(mat, A, B, m1, m0)
    faldon(mat, C, D, m0, m1)
    faldon(mat, B, C, m1, m1)
    faldon(mat, D, A, m0, m0)
    for p, q in ((A, B), (B, C), (C, D), (D, A)):
        n = (q[1] - p[1], p[0] - q[0], 0)
        quad('MaderaBarniz', (*p[:2], h - .16), (*q[:2], h - .16), q, p, n)
        lar = math.dist(p, q)
        w = ((q[0] - p[0]) / lar, (q[1] - p[1]) / lar)
        if canes:
            for i in range(int(lar / .75)):
                t = .4 + i * .75
                caja('MaderaBarniz', p[0] + w[0] * t - w[1] * e * .5, p[1] + w[1] * t + w[0] * e * .5, h - .2, .11, e, .16, math.atan2(w[1], w[0]), base=True)
        # tejas del borde en relieve
        for i in range(int(lar / .24)):
            t = .12 + i * .24
            c0 = (p[0] + w[0] * t, p[1] + w[1] * t, h + .03)
            tubo(mat, c0, (c0[0] - w[1] * .35, c0[1] + w[0] * .35, h + .03 + .35 * pend), .075, lados=6)
    quad('MaderaBarniz', *[(q[0], q[1], h - .02) for q in (A, B, C, D)], (0, 0, -1))
    return z


def cruz(m, x, y, z, h=1.6, g=0.0):
    r = h * .03
    tubo(m, (x, y, z), (x, y, z + h), r, lados=6)
    tubo(m, (x - h * .28 * cos(g), y - h * .28 * sin(g), z + h * .68), (x + h * .28 * cos(g), y + h * .28 * sin(g), z + h * .68), r, lados=6)


def bandera(x, y, z, h, giro=0.0, w=2.7):
    """Bandera chilena ondeando en un asta."""
    tubo('MetalClaro', (x, y, z), (x, y, z + h), .055, .03, 10)
    elipsoide('Bronce', (x, y, z + h + .06), .07, .07, .07, n=8)
    a = w * 2 / 3
    n = 14

    def p(i, k):
        s = w * i / n
        o = .16 * sin(i * .75) * (i / n) + .05 * sin(i * 1.9)
        return (x + s * cos(giro) - o * sin(giro), y + s * sin(giro) + o * cos(giro), z + h - .15 - a * k - .22 * (i / n) ** 1.5)
    for i in range(n):
        izq = i < n / 3
        for k0, k1, m in ((0, .5, 'BanderaAzul' if izq else 'MarcoBlanco'), (.5, 1, 'BanderaRoja')):
            for s in (-1, 1):
                q = [p(i, k0), p(i + 1, k0), p(i + 1, k1), p(i, k1)]
                q = [(c[0] - s * .004 * sin(giro), c[1] + s * .004 * cos(giro), c[2]) for c in q]
                quad(m, *q, (-s * sin(giro), s * cos(giro), 0))
    c = p(n / 6, .25)
    for s in (-1, 1):
        o = (-sin(giro) * s * .05, cos(giro) * s * .05)
        P = [(c[0] + o[0] + (.3 if i % 2 == 0 else .12) * a * .5 * sin(i * pi / 5) * cos(giro), c[1] + o[1] + (.3 if i % 2 == 0 else .12) * a * .5 * sin(i * pi / 5) * sin(giro),
              c[2] + (.3 if i % 2 == 0 else .12) * a * .5 * cos(i * pi / 5)) for i in range(10)]
        for q, r in zip(P, P[1:] + P[:1]):
            tri('MarcoBlanco', (c[0] + o[0], c[1] + o[1], c[2]), q, r, (*o, 0))


def torre_cuadrada(m, x, y, g, lado, z0, z1, vanos=(), marco=None, cor=.45):
    """Cuerpo de torre con pilastras en las esquinas; vanos = (ancho, alto, z, material)."""
    h = lado / 2
    E = [(x + cos(g) * i * h - sin(g) * j * h, y + sin(g) * i * h + cos(g) * j * h) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    R = []
    for a, b in zip(E, E[1:] + E[:1]):
        c = Cara(b, a)
        c.muro(m, 0, c.L, z0, z1)
        for t in (lado * .09, lado * .91):
            c.pilastra(m, t, z0, z1, lado * .13, sal=.12)
        for w, al, z, mat in vanos:
            c.vano(mat, c.L / 2, z, w, al, 'punto', marco or m, .2, .12, hojas=2)
        c.cornisa(m, 0, c.L, z1, cor, cor * .9)
        R.append(c)
    losa(m, E, z1 + cor)
    return R


# ================================================================ edificios
def catedral():
    """Piedra sillar, planta basilical y torre centrada en el eje de la fachada (Juan Herbage, 1844-1856)."""
    M = 'PiedraCatedral'
    a, b = (103.7, 327.0), (106.9, 305.0)
    f = Cara(a, b)
    ant = nivel(base_de([a, b]))
    grupo('Centro_Catedral')
    W, H, D = f.L, 9.6, 53.0
    atras = lambda t, d: f.P(t, 0, -d)[:2]
    izq, der = Cara(atras(0, D), a), Cara(b, atras(W, D))
    fondo = Cara(atras(W, D), atras(0, D))
    for c in (f, izq, der, fondo):
        c.muro(M, 0, c.L, -2, H)
        c.bloque(M, 0, c.L, -2, .9, 0, .18)
        c.bloque(M, 0, c.L, H - 1.5, H - 1.32, 0, .1)
        c.cornisa(M, 0, c.L, H, .7, .6)
        for i in range(int(c.L / .5)):                 # dentículos
            c.bloque(M, .15 + i * .5, .38 + i * .5, H - .2, H, 0, .2)
    for c in (izq, der):
        n = 8
        for i in range(n + 1):
            c.pilastra(M, .5 + (c.L - 1) * i / n, .9, H, .85, sal=.24)
        for i in range(n):
            c.vano('Vidrio', .5 + (c.L - 1) * (i + .5) / n, 3.6, 1.7, 3.5, 'punto', M, .28, .14, hojas=2, carp='Metal', cuadros=3)
    # Fachada: seis pilastras, puerta en arco, puertas laterales, frontón
    for t in (.6, 4.3, 7.3, W - 7.3, W - 4.3, W - .6):
        f.pilastra(M, t, .9, H, .95, sal=.32)
    f.vano('Puerta', W / 2, .5, 3.4, 6.4, 'punto', M, .42, .3, hojas=2)
    f.muro(M, W / 2 - 1.7, W / 2 + 1.7, 4.7, 4.95, .12)
    for t in (2.45, W - 2.45, 5.8, W - 5.8):
        if t in (2.45, W - 2.45):
            f.vano('Puerta', t, .5, 1.7, 3.7, 'punto', M, .25, .18)
        f.bloque(M, t - .75, t + .75, 6.0, 7.3, 0, .09)
    f.silueta(M, [(3.2, H + .7), (W - 3.2, H + .7), (W / 2, H + 2.7)], -.8, .45)
    f.silueta(M, [(4.6, H + .9), (W - 4.6, H + .9), (W / 2, H + 2.35)], .45, .5, False)
    for k in (0, 1, 2):
        f.bloque('Vereda', W / 2 - 5 + k * .45, W / 2 + 5 - k * .45, -1, .15 + k * .15, 0, 1.7 - k * .4)
    # Cubierta y pretil lateral
    P = f.P
    r0, r1 = P(W / 2, H + 3.6, -4), P(W / 2, H + 3.6, -D)
    faldon('ZincOxido', P(0, H + .7, -4), P(0, H + .7, -D), r1, r0)
    faldon('ZincOxido', P(W, H + .7, -D), P(W, H + .7, -4), r0, r1)
    tri(M, P(0, H + .7, -D), P(W, H + .7, -D), r1, tuple(-k for k in f.N))
    losa(M, [P(0, 0, 0)[:2], P(0, 0, -4.2)[:2], P(W, 0, -4.2)[:2], P(W, 0, 0)[:2]], H + .7)
    tri(M, P(0, H + .7, -4), P(W, H + .7, -4), r0, f.N)
    for i in range(9):
        for t in (.35, W - .35):
            q = P(t, H + .7, -6 - i * 5.6)
            anillo('Metal', q[0], q[1], [(.07, q[2]), (.09, q[2] + .5), (.16, q[2] + .55), (.001, q[2] + .8)], 8)
    # Ábside
    q = f.P(W * .62, 0, -D)
    anillo(M, q[0], q[1], [(5.6, -2), (5.6, 7.4), (5.95, 7.5), (5.95, 7.9)], 28, tapa=False)
    anillo('ZincOxido', q[0], q[1], [(5.95, 7.9), (.01, 10.4)], 28, tapa=False)
    # Sacristía y capilla lateral del costado norte
    cuerpo([(63, 339.4), (59.4, 339.1), (58.8, 347.7), (39.8, 341.4), (41.6, 327.1), (52, 327.7), (52, 321), (64.3, 322.8)], 6.2, M, 'ZincOxido')
    # Torre
    x, y = P(W / 2, 0, -3.9)[:2]
    g = f.g
    c1 = torre_cuadrada(M, x, y, g, 7.4, H, 18.6, [(1.7, 2.5, 13.2, 'Vidrio')], cor=.7)
    for c in c1:
        c.bloque(M, 1.6, c.L - 1.6, 11.4, 11.6, 0, .1)
        t0 = c.P(c.L / 2, 17.05, 0)
        torno(M, t0, c.N, [(.95, .02), (.95, .14), (.78, .16)], 26, False)
        torno('MarcoBlanco', t0, c.N, [(.78, .1), (.001, .1)], 26, False)
        for i in range(12):
            w = i * pi / 6
            tubo('PlasticoNegro', c.P(c.L / 2 + .6 * sin(w), 17.05 + .6 * cos(w), .12), c.P(c.L / 2 + .72 * sin(w), 17.05 + .72 * cos(w), .12), .025, lados=4)
        for w, l in ((-.9, .42), (1.9, .62)):
            tubo('PlasticoNegro', c.P(c.L / 2, 17.05, .13), c.P(c.L / 2 + l * sin(w), 17.05 + l * cos(w), .13), .03, lados=4)
        c.balaustres(M, .35, c.L - .35, 19.3, .95, .1, .32, .2)
        c.bloque(M, -.35, .45, 19.3, 20.4, -.45, .35)
    z = 19.3
    # Segundo cuerpo ochavado con campanario
    R = 2.75
    E = [(x + R * cos(g + pi / 8 + i * pi / 4) / cos(pi / 8), y + R * sin(g + pi / 8 + i * pi / 4) / cos(pi / 8)) for i in range(8)]
    for i, (p, q) in enumerate(zip(E, E[1:] + E[:1])):
        c = Cara(q, p)
        c.muro(M, 0, c.L, z, z + 7.6)
        for t in (.14, c.L - .14):
            c.columna(M, t, z + 1.5, 5.4, .16, .12)
        c.bloque(M, 0, c.L, z, z + 1.5, 0, .22)
        c.vano('Hueco', c.L / 2, z + 1.9, 1.15, 4.2, 'punto', M, .14, .1)
        if i % 2 == 0:
            c.silueta(M, [(-.1, z + 8.1), (c.L + .1, z + 8.1), (c.L / 2, z + 9.0)], -.3, .35)
        c.cornisa(M, 0, c.L, z + 6.9, .7, .5)
    losa(M, E, z + 7.6)
    anillo(M, x, y, [(2.75, z + 7.6), (2.75, z + 8.3), (2.68, z + 9.0), (2.45, z + 9.8), (2.0, z + 10.6), (1.4, z + 11.2), (1.0, z + 11.45), (1.05, z + 11.55),
                     (1.05, z + 11.75)], 32, tapa=False)
    for i in range(8):
        w = i * pi / 4 + g
        tubo(M, (x + .72 * cos(w), y + .72 * sin(w), z + 11.7), (x + .72 * cos(w), y + .72 * sin(w), z + 13.2), .13, lados=8)
    anillo('Hueco', x, y, [(.5, z + 11.7), (.5, z + 13.2)], 12, tapa=False)
    anillo(M, x, y, [(1.0, z + 13.15), (1.05, z + 13.4), (.85, z + 13.6), (.6, z + 14.1), (.2, z + 14.5), (.12, z + 14.8)], 20, tapa=False)
    cruz('Metal', x, y, z + 14.7, 1.7, g)
    nivel(ant)


def ventanas(c, filas, ts, **k):
    for z, w, h, arco in filas:
        for t in ts:
            c.vano('Vidrio', t, z, w, h, arco, **k)


def arzobispado():
    M = 'MuroBlanco'
    p = [(59.8, 353.6), (89.2, 357.4), (90.8, 339.1), (79.2, 337.7), (63.3, 336.1), (64.1, 328.2), (102.8, 332.0), (99.1, 366.6), (70.9, 363.4), (65.9, 365.8), (58.8, 366.1)]
    ant = nivel(base_de([(99.1, 366.6), (102.8, 332)]))
    grupo('Centro_Arzobispado')
    cuerpo(p, 10.6, M, 'Teja', zoc=None)
    f = Cara((99.1, 366.6), (102.8, 332.0))
    L, m = f.L, f.L / 2
    for z in (3.6, 7.0):
        f.bloque(M, 0, L, z, z + .16, 0, .12)
    f.cornisa(M, 0, L, 10.3, .5, .4)
    for lado in (-1, 1):
        for d, doble in ((4.6, False), (8.0, True), (12.3, False), (15.0, True)):
            t = m + lado * d
            for o in ((-.62, .62) if doble else (0,)):
                if .8 < t + o < L - .8:
                    f.vano('Vidrio', t + o, 7.7, 1.0, 1.75, 'punto', M, .13, .09, carp='MetalClaro')
                    f.vano('Vidrio', t + o, 4.6, 1.05, 1.5, None, M, .1, .07, carp='MetalClaro')
        f.vano('Puerta', m + lado * 12.6, .1, 1.35, 2.7, 'punto', M, .14, .1)
        f.vano('Vidrio', m + lado * 8.0, 1.2, 2.4, 1.5, None, M, .12, .08, hojas=3, carp='MetalClaro', reja=lado > 0)
        f.vano('Vidrio', m + lado * 4.4, 1.3, .9, .9, None, M, .1, .07, carp='Metal')
    # Portada central con remate mixtilíneo
    for t in (m - 2.0, m + 2.0):
        f.pilastra(M, t, 0, 10.3, .5, sal=.22)
    f.vano('Puerta', m, .1, 1.8, 3.1, 'punto', M, .4, .22)
    f.bloque(M, m - 2.5, m + 2.5, 3.85, 4.05, 0, 1.0)
    f.balaustres(M, m - 2.4, m + 2.4, 4.05, .9, .85)
    f.vano('Vidrio', m, 4.1, 1.5, 2.5, None, M, .22, .16, carp='MetalClaro', alf=False)
    f.silueta(M, [(m - 1.4, 6.85), (m + 1.4, 6.85), (m + .8, 7.3), (m, 7.75), (m - .8, 7.3)], 0, .24, False)
    f.vano('Vidrio', m, 8.0, 1.0, 1.9, 'punto', M, .24, .2, carp='MetalClaro')
    g = [(m - 3.2, 10.8), (m + 3.2, 10.8)] + [(m + 3.2 - .9 * (1 - cos(i * pi / 10)), 10.8 + .75 * sin(i * pi / 10)) for i in range(1, 6)] + \
        [(m + 2.0 * cos(i * pi / 12), 11.75 + 1.25 * sin(i * pi / 12)) for i in range(13)] + [(m - 3.2 + .9 * (1 - cos(i * pi / 10)), 10.8 + .75 * sin(i * pi / 10)) for i in range(5, 0, -1)]
    f.silueta(M, g, -.35, .12)
    c = f.P(m, 13.0, -.1)
    cruz('Marmol', *c, 1.5, f.g)
    for lado in (-1, 1):
        q = f.P(m + lado * 2.6, 4.2, .5)
        bandera(*q, 4.0, f.g + (.2 if lado > 0 else pi - .2), 1.5) if lado < 0 else None
    nivel(ant)


def balcon(c, t0, t1, z, n, m='Almagre', techo=True):
    """Balcón cajón limeño: ménsulas, baranda de balaustres, pilastras y cornisa con pináculos."""
    c.bloque(m, t0 - .15, t1 + .15, z - .25, z, 0, .85)
    c.bloque(m, t0, t1, z - .5, z - .25, 0, .6)
    w = (t1 - t0) / n
    for i in range(n + 1):
        t = t0 + w * i
        c.silueta(m, [(t - .16, z - .95), (t + .16, z - .95), (t + .16, z - .25), (t - .16, z - .25)], 0, .5)
        c.bloque(m, t - .17, t + .17, z, z + 2.7, .45, .8)
        c.bloque(m, t - .09, t + .09, z + .95, z + 2.4, .8, .87)
        if techo:
            c.pinaculo(m, t, z + 3.05, .8, .6)
    for i in range(n):
        a, b = t0 + w * i + .17, t0 + w * (i + 1) - .17
        c.balaustres(m, a, b, z, .9, .65, .2, .14)
    if techo:
        c.bloque(m, t0 - .2, t1 + .2, z + 2.7, z + 2.85, 0, .9)
        c.bloque(m, t0 - .32, t1 + .32, z + 2.85, z + 3.05, 0, 1.05)


def corte():
    """Tribunales y Corte de Apelaciones (1937): blanco con portada y balcones en almagre."""
    M, A = 'MuroBlanco', 'Almagre'
    p = [(98.9, 368.3), (70.6, 366.5), (69.8, 372.1), (60.5, 371.2), (59.4, 380.5), (57.7, 396.1), (56.6, 408.9), (94.0, 407.8)]
    ant = nivel(base_de([(94, 407.8), (98.9, 368.3)]))
    grupo('Centro_Corte')
    cuerpo(p, 10.4, M, zoc=A)
    f = Cara((94.0, 407.8), (98.9, 368.3))
    L = f.L
    # Cuerpo central más alto
    c0, c1, m = 8.0, 25.5, 16.6
    q = [f.P(c0, 0, 0)[:2], f.P(c1, 0, 0)[:2], f.P(c1, 0, -9)[:2], f.P(c0, 0, -9)[:2]]
    cuerpo(q, 12.6, M, z0=10.0)
    g = [(m - 4.6, 12.6), (m + 4.6, 12.6), (m + 4.0, 13.15), (m + 3.2, 13.3)] + [(m + 2.9 * cos(i * pi / 14), 13.45 + 1.05 * sin(i * pi / 14)) for i in range(15)] + [(m - 3.2, 13.3), (m - 4.0, 13.15)]
    f.silueta(M, g, -.3, .02)
    for lado in (-1, 1):
        f.pinaculo(A, m + lado * 3.9, 13.1, 1.7, -.15)
        t = m + lado * 6.6
        f.balaustres(A, t - 1.6, t + 1.6, 12.6, .7, -.12)
        f.pinaculo(A, m + lado * 8.4, 12.7, .8, -.15)
        torno(A, f.P(m + lado * 5.0, 12.95, -.2), f.N, [(.36, 0), (.36, .28), (.001, .28)], 14, False)
    f.balaustres(A, .4, 7.4, 10.4, .8, -.15)
    f.balaustres(A, c1 + .5, L - .4, 10.4, .8, -.15)
    for t in (.3, 7.7, L - .3):
        f.pinaculo(A, t, 10.4, 1.7, -.15)
    d = dict(marco='PlasticoNegro', bm=.05, sal=.05, carp='Metal')
    # Piso 3
    for t in (11.0, 22.2):
        f.vano('Vidrio', t, 8.8, 2.3, 1.6, None, hojas=4, **d)
    for t in (27.2, 30.4, 33.6, 36.8):
        f.vano('Vidrio', t, 7.9, 1.4, 1.5, None, hojas=3, **d)
    for i in (-1, 0, 1):
        f.vano('Vidrio', m + i * 1.6, 8.7, 1.05, 2.1, 'punto', M, .1, .1, carp='Metal')
    for i in range(4):
        f.columna(A, m - 2.4 + i * 1.6, 8.6, 1.7, .11, .14)
    # Piso 2
    for t in (11.0, 22.2):
        f.vano('Vidrio', t, 5.0, 2.3, 1.7, None, hojas=4, **d)
    f.vano('Vidrio', 3.9, 4.9, 2.6, 2.0, None, hojas=4, **d)
    balcon(f, 1.5, 6.3, 4.5, 1)
    for i in range(4):
        f.vano('Vidrio', 27.1 + i * 3.1, 4.9, 1.35, 1.9, None, hojas=3, **d)
    balcon(f, 25.6, 38.2, 4.5, 4)
    # Piso 1
    for t in (3.9, 11.0, 22.2, 27.3, 30.2, 33.6, 36.8):
        f.vano('Vidrio', t, 1.25, 1.75, 2.1, 'rebajado', M, .08, .06, carp='Metal', hojas=3, reja=True)
    # Portada
    f.bloque(A, m - 4.0, m + 4.0, 0, .8, 0, .7)
    for lado in (-1, 1):
        for t, h, r in ((m + lado * 2.35, 4.2, .24), (m + lado * 3.3, 3.6, .2)):
            f.bloque(A, t - .42, t + .42, 0, 4.3, 0, .25)
            f.columna(A, t, .8, h - .5, r, .5)
        f.bloque(A, m + lado * 2.35 - .45, m + lado * 2.35 + .45, 4.3, 7.3, 0, .3)
        f.columna(A, m + lado * 2.35, 5.0, 2.3, .16, .45)
        f.pinaculo(A, m + lado * 2.35, 7.7, 1.0, .35)
        f.pinaculo(A, m + lado * 3.7, 4.75, 1.1, .4)
        torno(A, f.P(m + lado * 3.2, 5.2, 0), f.N, [(.5, 0), (.5, .22), (.3, .28), (.001, .3)], 18, False)
        f.silueta(A, [(m + lado * 2.7, 7.6), (m + lado * .5, 8.45), (m + lado * .5, 8.15), (m + lado * 2.7, 7.3)][::lado], 0, .6)
    f.bloque(A, m - 4.1, m + 4.1, 4.3, 4.7, 0, .75)
    f.vano('Puerta', m, .1, 2.5, 3.6, 'punto', A, .3, .22)
    f.bloque(A, m - 1.9, m + 1.9, 4.7, 4.95, 0, .95)
    f.balaustres(A, m - 1.8, m + 1.8, 4.95, .85, .8)
    f.vano('Vidrio', m, 5.2, 2.5, 1.7, None, hojas=4, **d)
    f.bloque(A, m - 2.9, m + 2.9, 7.2, 7.45, 0, .55)
    f.silueta(A, [(m - .45, 7.6), (m + .45, 7.6), (m + .5, 8.3), (m, 8.75), (m - .5, 8.3)], 0, .5)
    f.farol(m - 4.7, 5.6)
    f.farol(m + 4.7, 5.6)
    bandera(*f.P(m, 14.2, -.2), 3.6, f.g + 2.6, 2.0)
    # Costado por Prat
    s = Cara((56.6, 408.9), (94.0, 407.8))
    for i in range(9):
        t = 2.6 + i * 4.05
        s.vano('Vidrio', t, 1.25, 1.6, 2.1, 'rebajado', M, .08, .06, carp='Metal', hojas=3, reja=True)
        s.vano('Vidrio', t, 4.9, 1.4, 1.8, None, hojas=3, **d)
        s.vano('Vidrio', t, 7.9, 1.4, 1.5, None, hojas=3, **d)
    balcon(s, 30.6, 36.2, 4.5, 2)
    s.balaustres(A, .3, s.L - .3, 10.4, .8, -.15)
    nivel(ant)


def municipalidad():
    M, A = 'MuroCrema', 'Almagre'
    p = [(56.6, 408.9), (37.3, 409.8), (38.1, 404.1), (36.5, 404.0), (38.8, 374.7), (44.2, 374.7), (44.6, 369.3), (60.5, 371.2), (59.4, 380.5), (47.5, 379.3), (46.1, 395.1), (57.7, 396.1)]
    ant = nivel(base_de([(37.3, 409.8), (56.6, 408.9)]))
    grupo('Centro_Municipalidad')
    cuerpo(p, 11.2, M, zoc='Zocalo')
    f = Cara((37.3, 409.8), (56.6, 408.9))
    L, m = f.L, f.L * .56
    d = dict(marco='MarcoBlanco', bm=.12, sal=.08, carp='MaderaBarniz')
    f.cornisa(M, 0, L, 11.0, .45, .4)
    for t in (2.2, 5.8, 9.0, 13.0, 16.6):
        if abs(t - m) > 1.6:
            f.vano('Vidrio', t, 1.3, 1.6, 2.2, 'rebajado', hojas=2, reja=True, **d)
        f.vano('Vidrio', t, 8.2, 1.2, 1.8, 'punto', hojas=2, **d)
        f.vano('Vidrio', t, 5.0, 1.4, 1.8, None, hojas=2, **d)
    balcon(f, m - 2.6, m + 2.6, 4.6, 2, 'MaderaBarniz')
    f.vano('Puerta', m, .1, 2.4, 3.4, 'punto', 'PiedraIglesia', .45, .25)
    f.silueta(M, [(m - 3, 11.4), (m + 3, 11.4), (m + 2.2, 12.2), (m + 1.2, 12.4), (m, 13.2), (m - 1.2, 12.4), (m - 2.2, 12.2)], -.3, .05)
    f.farol(m - 2.2, 2.6)
    f.farol(m + 2.2, 2.6)
    bandera(*f.P(m, 13.1, -.2), 3.4, f.g + 2.4, 1.9)
    nivel(ant)


def intendencia():
    """Edwin Weill, Plan Serena (1952): portal de piedra, tres pisos y teja; alas en terracota con balaustrada."""
    M, T, P_ = 'MuroIntendencia', 'MuroTeja', 'PiedraRosa'
    p = [(193.3, 472.7), (191.9, 435.3), (191.6, 429.8), (179.4, 430.1), (143.5, 431.0), (143.4, 432.6), (123.0, 434.0), (123.5, 452.6), (127.1, 452.5), (127.9, 469.4), (145.5, 470.8),
         (145.0, 445.1), (178.4, 444.5), (179.2, 469.3), (188.1, 469.6), (188.1, 472.7)]
    ant = nivel(base_de([(179.4, 428.4), (143.5, 429.5)]) + .75)
    grupo('Centro_Intendencia')
    f = Cara((179.4, 428.2), (143.5, 429.5))
    L = f.L
    # Portal con ocho arcos y terraza
    f.arqueria(P_, 0, L, 0, 5.6, 8, 3.15, 4.3, -.7, 0, 'PiedraIglesia')
    f.bloque(P_, -.1, L + .1, 5.6, 5.85, -.8, .15)
    f.bloque(P_, 0, L, 5.85, 6.7, -.35, 0)
    f.bloque(P_, -.05, L + .05, 6.7, 6.85, -.42, .07)
    z = lambda t, q: f.P(t, 0, q)[:2]
    losa('Vereda', [z(-.2, 1), z(L + .2, 1), z(L + .2, -4), z(-.2, -4)], 0.02)
    losa('TechoGris', [z(0, -.3), z(L, -.3), z(L, -4), z(0, -4)], 5.75)
    quad('MuroCrema', *[f.P(t, 5.5, q) for t, q in ((0, -.3), (L, -.3), (L, -4), (0, -4))], (0, 0, -1))
    for k in range(5):
        f.bloque('PiedraIglesia', -.5 - k * .1, L + .5 + k * .1, -2, -.15 * k - .02, 1, 1.4 + k * .38)
    # Cuerpo de tres pisos, retranqueado
    a, b, c, d = z(0, -4), z(L, -4), z(L, -15), z(0, -15)
    cuerpo([a, b, c, d], 11.8, M)
    g = Cara(a, b)
    paso = L / 8
    for i in range(8):
        t = paso * (i + .5)
        g.vano('Puerta' if i % 2 else 'Vidrio', t, .1, 1.8, 3.1, 'rebajado', P_, .2, .12, alf=False)
        g.vano('Vidrio', t, 6.9, 1.9, 1.45, 'rebajado', 'Almagre', .2, .1)
        if i in (0, 7):
            for o in (-.45, .45):
                g.vano('Vidrio', t + o, 9.8, .65, 1.3, 'punto', M, .1, .1)
        else:
            g.vano('Vidrio', t, 9.8, 1.5, 1.4, None, M, .08, .06)
        if i:
            f.farol(paso * i, 4.4)
    tejado(a, b, c, d, 11.8, .3)
    e = Cara(b, c)
    e2 = Cara(d, a)
    for q in (e, e2):
        for t in (2.5, 5.5, 8.5):
            q.vano('Vidrio', t, 9.8, 1.2, 1.4, None, M, .08, .06)
    # Alas
    for A_, B_, ancho in (((191.6, 429.6), (179.5, 430.0), 38), ((143.4, 432.2), (123.0, 433.6), 34)):
        w = Cara(A_, B_)
        y = lambda t, q: w.P(t, 0, q)[:2]
        cuerpo([y(0, 0), y(w.L, 0), y(w.L, -9), y(0, -9)], 6.0, T, zoc=P_)
        w.bloque(P_, -.06, w.L + .06, 5.95, 6.15, -.1, .14)
        w.balaustres(T, .5, w.L - .5, 6.15, .85, -.1, .26)
        w.bloque(T, -.02, .5, 6.15, 7.1, -.3, .05)
        w.bloque(T, w.L - .5, w.L + .02, 6.15, 7.1, -.3, .05)
        n = max(2, int(w.L / 3.9))
        for i in range(n):
            t = w.L * (i + .5) / n
            w.vano('Vidrio', t, 1.9, 1.9, 2.4, 'rebajado', T, .16, .1, carp='Metal', hojas=3, cuadros=3, reja=False)
            w.vano('Hueco', t, -.2, 1.0, .5, None, P_, .08, .07)
        k = [y(0, -5), y(w.L, -5), y(w.L, -ancho), y(0, -ancho)]
        cuerpo(k, 8.8, M)
        v = Cara(k[0], k[1])
        for i in range(n + 1):
            v.vano('Vidrio', w.L * (i + .5) / (n + 1), 6.9, 1.5, 1.2, None, M, .08, .06)
        for q in (Cara(k[1], k[2]), Cara(k[3], k[0])):
            for i in range(int(q.L / 3.6)):
                for h in (1.6, 5.4):
                    q.vano('Vidrio', 2 + i * 3.6, h, 1.4, 1.6, None, M, .1, .06)
        tejado(*k, 8.8, .3)
    nivel(alt(161, 422) + .05)
    for t, m in ((3, 11), (L - 3, 11)):
        bandera(*f.P(t, 0, 8), m, f.g + 2.7, 3.0)
    nivel(ant)


def museo():
    """Casa González Videla (museo histórico): neoclásica blanca de dos pisos."""
    M = 'MarcoBlanco'
    p = [(287.2, 312.9), (287.6, 302.9), (283.2, 302.6), (283.6, 294.3), (284.4, 283.0), (249.2, 284.4), (246.9, 309.8)]
    ant = nivel(base_de([(249.2, 284.4), (246.9, 309.8)]))
    grupo('Centro_Museo')
    cuerpo(p, 9.4, M, 'Zinc', zoc=M)
    for a, b, n, pr in (((249.2, 284.4), (246.9, 309.8), 5, True), ((284.4, 283.0), (249.2, 284.4), 7, False)):
        f = Cara(a, b)
        L = f.L
        f.bloque(M, 0, L, 4.55, 4.75, 0, .14)
        f.cornisa(M, 0, L, 4.75, .4, .32)
        f.cornisa(M, 0, L, 8.9, .55, .5)
        f.bloque(M, 0, L, 9.4, 10.3, -.3, .05)
        f.bloque(M, -.05, L + .05, 10.3, 10.42, -.36, .12)
        paso = (L - 1) / n
        for i in range(n + 1):
            for z0, z1 in ((.4, 4.5), (5.2, 8.9)):
                f.pilastra(M, .5 + paso * i, z0, z1, .55, sal=.15)
        for i in range(n):
            t = .5 + paso * (i + .5)
            medio = i == n // 2
            for z in (.75, 5.45):
                h = 3.2 if z < 2 else 2.95
                if medio and z < 2:
                    f.vano('Puerta', t, .1, 1.9, 4.0, 'punto', M, .25, .2)
                    continue
                f.vano('Vidrio', t, z, 1.15, h, 'punto', M, .16, .14, alf=False, cuadros=3)
                if i % 2 == 0 and paso > 4:
                    for o in (-1.12, 1.12):
                        f.vano('Vidrio', t + o, z, .5, h * .84, 'punto', M, .12, .12, hojas=1, alf=False, cuadros=3)
                w = 1.4 if i % 2 == 0 else .8
                for k in range(int(w * 2 / .13) + 1):
                    x = t - w + k * .13
                    tubo('Metal', f.P(x, z, .3), f.P(x, z + .85, .3), .012, lados=4)
                for y in (z + .03, z + .85):
                    f.bloque('Metal', t - w, t + w, y, y + .04, .27, .33)
                f.bloque(M, t - w - .1, t + w + .1, z - .15, z, 0, .36)
        for t in ((.12 * L, .5 * L, .88 * L) if pr else (.5 * L,)):
            f.silueta(M, [(t - 1.5, 10.42), (t + 1.5, 10.42), (t + 1.2, 10.85)] + [(t + .75 * cos(i * pi / 10), 11.0 + .7 * sin(i * pi / 10)) for i in range(11)] + [(t - 1.2, 10.85)], -.3, .1)
        if pr:
            for t in (L * .5 - 1.4, L * .5 + 1.4):
                tubo('MarcoBlanco', f.P(t, 5.4, .3), f.P(t, 12.4, 1.2), .035, lados=6)
    nivel(ant)
    # Costado norte, hacia el monumento
    f = Cara((246.9, 309.8), (287.2, 312.9))
    ant = nivel(base_de([(249.2, 284.4), (246.9, 309.8)]))
    if f.n[1] < 0:
        f = Cara((287.2, 312.9), (246.9, 309.8))
    f.bloque(M, 0, f.L, 4.55, 4.75, 0, .14)
    f.cornisa(M, 0, f.L, 8.9, .55, .5)
    f.bloque(M, 0, f.L, 9.4, 10.3, -.3, .05)
    f.bloque(M, -.05, f.L + .05, 10.3, 10.42, -.36, .12)
    for i in range(9):
        t = f.L * (i + .5) / 9
        f.vano('MaderaBarniz' if i % 4 == 2 else 'Vidrio', t, .1 if i % 4 == 2 else .9, 1.2, 3.3 if i % 4 == 2 else 2.5, 'punto', M, .16, .12, cuadros=3)
        f.vano('Vidrio', t, 5.45, 1.15, 2.6, 'punto', M, .16, .12, cuadros=3)
    nivel(None)
    grupo('Centro_Videla')
    losa_fina('FaroPiso', [(243.4, 311.0), (286.8, 314.0), (285.2, 339.0), (260.0, 336.9), (258.8, 345.2), (249.4, 344.3), (241.6, 335.0)], .155, 8)
    nivel(ant)
    # Muro blanco con arcos al fondo de la plazoleta, detrás del monumento
    ant = nivel(base_de([(288.0, 313.4), (286.0, 339.4)]))
    w = Cara((288.0, 313.4), (286.0, 339.4))
    w.arqueria('MuroBlanco', 0, w.L, 0, 3.7, 6, 2.7, 3.0, -.45, 0)
    w.bloque('Teja', -.1, w.L + .1, 3.7, 3.85, -.65, .2)
    for i in range(7):
        w.bloque('PiedraIglesia', max(0, i * w.L / 6 - .5), min(w.L, i * w.L / 6 + .5), 0, 1.0, 0, .05)
        w.farol(max(.6, min(w.L - .6, i * w.L / 6)), 2.2)
    nivel(ant)


def teatro():
    M, B = 'MuroTeja', 'MarcoBlanco'
    p = [(127.2, 279.3), (126.8, 271.7), (128.9, 253.3), (144.6, 253.1), (143.4, 269.5), (147.9, 269.2), (147.7, 278.4)]
    ant = nivel(base_de([(127.2, 279.3), (147.7, 278.4)]))
    grupo('Centro_Teatro')
    cuerpo(p, 8.8, M, 'Zinc')
    f = Cara((127.2, 279.3), (147.7, 278.4))
    m = 6.6
    # Frontón mixtilíneo
    borde = [(m - 6.0, 9.6), (m - 5.2, 9.65), (m - 4.6, 10.0), (m - 3.9, 10.1)] + [(m - 2.9 * cos(i * pi / 12), 10.3 + 1.2 * sin(i * pi / 12)) for i in range(13)] + [(m + 3.9, 10.1), (m + 4.6, 10.0), (m + 5.2, 9.65), (m + 6.0, 9.6)]
    f.silueta(M, [(m - 6.0, 8.7), (m + 6.0, 8.7)] + borde[::-1], -.3, .02)
    for a, b in zip(borde, borde[1:]):
        tubo(B, f.P(*a, 0), f.P(*b, 0), .13, lados=6)
    b2 = [(m - 3.4, 7.0), (m - 3.0, 7.5), (m - 2.3, 7.6), (m - 1.8, 8.3)] + [(m - 1.2 * cos(i * pi / 8), 8.6 + .7 * sin(i * pi / 8)) for i in range(9)] + [(m + 1.8, 8.3), (m + 2.3, 7.6), (m + 3.0, 7.5), (m + 3.4, 7.0)]
    for a, b in zip(b2, b2[1:]):
        tubo(B, f.P(*a, .03), f.P(*b, .03), .08, lados=6)
    for t in (m - 5.9, m + 5.9):
        f.pinaculo(B, t, 9.6, 1.7, -.15)
    elipsoide('Bronce', f.P(m, 8.1, .1), .45, .16, .6, f.g, 10)
    for i in range(6):
        f.vano('Hueco', m - 3.0 + i * 1.2, 5.3, .85, 1.25, 'punto', B, .13, .1)
    f.bloque(B, m - 3.8, m + 3.8, 5.12, 5.25, 0, .16)
    # Marquesina
    f.bloque('MaderaBarniz', m - 5.4, m + 5.0, 3.75, 4.35, 0, 2.0)
    for i in range(7):
        f.bloque('Metal', m - 5.2 + i * 1.44, m - 4.0 + i * 1.44, 3.85, 4.25, 2.0, 2.05)
    for t in (m - 5, m + 4.6):
        tubo('Metal', f.P(t, 4.35, 1.9), f.P(t, 6.0, 0), .02, lados=5)
    for t, w, h in ((m - 3.2, 3.0, 3.0), (m + 1.9, 3.0, 3.0), (17.2, 1.9, 3.0)):
        f.vano('Puerta', t, .1, w, h, 'rebajado', M, .15, .1, hojas=2)
    f.bloque(B, 13.4, 13.52, 3.9, 7.3, 0, .05)
    f.bloque(B, 16.3, 16.42, 3.9, 7.3, 0, .05)
    for t in (17.6, 19.4):
        f.vano('Vidrio', t, 5.2, 1.5, 1.5, None, M, .06, .05, carp='Metal')
    for i in range(3):
        f.vano('Vidrio', 13.6 + i * .8, 2.0, .55, 1.1, 'punto', 'Metal', .05, .05, carp='Metal')
    f.farol(m - .6, 2.3)
    nivel(ant)


def banco():
    """Costado sur de la plaza: edificio ocre de tres pisos con portada almohadillada."""
    M, K = 'MuroCrema', 'MuroIntendencia'
    p = [(173.7, 277.7), (150.5, 278.2), (150.0, 261.1), (173.4, 260.4)]
    ant = nivel(base_de(p[:2]))
    grupo('Centro_Banco')
    cuerpo(p, 11.4, M, zoc='PiedraIglesia')
    f = Cara((150.5, 278.2), (173.7, 277.7))
    L, m = f.L, f.L / 2
    f.bloque(K, m - 5.5, m + 5.5, 0, 8.0, 0, .35)
    for z in range(9):
        f.bloque(K, m - 5.6, m + 5.6, .3 + z * .85, .9 + z * .85, .35, .42)
    f.cornisa(K, m - 5.6, m + 5.6, 8.0, .5, .5, .3)
    f.cornisa(M, 0, L, 11.2, .6, .6)
    for i in range(7):
        t = m + (i - 3) * 3.15
        q = .42 if abs(i - 3) < 2 else 0
        f.vano('Vidrio', t, 9.0, 1.4, 1.6, None, 'MarcoBlanco', .15, .1)
        f.vano('Vidrio', t, 5.2, 1.4, 2.2, 'punto', 'MarcoBlanco', .15, .1, q=q)
        f.vano('Puerta' if i == 3 else 'Vidrio', t, .2, 1.9, 3.7, 'punto', 'PiedraIglesia', .25, .14, q=q, alf=False)
        f.pinaculo('PiedraIglesia', t, 11.8, 1.1, .1)
    nivel(ant)


def santo_domingo():
    """Piedra gris; torre lateral ochavada con dos cuerpos de columnas y cúpula."""
    M = 'PiedraIglesia'
    a, b = (321.8, 255.0), (321.8, 271.6)
    ant = nivel(base_de([a, b]))
    grupo('Centro_SantoDomingo')
    f = Cara(a, b)
    L, D = f.L, 48.0
    w = 11.6                                            # nave a la izquierda, torre a la derecha
    z = lambda t, q: f.P(t, 0, q)[:2]
    H, C = 6.6, 9.6
    f.silueta(M, [(0, -2), (w, -2), (w, H + .2), (w / 2, C), (0, H + .2)], -.8, 0)
    for t0, t1, h in ((0, w, H),):
        for c in (Cara(z(0, -D), z(0, 0)), Cara(z(w, 0), z(w, -D))):
            c.muro(M, 0, c.L, -2, h)
            c.cornisa(M, 0, c.L, h - .2, .35, .3)
            for i in range(6):
                c.vano('Vidrio', 6 + i * 7.6, 3.6, 1.1, 1.9, 'punto', M, .2, .1, carp='Metal')
    faldon('ZincOxido', f.P(-.3, H, -.6), f.P(-.3, H, -D), f.P(w / 2, C - .1, -D), f.P(w / 2, C - .1, -.6))
    faldon('ZincOxido', f.P(w + .3, H, -D), f.P(w + .3, H, -.6), f.P(w / 2, C - .1, -.6), f.P(w / 2, C - .1, -D))
    f.silueta(M, [(0, -2), (w, -2), (w, H), (w / 2, C), (0, H)], -D - .1, -D)
    f.vano('Puerta', w / 2, .1, 2.6, 3.9, 'punto', M, .35, .25)
    for lado in (-1, 1):
        f.pilastra(M, w / 2 + lado * 2.1, .1, 4.9, .5, sal=.25)
        k = f.P(w / 2 + lado * .0, 0, 0)
        f.silueta(M, [(w / 2 + lado * .2, H + .02), (w / 2 + lado * 2.6, 5.4), (w / 2 + lado * 2.6, 5.7), (w / 2 + lado * .2, H + .35)][::-lado], 0, .4)
        q0, q1 = f.P(w / 2 + lado * w / 2, H + .2, .12), f.P(w / 2, C + .08, .12)
        tubo(M, q0, q1, .16, lados=6)
    f.bloque(M, w / 2 - 2.7, w / 2 + 2.7, 5.0, 5.4, 0, .4)
    f.vano('Hueco', w / 2, 6.2, .8, 1.5, 'punto', M, .18, .2)
    elipsoide('Marmol', f.P(w / 2, 6.95, .12), .18, .15, .6, 0, 9)
    f.bloque('Marmol', w / 2 - .22, w / 2 + .22, 6.2, 6.4, 0, .3)
    # Torre
    s = L - w
    x, y = z(w + s / 2, -s / 2 - .1)
    torre_cuadrada(M, x, y, f.g, s + .3, -2, 6.8, cor=.5)
    zt = 7.3
    R = 2.15
    for piso, (h, r) in enumerate(((3.3, R), (2.9, R * .97))):
        for i in range(8):
            g = f.g + pi / 8 + i * pi / 4
            px, py = x + r * cos(g), y + r * sin(g)
            torno('MarcoPiedra', (px, py, zt), (0, 0, 1), [(.24, 0), (.2, .2), (.17, h - .5), (.25, h - .3)], 10)
            g2 = g + pi / 4
            c = Cara((x + r * cos(g2), y + r * sin(g2)), (px, py))
            c.arqueria('MarcoPiedra', .1, c.L - .1, zt, zt + h, 1, c.L * .56, h - .55, -.16, .1)
            c.bloque('MarcoPiedra', 0, c.L, zt + h - .3, zt + h, -.25, .28)
            c.balaustres('MarcoPiedra', .25, c.L - .25, zt, .7, 0, .2, .1)
        losa('MarcoPiedra', [(x + r * cos(i * pi / 4), y + r * sin(i * pi / 4)) for i in range(8)], zt + .02)
        zt += h
    for i in range(3):
        elipsoide('Bronce', (x + .5 * cos(i * 2.1), y + .5 * sin(i * 2.1), 9.2), .3, .3, .36, 0, 10)
    anillo('MarcoPiedra', x, y, [(R + .1, zt), (R + .35, zt + .15), (R + .35, zt + .35), (R, zt + .45)], 24, tapa=False)
    anillo('Zinc', x, y, [(R, zt + .4), (R * .97, zt + 1.0), (R * .82, zt + 1.7), (R * .52, zt + 2.25), (.25, zt + 2.55), (.12, zt + 3.0), (.05, zt + 3.4)], 28, tapa=False)
    cruz('Metal', x, y, zt + 3.3, 1.5, f.g)
    nivel(ant)


def san_francisco():
    """Dos naves de piedra y torre de dos cuerpos en la esquina."""
    M = 'PiedraIglesia'
    a, b = (-20.2, 154.9), (-19.9, 130.4)
    ant = nivel(base_de([a, b]))
    grupo('Centro_SanFrancisco')
    f = Cara(a, b)
    z = lambda t, q: f.P(t, 0, q)[:2]
    D = 50.0
    H = 7.0
    for t0, t1, C in ((7.4, 16.6, 10.3), (16.6, f.L, 10.0)):
        m = (t0 + t1) / 2
        f.silueta(M, [(t0, -2), (t1, -2), (t1, H + .2), (m, C), (t0, H + .2)], -.8, 0)
        faldon('ZincOxido', f.P(t0, H, -.6), f.P(t0, H, -D), f.P(m, C - .15, -D), f.P(m, C - .15, -.6))
        faldon('ZincOxido', f.P(t1, H, -D), f.P(t1, H, -.6), f.P(m, C - .15, -.6), f.P(m, C - .15, -D))
        f.silueta(M, [(t0, -2), (t1, -2), (t1, H), (m, C), (t0, H)], -D - .1, -D)
        for lado, t in ((-1, t0), (1, t1)):
            tubo(M, f.P(t, H + .25, .1), f.P(m, C + .08, .1), .17, lados=6)
    for c in (Cara(z(0, -D), z(0, 0)), Cara(z(f.L, 0), z(f.L, -D))):
        c.muro(M, 0, c.L, -2, H)
        for i in range(6):
            c.vano('Vidrio', 5 + i * 7, 3.8, 1.1, 1.9, 'punto', M, .2, .1, carp='Metal')
    losa('ZincOxido', [z(0, -7), z(7.4, -7), z(7.4, -D), z(0, -D)], H)
    m = 12.0
    f.vano('Puerta', m, .1, 2.5, 4.3, 'punto', M, .4, .22)
    for lado in (-1, 1):                                # relieves labrados junto a la puerta
        for i in range(5):
            f.bloque(M, m + lado * 2.55 - .42, m + lado * 2.55 + .42, .5 + i * 1.05, 1.35 + i * 1.05, 0, .16)
            f.bloque(M, m + lado * 2.55 - .2, m + lado * 2.55 + .2, .72 + i * 1.05, 1.13 + i * 1.05, .16, .24)
            f.bloque(M, m + lado * 3.6 - .3, m + lado * 3.6 + .3, .5 + i * 1.05, 1.35 + i * 1.05, 0, .12)
    f.bloque(M, m - 4.2, m + 4.2, 5.8, 6.1, 0, .28)
    f.vano('Puerta', m, 7.1, 1.1, 1.7, None, M, .3, .16)
    f.vano('Puerta', 20.4, .1, 2.0, 3.5, 'punto', M, .3, .16)
    # Torre
    x, y = z(3.7, -3.6)
    torre_cuadrada(M, x, y, f.g, 7.2, -2, 8.4, cor=.5)
    torre_cuadrada(M, x, y, f.g, 6.7, 8.9, 13.4, [(1.9, 3.0, 9.6, 'Hueco')], cor=.6)
    for i in range(4):
        g = f.g + pi / 4 + i * pi / 2
        anillo(M, x + 4.3 * cos(g), y + 4.3 * sin(g), [(.3, 14.0), (.22, 14.4), (.32, 14.7), (.1, 15.0), (.001, 15.2)], 10)
        elipsoide('Bronce', (x + 2.9 * cos(f.g + i * pi / 2), y + 2.9 * sin(f.g + i * pi / 2), 11.0), .42, .42, .5, 0, 10)
    torre_cuadrada(M, x, y, f.g, 4.8, 14.0, 17.8, [(1.2, 2.3, 14.7, 'Hueco')], cor=.5)
    anillo('Zinc', x, y, [(2.0, 18.3), (1.95, 18.8), (1.6, 19.4), (.9, 19.85), (.1, 20.0)], 26, tapa=False)
    cruz('Metal', x, y, 19.9, 1.9, f.g)
    nivel(ant)


def merced():
    M, K, R = 'PiedraCatedral', 'MuroIntendencia', 'Almagre'
    a, b = (-55.8, 454.3), (-54.5, 438.9)
    ant = nivel(base_de([a, b]))
    grupo('Centro_Merced')
    f = Cara(a, b)
    L, D, H, C = f.L, 44.0, 6.4, 9.2
    m = L / 2
    z = lambda t, q: f.P(t, 0, q)[:2]
    f.silueta(M, [(0, -2), (L, -2), (L, H), (m, C), (0, H)], -.8, 0)
    f.silueta(M, [(0, -2), (L, -2), (L, H), (m, C), (0, H)], -D - .1, -D)
    for c in (Cara(z(0, -D), z(0, 0)), Cara(z(L, 0), z(L, -D))):
        c.muro('MuroBlanco', 0, c.L, -2, H)
        for i in range(6):
            c.vano('Vidrio', 5 + i * 6.4, 2.4, 1.1, 2.6, 'punto', 'PiedraCatedral', .16, .1, carp='Metal')
    faldon('Zinc', f.P(-.3, H - .1, .1), f.P(-.3, H - .1, -D), f.P(m, C, -D), f.P(m, C, .1))
    faldon('Zinc', f.P(L + .3, H - .1, -D), f.P(L + .3, H - .1, .1), f.P(m, C, .1), f.P(m, C, -D))
    for t in (.4, 4.2, L - 4.2, L - .4):
        f.bloque(M, t - .4, t + .4, 0, H, 0, .35)
    f.vano('Puerta', m, .1, 2.6, 5.4, 'punto', M, .4, .3)
    for t in (2.3, L - 2.3):
        f.vano('Vidrio', t, 1.6, .9, 2.2, 'punto', M, .16, .1, carp='Metal')
    x, y = z(m, -2.2)
    torre_cuadrada(K, x, y, f.g, 4.2, C - 1.5, C + 3.6, [(1.0, 2.2, C + .7, 'Vidrio')], R, .5)
    torre_cuadrada(K, x, y, f.g, 3.5, C + 4.1, C + 7.6, [(.9, 2.0, C + 4.8, 'Vidrio')], R, .5)
    for zz, r in ((C + 4.1, 2.0), (C + 8.1, 1.7)):
        for i in range(4):
            g = f.g + pi / 4 + i * pi / 2
            anillo(R, x + r * 1.3 * cos(g), y + r * 1.3 * sin(g), [(.16, zz), (.13, zz + .8), (.2, zz + .85), (.001, zz + 1.5)], 6)
    q = [(x + 1.75 * 1.41 * cos(f.g + pi / 4 + i * pi / 2), y + 1.75 * 1.41 * sin(f.g + pi / 4 + i * pi / 2), C + 8.1) for i in range(4)]
    for i in range(4):
        faldon('Zinc', q[i], q[(i + 1) % 4], (x, y, C + 14.6), (x, y, C + 14.6), hacia=(q[i][0] + q[(i + 1) % 4][0] - 2 * x, q[i][1] + q[(i + 1) % 4][1] - 2 * y, .5))
    cruz('Metal', x, y, C + 14.4, 1.5, f.g)
    nivel(ant)


# ================================================================ plaza
def en_plaza(x, y):
    return dentro((x, y), PLAZA)


PLAZA = [(238.6, 289.0), (119.6, 291.0), (106.2, 407.6), (109.0, 411.4), (223.6, 407.3), (227.4, 402.0), (232.0, 361.5)][::-1]
SENDAS = [math.radians(g) for g in (-89.0, -43.8, .9, 42.4, 92.6, 136.6, 182.6, 225.0)]


def plaza():
    """Pavimento, prados entre senderos, pileta de las Cuatro Estaciones y odeón."""
    ant = nivel(None)
    grupo('Centro_Plaza')
    losa_fina('BaldosaRoja', PLAZA, .17, 9)
    p = limpiar(PLAZA)
    for a, b in zip(p, p[1:] + p[:1]):
        n = max(1, int(math.dist(a, b) / 8))
        cinta('Solera', [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)], .3, .185, 'Solera')
    borde = Cara

    def alcance(g, r0):
        """Distancia desde el centro hasta 5,5 m antes del borde de la plaza."""
        r = r0
        while r < 100 and all(dentro((C0[0] + (r + 5.5) * cos(g + e), C0[1] + (r + 5.5) * sin(g + e)), PLAZA) for e in (-.03, 0, .03)):
            r += .5
        return r

    def prado(pts):
        losa_fina('Pasto', pts, .29, 7)
        q = limpiar(pts, .02)
        for a, b in zip(q, q[1:] + q[:1]):
            cinta('Solera', [a, b], .16, .31, 'Solera')
    prados = []
    P = lambda r, g: (C0[0] + r * cos(g), C0[1] + r * sin(g))
    anl = [P(15.2, 2 * pi * i / 48) for i in range(48)]
    for i in range(48):
        g0, g1 = 2 * pi * i / 48, 2 * pi * (i + 1) / 48
        quad('Pasto', (*P(7.6, g0), .29), (*P(15.2, g0), .29), (*P(15.2, g1), .29), (*P(7.6, g1), .29), (0, 0, 1))
    cinta('Solera', anl + anl[:1], .16, .31, 'Solera')
    for i, g0 in enumerate(SENDAS):
        g1 = SENDAS[(i + 1) % 8] + (2 * pi if i == 7 else 0)
        for r0, r1, m in ((19.6, 32.0, 1.8), (36.0, None, 2.0)):
            n = 14
            G = lambda r, k: g0 + math.asin(m / r) + (g1 - g0 - 2 * math.asin(m / r)) * k / n
            fin = [r1 or alcance(g0 + (g1 - g0) * k / n, 36.0) for k in range(n + 1)]
            pts = [P(r0, G(r0, k)) for k in range(n + 1)] + [P(fin[k], G(max(fin[k], 1), k)) for k in range(n, -1, -1)]
            if r1 is None and min(fin) < r0 + 1.5:
                pts = [P(r0, G(r0, k)) for k in range(n + 1) if fin[k] > r0 + 1.5] + [P(fin[k], G(fin[k], k)) for k in range(n, -1, -1) if fin[k] > r0 + 1.5]
            if len(pts) > 5:
                prado(pts)
                prados.append(pts)
    nivel(ant)
    pileta()
    odeon()
    return prados


def pileta():
    """Pileta de la plaza: monolito facetado de hormigón, plato ancho y cuatro figuras de cola enroscada."""
    x, y = C0
    ant = nivel(alt(x, y) + .28)
    grupo('Centro_Pileta')
    S = 'HormigonPileta'
    for i in range(40):                                 # brocal de bloques con juntas
        a, b = 2 * pi * (i + .02) / 40, 2 * pi * (i + .98) / 40
        q = [(x + r * cos(g), y + r * sin(g)) for r, g in ((7.75, a), (7.75, b), (7.0, b), (7.0, a))]
        losa(S, q, .5, S, -.6)
    anillo('Hormigon', x, y, [(7.72, -.6), (7.72, .47), (7.03, .47), (7.03, .1)], 56, tapa=False)
    anillo('Celeste', x, y, [(7.0, .45), (6.85, .02), (.01, 0)], 56, tapa=False)
    losa('AguaQuieta', [(x + 6.95 * cos(i * pi / 24), y + 6.95 * sin(i * pi / 24)) for i in range(48)], .24)
    for k in range(4):                                  # pie en cruz
        g = k * pi / 2 + pi / 4
        caja(S, x + .75 * cos(g), y + .75 * sin(g), 0, 1.5, .62, 1.05, g)
    anillo(S, x, y, [(1.3, .95), (3.3, 1.42), (3.42, 1.5), (3.42, 1.62), (3.3, 1.68), (.01, 1.68)], 48, tapa=False)
    # Monolito: ocho caras alternadas, anchas y angostas, que se afinan hacia arriba
    G = [g + s * d for g in (0, pi / 2, pi, 3 * pi / 2) for s, d in ((-1, .52), (1, .52))]
    h0, h1, r0, r1 = 1.68, 5.25, 1.62, 1.12
    P = lambda g, h: (x + (r0 + (r1 - r0) * (h - h0) / (h1 - h0)) * cos(g), y + (r0 + (r1 - r0) * (h - h0) / (h1 - h0)) * sin(g), h)
    for k, (a, b) in enumerate(zip(G, G[1:] + [G[0] + 2 * pi])):
        m = (a + b) / 2
        n = 6
        for f in range(n):                              # hiladas con junta rehundida
            u, v = h0 + (h1 - h0) * f / n, h0 + (h1 - h0) * (f + 1) / n
            quad(S, P(a, u), P(b, u), P(b, v), P(a, v), (cos(m), sin(m), .14))
            if f:
                p, q = P(a, u), P(b, u)
                tubo('Hormigon', p, q, .012, lados=4)
        alto = h1 + (.16 if k % 2 else 0)
        tri(S, (x, y, h1 + .05), P(a, h1), P(b, h1), (0, 0, 1))
    for i in range(4):
        g = i * pi / 2 + pi / 4
        o = lambda f, l, z: (x + f * cos(g) - l * sin(g), y + f * sin(g) + l * cos(g), z)
        s = (-1) ** i
        for t in range(26):                             # cola que da la vuelta sobre el plato
            w = t / 25
            c = o(2.42 + .42 * cos(2.2 * pi * w + .4), s * .5 * sin(2.2 * pi * w + .4), 1.98 + .1 * w)
            e = .3 - .2 * w
            elipsoide(S, c, e, e, e * .95, g, 10)
        cu = [(2.35, 0, 2.1, .33), (2.33, .03, 2.35, .27), (2.3, .05, 2.58, .2), (2.28, .03, 2.78, .2), (2.28, 0, 2.98, .25), (2.28, -.02, 3.14, .24), (2.28, 0, 3.28, .13), (2.28, .02, 3.4, .1)]
        for a, b in zip(cu, cu[1:]):
            tubo(S, o(a[0], s * a[1], a[2]), o(b[0], s * b[1], b[2]), a[3], b[3], 14)
        for l in (-.11, .11):
            elipsoide(S, o(2.46, l, 3.03), .11, .11, .11, g, 10)
        elipsoide(S, o(2.3, 0, 3.58), .14, .13, .19, g, 12)
        elipsoide(S, o(2.28, 0, 3.75), .2, .2, .07, g, 12)
        br = ([(.24, 3.12), (.52, 3.3), (.4, 3.66), (.12, 3.74)], [(-.24, 3.12), (-.5, 2.86), (-.3, 2.62), (0, 2.6)]) if i % 2 else \
            ([(.24, 3.12), (.5, 2.9), (.3, 2.66), (0, 2.68)], [(-.24, 3.12), (-.5, 2.88), (-.34, 2.62), (-.05, 2.6)])
        for q in br:
            for (a, b), (c, d) in zip(q, q[1:]):
                f0, f1 = (2.28 if abs(a) > .2 else 2.5), (2.28 if abs(c) > .2 else 2.5)
                tubo(S, o(f0, s * a, b), o(f1, s * c, d), .078, .07, 10)
                elipsoide(S, o(f1, s * c, d), .072, .072, .072, g, 8)
    nivel(ant)


def videla():
    """Monumento a Gabriel González Videla: pedestal de granito con placas, dos astas, explanada de piedra y reja verde a la calle."""
    x, y = 267.4, 325.0
    ant = nivel(alt(x, y) + .16)
    grupo('Centro_Videla')
    c = lambda t, m, z0, z1, a: caja(m, x, y, z0, a, a, z1 - z0, 0)
    c(0, 'FaroPiedra', -.4, .28, 5.4)
    for m, z0, z1, a in (('PiedraGranito', .28, 1.75, 2.3), ('PiedraGranito', 1.75, 4.35, 1.95), ('PiedraGranito', 4.35, 4.62, 1.75), ('PiedraGranito', 4.62, 4.8, 1.35)):
        c(0, m, z0, z1, a)
    f = Cara((x - .975, y + .975), (x - .975, y - .975))
    if f.n[0] > 0:
        f = Cara((x - .975, y - .975), (x - .975, y + .975))
    f.bloque('Bronce', .22, 1.73, 2.45, 4.05, 0, .05)
    for i in range(9):                                  # relieve de figuras en la placa
        elipsoide('Bronce', f.P(.4 + i * .145, 2.95 + .28 * sin(i * 1.7), .06), .07, .09, .3 + .08 * cos(i), f.g, 8)
    f.bloque('Bronce', .25, 1.7, 1.95, 2.25, 0, .04)
    f.bloque('Bronce', .2, 1.75, .65, 1.25, .175, .21)
    for s in (-1, 1):
        tubo('MarcoBlanco', (x - .6, y + s * 3.9, -.3), (x - .6, y + s * 3.9, 8.6), .06, .035, 10)
        elipsoide('Bronce', (x - .6, y + s * 3.9, 8.66), .08, .08, .08, n=8)
    nivel(ant)
    # Reja verde de fierro con módulos en rombo, entre pilares de piedra con copas
    a, b = (243.2, 311.8), (241.4, 334.4)
    ant = nivel(base_de([a, b], .16))
    r = Cara(a, b)
    if r.n[0] > 0:
        r = Cara(b, a)
    paso_libre = (r.L * .42, r.L * .58)
    for t in (0, paso_libre[0], paso_libre[1], r.L):
        r.bloque('PiedraIglesia', t - .35, t + .35, -.4, 1.25, -.35, .35)
        r.bloque('PiedraIglesia', t - .43, t + .43, 1.25, 1.38, -.43, .43)
        torno('PiedraIglesia', r.P(t, 1.38, 0), (0, 0, 1), [(.2, 0), (.08, .12), (.1, .2), (.3, .38), (.36, .62), (.42, .68), (.3, .7), (.001, .66)], 16)
    for t0, t1 in ((.35, paso_libre[0] - .35), (paso_libre[1] + .35, r.L - .35)):
        n = max(1, round((t1 - t0) / 1.05))
        w = (t1 - t0) / n
        for z in (.12, 1.0):
            r.bloque('Verde', t0, t1, z, z + .04, -.02, .02)
        for i in range(n + 1):
            r.bloque('Verde', t0 + w * i - .035, t0 + w * i + .035, -.2, 1.16, -.035, .035)
        for i in range(n):
            m = t0 + w * (i + .5)
            q = [(m, .16), (m + w * .4, .57), (m, .98), (m - w * .4, .57)]
            for u, v in zip(q, q[1:] + q[:1]):
                tubo('Verde', r.P(*u), r.P(*v), .012, lados=4)
            for k in range(12):
                g = k * pi / 6
                tubo('Verde', r.P(m + .15 * cos(g), .57 + .15 * sin(g)), r.P(m + .15 * cos(g + pi / 6), .57 + .15 * sin(g + pi / 6)), .01, lados=4)
    nivel(ant)


def odeon():
    """Quiosco de la música donado por la comunidad sirio-libanesa."""
    x, y = 214.7, 325.3
    ant = nivel(alt(x, y) + .2)
    grupo('Centro_Odeon')
    A, B = 'AmarilloOdeon', 'MarcoBlanco'
    anillo(A, x, y, [(4.62, -.5), (4.62, .25), (4.5, .3), (4.5, 1.45), (4.72, 1.5), (4.72, 1.66)], 48, tapa=False)
    losa('Baldosa', [(x + 4.7 * cos(i * pi / 24), y + 4.7 * sin(i * pi / 24)) for i in range(48)], 1.66)
    for i in range(8):
        g = i * pi / 4 + pi / 8
        c = (x + 4.3 * cos(g), y + 4.3 * sin(g), 1.66)
        caja(B, c[0], c[1], 1.66, .48, .48, 1.0, g)
        torno(B, (c[0], c[1], 2.66), (0, 0, 1), [(.24, 0), (.19, .15), (.16, 2.1), (.25, 2.35)], 16)
        a, b = (x + 4.3 * cos(g + pi / 4), y + 4.3 * sin(g + pi / 4)), c[:2]
        if i == 5:
            continue
        for k in range(12):
            w = g + pi / 4 * (k + .7) / 12.4
            torno(A, (x + 4.3 * cos(w), y + 4.3 * sin(w), 1.78), (0, 0, 1), [(.05, 0), (.1, .22), (.045, .5), (.07, .72)], 8)
        for k in range(6):
            w0, w1 = g + pi / 4 * k / 6, g + pi / 4 * (k + 1) / 6
            for r, z0, z1 in ((4.42, 1.66, 1.78), (4.45, 2.5, 2.66)):
                p = [(x + q * cos(w), y + q * sin(w)) for q, w in ((r, w0), (r, w1), (r - .3, w1), (r - .3, w0))]
                losa(B, p, z1, B, z0)
        w = g + pi / 8
        c2 = Cara((x + 4.52 * cos(w + .2), y + 4.52 * sin(w + .2)), (x + 4.52 * cos(w - .2), y + 4.52 * sin(w - .2)))
        c2.vano('Hueco', c2.L / 2, .55, 1.4, .5, None, A, .06, .1)
    anillo(B, x, y, [(4.0, 4.95), (4.75, 5.0), (4.75, 5.3), (4.95, 5.36), (4.95, 5.5), (4.6, 5.6), (.01, 6.15)], 48, tapa=False)
    anillo(B, x, y, [(4.75, 5.0), (.01, 4.95)], 48, tapa=False)
    for k in range(4):                                  # escalones de acceso
        g = 5 * pi / 4 + pi / 4
        r = 4.9 + k * .32
        caja('Hormigon', x + r * cos(g), y + r * sin(g), -.4, .36, 2.0, 1.75 - k * .37, g)
    nivel(ant)


def plaza_san_francisco():
    """Plazoleta frente a la iglesia: fuente oscura y galería blanca de arcos con parrón."""
    ant = nivel(None)
    grupo('Centro_PlazaSF')
    p = [(31.8, 151.1), (31.4, 152.4), (6.0, 154.0), (-.6, 149.3), (.7, 123.3), (31.1, 128.3)]
    losa_fina('Vereda', p, .17, 8)
    nivel(alt(12, 140) + .17)
    x, y = 13.0, 133.5
    anillo('Marmol', x, y, [(3.1, -.4), (3.1, .45), (2.7, .5), (2.55, .4), (2.5, .1)], 36, tapa=False)
    losa('AguaQuieta', [(x + 2.55 * cos(i * pi / 16), y + 2.55 * sin(i * pi / 16)) for i in range(32)], .3)
    anillo('CobreOscuro', x, y, [(1.1, 0), (.9, .5), (1.6, .95), (1.75, 1.1), (1.6, 1.25), (1.1, 1.2), (.5, 1.3), (.5, 1.5), (.01, 1.5)], 30, tapa=False)
    for c, a, b, h in (((0, 0, 1.75), .35, .3, .25), ((0, 0, 2.1), .22, .24, .35), ((.05, 0, 2.55), .13, .13, .17)):
        elipsoide('CobreOscuro', (x + c[0], y + c[1], c[2]), a, b, h)
    f = Cara((29.0, 151.0), (4.0, 152.4))
    for q in (0, 5.2):                                  # galería doble de arcos blancos sobre pedestales de piedra
        f.arqueria('MuroBlanco', 0, f.L, 1.75, 4.5, 6, 2.9, 2.2, q - .4, q)
        f.bloque('Teja', -.1, f.L + .1, 4.5, 4.64, q - .55, q + .15)
        for i in range(7):
            t = max(.62, min(f.L - .62, i * f.L / 6))
            f.bloque('PiedraIglesia', t - .62, t + .62, -.4, .55, q - .82, q + .42)
            f.bloque('PiedraIglesia', t - .55, t + .55, .55, 1.55, q - .75, q + .35)
            f.bloque('PiedraIglesia', t - .62, t + .62, 1.55, 1.78, q - .82, q + .42)
            for k in (-1, 1):
                azulejos(f, t - .4, t + .4, .62, 1.48, q + (.35 if k > 0 else -.75), k)
            if i % 2:
                f.farol(t, 2.7, q)
    for i in range(7):
        t = max(.3, min(f.L - .3, i * f.L / 6))
        tubo('MaderaBarniz', f.P(t, 4.55, -.4), f.P(t, 4.55, 5.6), .07, lados=4)
    for q in (1.2, 2.6, 4.0):
        tubo('MaderaBarniz', f.P(0, 4.66, q), f.P(f.L, 4.66, q), .05, lados=4)
    import fachadas
    for t0, t1, q in ((1, 8, 4.9), (9.5, 16, 5.0), (17.5, 24, 4.9), (4, 12, 1.0), (14, 21, 1.0)):
        fachadas.enredadera(f, t0, t1, 3.5, 5.5, q, 900)
    nivel(ant)


def azulejos(c, t0, t1, z0, z1, q, lado=1):
    """Paño de azulejos de cuatro colores: estrella azul y amarilla sobre blanco."""
    n = 4
    w, h = (t1 - t0) / n, (z1 - z0) / n
    k = lambda s: q + lado * s
    N = c.N if lado > 0 else tuple(-v for v in c.N)
    P = lambda t, z, s: c.P(t, z, k(s))
    quad('MarcoBlanco', P(t0, z0, .01), P(t1, z0, .01), P(t1, z1, .01), P(t0, z1, .01), N)
    for i in range(n):
        for j in range(n):
            a, b = t0 + w * (i + .5), z0 + h * (j + .5)
            for r, m, s in ((.48, 'Azul', .014), (.33, 'FlorAmarilla', .017), (.17, 'Azul', .02)):
                giro = pi / 4 if m != 'FlorAmarilla' else 0
                p = [P(a + w * r * cos(giro + e * pi / 2 + pi / 4) * 1.35, b + h * r * sin(giro + e * pi / 2 + pi / 4) * 1.35, s) for e in range(4)]
                quad(m, *p, N)


PLAZOLETAS = (565137572, 565184210, 565137567, 85504870, 602191257)
ALTAS = {(149, 300): ('Obj_PalmaAlta', 1), (194, 303): ('Obj_PalmaAlta', .9), (190, 396): ('Obj_PalmaAlta', 1.05), (216, 360): ('Obj_PalmaAlta', .95),
         (126, 357): ('Obj_Araucaria', 1), (201, 383): ('Obj_Araucaria', .8)}


def especie(x, y):
    """Los árboles están donde OSM los registra; la especie se reparte según las fotos (pimientos, araucaria y palmeras)."""
    for (a, b), v in ALTAS.items():
        if math.dist((a, b), (x, y)) < 1.6:
            return v
    k = int(x * 7 + y * 13) % 10
    return ('Obj_ArbolG', .95) if k < 6 else ('Obj_ArbolA', 1.25) if k < 9 else ('Obj_PalmaB', 1.1)


def plazoletas():
    """Pavimento y verdes de las plazas vecinas y de la explanada de la Intendencia."""
    ant = nivel(None)
    grupo('Centro_Plazoletas')
    for p in ([(218, 473), (219.9, 469.9), (221.8, 449.6), (224.2, 419.2), (193.6, 420.1), (194.2, 450), (194.6, 474)],
              [(193.6, 420), (193.4, 429.6), (123, 433.4), (122.6, 418.8)],
              [(127.1, 455), (123.5, 452.6), (122.6, 418.8), (107.5, 419.3), (103.6, 423.4), (98.4, 468.2), (128.2, 472.4)],
              [(320.9, 272.3), (321.4, 253.3), (255.2, 255.4), (252.9, 274.6)]):
        losa_fina('BaldosaRoja', p, .16, 9)
        q = limpiar(p)
        for a, b in zip(q, q[1:] + q[:1]):
            n = max(1, int(math.dist(a, b) / 8))
            cinta('Solera', [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)], .26, .175, 'Solera')
    for p in ([(198, 424), (208, 423.6), (208, 445), (198.4, 445.4)], [(211, 423.4), (220, 423), (218, 445), (211, 445)], [(198.6, 450), (217.6, 449.4), (216, 469), (198.6, 470)],
              [(105, 428), (118, 427), (118, 444), (103.6, 445)], [(262, 258), (285, 257.4), (285, 263), (262, 263.6)], [(262, 267), (285, 266.4), (285, 271.4), (262, 272)],
              [(291, 257.2), (314, 256.5), (314, 262), (291, 262.6)], [(291, 266.4), (314, 265.8), (314, 270.6), (291, 271.2)]):
        losa_fina('Pasto', p, .27, 7)
        q = limpiar(p)
        for a, b in zip(q, q[1:] + q[:1]):
            cinta('Solera', [a, b], .16, .3, 'Solera')
    nivel(ant)


def bordes(ciudad):
    """Vereda entre cada plaza y la calzada: avanza desde el borde hasta la línea exacta de la calle o un edificio."""
    ant = nivel(None)
    grupo('Centro_Plazoletas')
    TOPE = 9
    n = 0

    def alcance(x, y, g):
        """Distancia hasta la calzada en la dirección g; TOPE si no hay nada cerca."""
        d = 0.0
        while d < TOPE:
            if ciudad.en_calzada(x + g[0] * d, y + g[1] * d) or ciudad.hay_edificio(x + g[0] * d, y + g[1] * d):
                return d
            d += .1
        return TOPE

    def tramo(q, r, d, s, t, e):
        if max(d, e) <= .15 or max(d, e) >= TOPE:
            return 0
        quad('Vereda', (*q, .152), (*s, .152), (*t, .152), (*r, .152), (0, 0, 1))
        L = math.dist(r, t)
        if L > .05:
            quad('Solera', (*r, .152), (*t, .152), (*t, 0), (*r, 0), ((t[1] - r[1]) / L, (r[0] - t[0]) / L, 0))
        return 1
    for p in (PLAZA, *(q for k, q in ciudad.PLAZAS.items() if k != 565137572), [(193.6, 420), (193.4, 429.6), (123, 433.4), (122.6, 418.8)]):
        p = limpiar(p)
        lados = []
        for a, b in zip(p, p[1:] + p[:1]):
            L = math.dist(a, b)
            lados.append((a, b, L, ((b[1] - a[1]) / L, (a[0] - b[0]) / L)))
        for (a, b, L, g), (_, _, _, h) in zip(lados, lados[1:] + lados[:1]):
            m = max(1, round(L / 1.0))
            f = []
            for i in range(m + 1):
                x, y = a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m
                d = alcance(x, y, g)
                f.append(((x, y), (x + g[0] * d, y + g[1] * d), d))
            giro = math.atan2(g[0] * h[1] - g[1] * h[0], g[0] * h[0] + g[1] * h[1])
            if giro > .05:                     # esquina saliente: abanico hasta la calzada
                g0, k = math.atan2(g[1], g[0]), max(1, math.ceil(giro / .12))
                for i in range(1, k + 1):
                    c = (cos(g0 + giro * i / k), sin(g0 + giro * i / k))
                    d = alcance(*b, c)
                    f.append((b, (b[0] + c[0] * d, b[1] + c[1] * d), d))
            for u, v in zip(f, f[1:]):
                n += tramo(*u, *v)
    nivel(ant)
    print('tramos de vereda junto a las plazas', n)


def mobiliario(poner, calles, ciudad):
    """Faroles, bolardos, escaños, papeleros, terrazas de café y jardineras. Ubicación interpretativa según fotos."""
    ocupado = []

    def libre(x, y, d):
        if any(math.hypot(x - a, y - b) < d for a, b in ocupado):
            return False
        ocupado.append((x, y))
        return True

    def bocacalle(x, y, u, m=0.0):
        """Dentro de otra calle que cruza a la de dirección u: ahí no va mobiliario, para no cerrar el paso."""
        for _, w, linea in calles:
            for a, b in zip(linea, linea[1:]):
                L = math.dist(a, b)
                if L < .01:
                    continue
                v = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
                if abs(u[0] * v[1] - u[1] * v[0]) < .5:
                    continue
                t = (x - a[0]) * v[0] + (y - a[1]) * v[1]
                if -m <= t <= L + m and abs((x - a[0]) * v[1] - (y - a[1]) * v[0]) < w / 2 + m:
                    return True
        return False
    for i in range(16):
        g = 2 * pi * i / 16 + pi / 16
        P = lambda r, e: (C0[0] + r * cos(g + e), C0[1] + r * sin(g + e))
        poner('Obj_Farol', *P(17.4, 0), .17, math.degrees(g))
        poner('Obj_Farol', *P(34, 0), .17, math.degrees(g))
        if i % 2:
            poner('Obj_Escano', *P(18.7, .16), .17, math.degrees(g + .16) + 90)
            poner('Obj_Escano', *P(34.9, -.1), .17, math.degrees(g - .1) + 90)
            poner('Obj_Basurero', *P(18.9, -.14), .17, 0)
    for i in range(44):
        g = 2 * pi * i / 44
        r = 8.35 + .3 * sin(i * 2.7)
        poner('Obj_Agapanto', C0[0] + r * cos(g), C0[1] + r * sin(g), .27, i * 77 % 360, .85 + .3 * abs(sin(i * 1.9)))
    p = limpiar(PLAZA)
    for a, b in zip(p, p[1:] + p[:1]):
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for i in range(int(L / 14)):
            t = 7 + i * 14
            if t < L - 3:
                poner('Obj_Farol', a[0] + u[0] * t - u[1] * 1.4, a[1] + u[1] * t + u[0] * 1.4, .17, math.degrees(math.atan2(u[1], u[0])))
        for i in range(int(L / 2.6)):
            t = 1.3 + i * 2.6
            poner('Obj_Bolardo', a[0] + u[0] * t - u[1] * .45, a[1] + u[1] * t + u[0] * .45, .17, 0)
    for vid, w, linea in calles:
        d, k = 5.0, 0
        paseo = vid in ciudad.PEATONAL
        for a, b in zip(linea, linea[1:]):
            L = math.dist(a, b) or 1
            u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            G = math.degrees(math.atan2(u[1], u[0]))
            while d < L:
                k += 1
                o = lambda s, e: (a[0] + u[0] * d - u[1] * s * (w / 2 + e), a[1] + u[1] * d + u[0] * s * (w / 2 + e))
                s = 1 if k // 4 % 2 else -1
                if ciudad.historico(a[0], a[1]):
                    if k % 4 == 0:
                        q = o(s, .5)
                        if not ciudad.en_plazas(*q) and not ciudad.hay_edificio(*q) and not ciudad.hay_calle(*q) and not bocacalle(*q, u, .3) and libre(*q, 9):
                            poner('Obj_Farol', *q, .17, G + 90)
                    if paseo:
                        for z in (-1, 1):
                            q = o(z, .12)
                            if not ciudad.hay_edificio(*q) and not ciudad.en_plazas(*q) and not bocacalle(*q, u, -.1):
                                poner('Obj_Domo' if q[0] < 98 and k % 6 else 'Obj_Bolardo', *q, .1, 0)
                        if k % 9 == 5:
                            q = o(-s, -1.0)
                            if not ciudad.en_plazas(*q) and not bocacalle(*q, u, 1.5) and libre(*q, 5):
                                poner('Obj_Jardinera', *q, .08, G)
                        if k % 9 == 1:
                            q = o(s, -.9)
                            if not ciudad.en_plazas(*q) and not bocacalle(*q, u, 1.5) and libre(*q, 5):
                                poner('Obj_Escano', *q, .08, G + (180 if s > 0 else 0))
                d += 2.8
            d -= L
    for x, y in ((92, 420), (84, 420.4), (76, 420.8), (68, 421.2), (60, 421.4), (128, 422), (136, 422), (258, 294), (258, 301), (20, 288.4), (12, 288.8), (4, 289.2), (-24, 345), (-24.4, 350), (-24.8, 355), (-33, 440), (-33.4, 446), (-33.8, 452), (8, 414.5), (14, 414.3)):
        if not ciudad.hay_edificio(x, y):
            poner('Obj_Terraza', x, y, .1, (x * 31) % 40)
    for x, y in ((201, 428), (205, 441), (215, 430), (214, 442), (204, 455), (212, 465), (108, 432), (114, 441), (268, 260), (280, 270), (297, 259), (308, 268)):
        poner('Obj_ArbolG' if x % 3 else 'Obj_ArbolA', x, y, .22, x * 7 % 360, .8)
    for x, y, g in ((288, 259, 0), (288, 269, 0), (209.6, 432, 90), (209.6, 456, 90), (120, 440, 90), (20, 146, 0), (24, 138, 90)):
        poner('Obj_Escano', x, y, .17, g)
        poner('Obj_Farol', x + 2, y + .3, .17, 0)


def paseos():
    """Recorridos cerrados de los peatones: anillo y diagonales de la plaza, contorno, Cordovez, Prat y Balmaceda."""
    P = lambda r, g: (C0[0] + r * cos(g), C0[1] + r * sin(g))
    anl = [P(17.0, 2 * pi * i / 24) for i in range(24)]
    ext = [P(33.4, -2 * pi * i / 36) for i in range(36)]
    borde = [(234, 292), (124, 294), (111.5, 403), (113, 407.6), (222, 403.8), (228, 361)]
    cruz = [P(56, SENDAS[1]), P(17, SENDAS[1]), P(17, SENDAS[1] + .5), P(17, SENDAS[2] + .5), P(17, SENDAS[3] + .4), P(17, SENDAS[4]), P(50, SENDAS[4]), P(17, SENDAS[4]), P(17, SENDAS[5]), P(58, SENDAS[5]),
            P(17, SENDAS[5]), P(17, SENDAS[6]), P(17, SENDAS[7]), P(17, SENDAS[0]), P(17, SENDAS[1])]
    cord = [(108, 285.6), (60, 288), (-14, 291.6), (-14, 288.6), (60, 285.0), (108, 282.8)]
    prat = [(94, 417.8), (40, 419.8), (-20, 422), (-20, 418.4), (40, 416.6), (94, 414.6)]
    balm = [(-21.4, 296), (-25, 350), (-30, 410), (-27, 410), (-22, 350), (-18.4, 296)]
    expl = [(196, 423), (128, 425), (128, 428), (196, 425.6)]
    R = []
    for L, h in ((anl, .17), (ext, .17), (borde, .17), (cruz, .17), (cord, .09), (prat, .09), (balm, .09), (expl, .16)):
        r = []
        for a, b in zip(L, L[1:] + L[:1]):
            n = max(1, int(math.dist(a, b) / 6))
            r += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        r.append(r[0])
        R.append([[round(x, 2), round(y, 2), round(alt(x, y) + h, 3)] for x, y in r])
    return R


def todos():
    for f in (catedral, arzobispado, corte, municipalidad, intendencia, museo, teatro, banco, santo_domingo, san_francisco, merced, plaza_san_francisco, videla):
        f()
    return plaza()
