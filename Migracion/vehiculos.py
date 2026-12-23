"""Autos, micro y moto con carrocería curva. No reproducen ninguna marca.

El frente mira a +x. La superficie se define por perfiles (techo, cintura, zócalo y planta) y las piezas
(vidrios, focos, junturas, pasarruedas) se recortan sobre ella con planos, así los bordes quedan limpios.
"""
import math
from malla import caja, grupo, quad, tri_suave, torno, tubo

pi, cos, sin = math.pi, math.cos, math.sin


def curva(P):
    """Interpolación monótona (Fritsch-Carlson) por los puntos (x, valor)."""
    P = sorted(P)
    d = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(P, P[1:])]
    m = [d[0]] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [d[-1]]

    def f(x):
        if x <= P[0][0]:
            return P[0][1]
        if x >= P[-1][0]:
            return P[-1][1]
        i = next(i for i in range(len(P) - 1) if x <= P[i + 1][0])
        h = P[i + 1][0] - P[i][0]
        t = (x - P[i][0]) / h
        return ((1 + 2 * t) * (1 - t) ** 2 * P[i][1] + t * (1 - t) ** 2 * h * m[i] + t * t * (3 - 2 * t) * P[i + 1][1]
                + t * t * (t - 1) * h * m[i + 1])
    return f


def partir(pol, pl):
    """Divide un polígono por el plano a·x + b·y + c·z >= d. Los vértices llevan posición y normal."""
    a, b, c, d = pl
    s = [a * v[0] + b * v[1] + c * v[2] - d for v in pol]
    if min(s) >= -1e-7:
        return pol, None
    if max(s) <= 1e-7:
        return None, pol
    A, B = [], []
    for i, v in enumerate(pol):
        w, p, q = pol[(i + 1) % len(pol)], s[i], s[(i + 1) % len(pol)]
        (A if p >= 0 else B).append(v)
        if (p >= 0) != (q >= 0):
            t = p / (p - q)
            m = tuple(k + (l - k) * t for k, l in zip(v, w))
            A.append(m)
            B.append(m)
    return A, B


def poligono(P, ejes=(0, 2)):
    """Planos interiores de un polígono convexo dibujado en dos ejes (0 x, 1 y, 2 altura)."""
    cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
    r = []
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        n = (y0 - y1, x1 - x0)
        L = math.hypot(*n)
        n = (n[0] / L, n[1] / L)
        if n[0] * (cx - x0) + n[1] * (cy - y0) < 0:
            n = (-n[0], -n[1])
        k = [0, 0, 0]
        k[ejes[0]], k[ejes[1]] = n
        r.append((*k, n[0] * x0 + n[1] * y0))
    return r


def crecer(planos, e):
    return [(a, b, c, d - e) for a, b, c, d in planos]


def rueda(x, y, R, ancho, lado, moto=False):
    """Neumático con hombros, llanta de aleación y disco."""
    c, e = (x, y, R), (0, lado, 0)
    w = ancho / 2
    r = R * (.72 if moto else .66)
    torno('Neumatico', c, e, [(r, -w * .9), (R * .9, -w), (R * .985, -w * .72), (R, -w * .3), (R, w * .3), (R * .985, w * .72),
                              (R * .9, w), (r, w * .9)], 36)
    torno('Llanta', c, e, [(r, w * .9), (r * .96, w * .8), (r * .9, w * .25), (r * .9, -w * .8)], 36, False)
    torno('Goma', c, e, [(r * .9, -w * .2), (0.001, -w * .2)], 24, False)
    torno('MetalClaro', c, e, [(r * .74, w * .02), (r * .74, w * .08), (.001, w * .08)], 28, False)
    n = 5
    for i in range(n * 2):
        a = 2 * pi * (i // 2) / n + (.17 if i % 2 else -.17)
        b = 2 * pi * (i // 2) / n
        p0 = (x + r * .16 * cos(b), R + r * .16 * sin(b))
        p1 = (x + r * .97 * cos(a), R + r * .97 * sin(a))
        g = (sin(a) * .017, -cos(a) * .017)
        y0, y1, y2 = y + lado * w * .82, y + lado * w * .74, y + lado * w * .3
        A, B = (p0[0] - g[0] * 1.5, y0, p0[1] - g[1] * 1.5), (p0[0] + g[0] * 1.5, y0, p0[1] + g[1] * 1.5)
        C, D = (p1[0] + g[0], y1, p1[1] + g[1]), (p1[0] - g[0], y1, p1[1] - g[1])
        quad('Llanta', A, B, C, D, (0, lado, 0))
        for P, Q, s in ((A, D, -1), (B, C, 1)):
            quad('Llanta', P, Q, (Q[0], y2, Q[2]), (P[0], y2, P[2]), (g[0] * s, 0, g[1] * s))
    torno('Llanta', c, e, [(r * .2, w * .4), (r * .19, w * .84), (r * .08, w * .9), (.001, w * .9)], 18)


def carroceria(nombre, d):
    """d: diccionario con las medidas y perfiles del modelo."""
    grupo(nombre)
    L0, L1, W = d['atras'], d['frente'], d['ancho'] / 2
    Zt, Zb, Zs = curva(d['techo']), curva(d['cintura']), curva(d['zocalo'])
    R = d['rueda']
    ejes = d['ejes']
    red = d.get('redondeo', .5)

    def Wp(x):
        k = 1.0
        for q, s, c in ((L1, 1, d.get('punta', .2)), (L0, -1, d.get('cola', .14))):
            t = 1 - (q - x) * s / red
            if t > 0:
                k *= 1 - c * t ** 2.4
        return W * k
    tum = d.get('tumble', .27)

    def seccion(x, v):
        w, zs, zb, zt = Wp(x), Zs(x), Zb(x), Zt(x)
        zb = min(zb, zt - .015)
        alto = zt - zb
        g = min(1, alto / .42)
        yb = w * (.965 - .02 * g)
        zr, yr = zb + alto * (.45 + .43 * g), w * (.93 - tum * g + (.0 if g > .3 else 0))
        if v <= 1:
            t = v
            y = w * (.93 + .07 * sin(pi * min(1, t * 1.15) * .5) - .035 * max(0, t - .72) / .28)
            return y, zs + (zb - zs) * t
        if v <= 2:
            t = v - 1
            return yb + (yr - yb) * t + .025 * g * sin(pi * t), zb + (zr - zb) * t
        t = (v - 2) * pi / 2
        n = .72
        return yr * abs(cos(t)) ** n if t < pi / 2 - 1e-6 else 0.0, zr + (zt - zr) * sin(t) ** n if t > 1e-6 else zr
    # Estaciones: más finas en los extremos
    X = []
    n = d.get('nx', 84)
    for i in range(n + 1):
        t = i / n
        X.append(L0 + (L1 - L0) * (t - .055 * sin(2 * pi * t)))
    V = [i / 12 for i in range(12)] + [1 + i / 8 for i in range(8)] + [2 + i / 12 for i in range(13)]
    caida = d.get('caida', .1)

    def punto(x, v):
        y, z = seccion(x, v)
        zs, zt = Zs(x), Zt(x)
        t = (z - zs) / max(.05, zt - zs)
        # Los extremos se curvan: parachoques salido y capó recogido
        for q, s in ((L1, 1), (L0, -1)):
            k = max(0, 1 - (q - x) * s / .45)
            if k:
                x -= s * k * k * caida * (abs(t - .32) / .68) ** 1.8
        return (x, y, z)
    G = [[punto(x, v) for v in V] for x in X]

    def cruz(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

    def resta(a, b):
        return tuple(i - j for i, j in zip(a, b))
    Nn = []
    for i in range(len(X)):
        f = []
        for j in range(len(V)):
            a, b = G[max(0, i - 1)][j], G[min(len(X) - 1, i + 1)][j]
            c, e = G[i][max(0, j - 1)], G[i][min(len(V) - 1, j + 1)]
            m = cruz(resta(b, a), resta(e, c))
            L = math.sqrt(sum(k * k for k in m)) or 1
            m = tuple(k / L for k in m)
            if j == len(V) - 1:
                m = (m[0], 0, m[2])
            if m[1] < -.05 or (m[1] <= .05 and m[2] < 0):
                m = tuple(-k for k in m)
            f.append(m)
        Nn.append(f)
    # Regiones, por prioridad: (material, planos, tramo de v permitido)
    reg = []
    for xe in ejes:
        arco = lambda r: [(-cos(t), 0, -sin(t), -cos(t) * xe - sin(t) * R - r) for t in [2 * pi * k / 28 for k in range(28)]]
        reg.append((None, arco(R + .045), (0, 1.5)))
        reg.append((d.get('aleta', 'Goma') if d.get('aletas') else 'Pintura', arco(R + (.115 if d.get('aletas') else .075)), (0, 1.2)))
    for mat, pl, v in d['piezas']:
        if mat == 'VidrioAuto':
            reg.append((mat, pl, v))
        elif mat != '_marco':
            reg.append((mat, pl, v))
    for mat, pl, v in d['piezas']:
        if mat == 'VidrioAuto':
            reg.append(('PlasticoNegro', crecer(pl, .022), v))

    def emitir(mat, pol):
        if mat is None:
            return
        for lado in (1, -1):
            q = [((v[0], v[1] * lado, v[2]), (v[3], v[4] * lado, v[5])) for v in pol]
            for k in range(1, len(q) - 1):
                tri_suave(mat, q[0], q[k], q[k + 1])

    def repartir(pol, v):
        resto = [pol]
        for mat, pl, (v0, v1) in reg:
            if not v0 <= v < v1:
                continue
            nuevos = []
            for p in resto:
                dentro = p
                fuera = []
                for k in pl:
                    dentro, o = partir(dentro, k)
                    if o:
                        fuera.append(o)
                    if not dentro:
                        break
                if dentro:
                    emitir(mat, dentro)
                    nuevos += fuera
                else:
                    nuevos.append(p)
            resto = nuevos
            if not resto:
                return
        for p in resto:
            emitir('Pintura', p)
    for i in range(len(X) - 1):
        for j in range(len(V) - 1):
            repartir([(*G[a][b], *Nn[a][b]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], (V[j] + V[j + 1]) / 2)
    # Tapas delantera y trasera, cerradas hacia el plano central
    for i, s in ((len(X) - 1, 1), (0, -1)):
        for j in range(len(V) - 1):
            a, b = G[i][j], G[i][j + 1]
            na = tuple(k * .5 + l * .5 for k, l in zip(Nn[i][j], (s, 0, 0)))
            nb = tuple(k * .5 + l * .5 for k, l in zip(Nn[i][j + 1], (s, 0, 0)))
            m = 6
            for q in range(m):
                f0, f1 = 1 - q / m, 1 - (q + 1) / m
                u = lambda p, n, f: (p[0] + s * .05 * (1 - f * f), p[1] * f, p[2], s * (1 - f * .3), n[1] * f * .6, n[2] * f * .3)
                repartir([u(a, na, f0), u(b, nb, f0), u(b, nb, f1), u(a, na, f1)], .5)
    # Piso y pasarruedas
    for i in range(len(X) - 1):
        a, b = G[i][0], G[i + 1][0]
        if not any(abs((a[0] + b[0]) / 2 - e) < R + .06 for e in ejes):
            quad('Goma', (a[0], -a[1], a[2]), (b[0], -b[1], b[2]), (b[0], b[1], b[2]), (a[0], a[1], a[2]), (0, 0, -1))
    for xe in ejes:
        r = R + .046
        for lado in (1, -1):
            for k in range(20):
                t0, t1 = -.35 + (pi + .7) * k / 20, -.35 + (pi + .7) * (k + 1) / 20
                p, q = (xe + r * cos(t0), R + r * sin(t0)), (xe + r * cos(t1), R + r * sin(t1))
                y0, y1 = lado * (Wp(xe) * .985), lado * (W - .34)
                quad('Goma', (p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1]),
                     (-cos((t0 + t1) / 2), 0, -sin((t0 + t1) / 2)))
                quad('Goma', (p[0], y1, p[1]), (q[0], y1, q[1]), (xe, y1, R), (xe, y1, R), (0, lado, 0))
            rueda(xe, lado * (Wp(xe) - d.get('banda', .21) / 2 - .012), R, d.get('banda', .21), lado)
    # Espejos, manillas, patente y limpiaparabrisas
    if 'espejo' in d:
        x, z = d['espejo']
        for lado in (1, -1):
            y = lado * (W * .95 + .1)
            elipsoide('Pintura', (x, y, z), .075, .125, .078, n=12)
            elipsoide('VidrioAuto', (x - .03, y, z), .055, .108, .062, n=10)
            tubo('PlasticoNegro', (x + .02, lado * W * .9, z - .05), (x + .02, y, z - .02), .018, lados=6)
    for x, z in d.get('manillas', ()):
        for lado in (1, -1):
            y = seccion(x, (z - Zs(x)) / (Zb(x) - Zs(x)))[0]
            caja('Pintura', x, lado * (y + .012), z, .17, .025, .028, base=True)
    if d.get('patente', True):
        caja('FaroBlanco', L1 + .055, 0, d.get('zpat', .36), .012, .36, .13, base=True)
        caja('FaroBlanco', L0 - .055, 0, d.get('zpat_t', .8), .012, .36, .13, base=True)


def simple(x0, x1, z0, z1, y0=None):
    """Caja de recorte en x y altura; y0 limita a |y| mayor que y0."""
    r = [(1, 0, 0, x0), (-1, 0, 0, -x1), (0, 0, 1, z0), (0, 0, -1, -z1)]
    return r + ([(0, 1, 0, y0)] if y0 is not None else [])


def junta(x0, z0, x1, z1, e=.0045):
    n = (z1 - z0, x0 - x1)
    L = math.hypot(*n)
    n = (n[0] / L, n[1] / L)
    k = n[0] * x0 + n[1] * z0
    return [(n[0], 0, n[1], k - e), (-n[0], 0, -n[1], -k - e), (0, 0, 1, min(z0, z1)), (0, 0, -1, -max(z0, z1))]


LADO, ALTO = (0, 2.2), (1.35, 3)


def frente(L1, z0, z1, L0, t0, t1, rejilla=(.5, .6), toma=(.24, .37), yf=.42, yt=.45, fondo=.42):
    """Focos, parrilla, toma de aire y luces traseras."""
    foco = poligono([(L1 + .3, z0), (L1 + .3, z1 - .035), (L1 - fondo, z1 + .03), (L1 - fondo + .1, z0 + .035)]) + [(0, 1, 0, yf)]
    cola = poligono([(L0 - .3, t0), (L0 - .3, t1), (L0 + .3, t1 - .01), (L0 + .2, t0 + .04)]) + [(0, 1, 0, yt)]
    r = [('Foco', foco, (0, 3)), ('PlasticoNegro', crecer(foco, .013), (0, 3)),
         ('FocoRojo', cola, (0, 3)), ('PlasticoNegro', crecer(cola, .008), (0, 3)),
         ('PlasticoNegro', simple(L1 - .16, L1 + .2, rejilla[0], rejilla[1]) + [(0, -1, 0, -yf + .03)], (0, 3)),
         ('PlasticoNegro', simple(L1 - .16, L1 + .2, toma[0], toma[1]) + [(0, -1, 0, -.62)], (0, 3)),
         ('PlasticoNegro', simple(L0 - .2, L0 + .14, toma[0], toma[0] + .1) + [(0, -1, 0, -.6)], (0, 3))]
    # Capó: dos junturas laterales y una al frente
    r.append(('PlasticoNegro', [(0, 1, 0, .655), (0, -1, 0, -.663), (1, 0, 0, L1 - 1.15), (-1, 0, 0, -L1 + .16), (0, 0, 1, z1 + .04)], (2, 3)))
    r.append(('PlasticoNegro', [(1, 0, 0, L1 - .165), (-1, 0, 0, -L1 + .155), (0, -1, 0, -.66)], (2, 3)))
    return r


def sedan():
    p = [('VidrioAuto', poligono([(.98, .95), (.28, 1.37), (-.18, 1.395), (-.18, .95)]), (1, 2.05)),
         ('VidrioAuto', poligono([(-.27, .95), (-.27, 1.395), (-.86, 1.35), (-1.12, .97)]), (1, 2.05)),
         ('VidrioAuto', poligono([(-1.2, .985), (-.96, 1.32), (-1.02, 1.3), (-1.42, 1.0)]), (1, 2.05)),
         ('VidrioAuto', [(0, 0, 1, .985), (0, 0, -1, -1.385), (1, 0, 0, .15), (.0, -1, -.32, -.98)], (1.6, 3)),
         ('VidrioAuto', [(0, 0, 1, 1.01), (0, 0, -1, -1.375), (-1, 0, 0, .8), (.0, -1, -.32, -.95)], (1.6, 3)),
         ('PlasticoNegro', junta(1.0, .3, 1.02, .93), (0, 1.1)), ('PlasticoNegro', junta(-.22, .27, -.225, .95), (0, 1.1)),
         ('PlasticoNegro', junta(-1.02, .62, -1.2, .97), (0, 1.1)), ('PlasticoNegro', junta(-1.0, .3, -1.02, .62), (0, 1.1)),
         ('PlasticoNegro', junta(1.02, .285, -1.0, .285), (0, 1.1)),
         ('PlasticoNegro', simple(-3, 3, .1, .215), (0, .3))] + frente(2.2, .6, .735, -2.2, .74, .9)
    carroceria('Obj_Sedan', dict(
        atras=-2.2, frente=2.2, ancho=1.74, rueda=.31, ejes=(1.32, -1.27), piezas=p,
        techo=[(-2.2, .97), (-1.75, 1.04), (-1.5, 1.07), (-.85, 1.41), (-.2, 1.47), (.2, 1.45), (1.05, .985), (1.6, .89), (2.0, .79), (2.2, .7)],
        cintura=[(-2.2, .9), (-1.5, .95), (0, .925), (1.0, .905), (1.7, .82), (2.2, .66)],
        zocalo=[(-2.2, .3), (-1.9, .22), (0, .19), (1.9, .2), (2.2, .24)],
        espejo=(.82, 1.0), manillas=((-.1, .8), (-1.0, .82)), zpat=.4, zpat_t=.8))


def hatch():
    p = [('VidrioAuto', poligono([(.95, .99), (.36, 1.4), (-.12, 1.43), (-.12, .99)]), (1, 2.05)),
         ('VidrioAuto', poligono([(-.21, .99), (-.21, 1.43), (-.95, 1.39), (-1.08, 1.04)]), (1, 2.05)),
         ('VidrioAuto', [(0, 0, 1, 1.02), (0, 0, -1, -1.425), (1, 0, 0, .25), (.0, -1, -.32, -.97)], (1.6, 3)),
         ('VidrioAuto', [(0, 0, 1, 1.05), (0, 0, -1, -1.4), (-1, 0, 0, 1.2), (.0, -1, -.25, -.86)], (1.2, 3)),
         ('PlasticoNegro', junta(.98, .3, 1.0, .97), (0, 1.1)), ('PlasticoNegro', junta(-.165, .27, -.17, .99), (0, 1.1)),
         ('PlasticoNegro', junta(-.92, .6, -1.1, 1.02), (0, 1.1)), ('PlasticoNegro', junta(1.0, .285, -.85, .285), (0, 1.1)),
         ('PlasticoNegro', simple(-3, 3, .1, .22), (0, .3))] + frente(1.87, .64, .8, -1.87, .84, 1.08, (.54, .62), yf=.4, yt=.5)
    carroceria('Obj_Hatch', dict(
        atras=-1.87, frente=1.87, ancho=1.66, rueda=.3, ejes=(1.2, -1.2), piezas=p, cola=.1,
        techo=[(-1.87, 1.0), (-1.78, 1.12), (-1.45, 1.42), (-.7, 1.5), (0, 1.515), (.3, 1.49), (1.08, 1.03), (1.5, .94), (1.75, .85), (1.87, .76)],
        cintura=[(-1.87, .96), (-1.2, 1.01), (0, .97), (1.0, .945), (1.5, .87), (1.87, .72)],
        zocalo=[(-1.87, .32), (-1.6, .24), (0, .2), (1.6, .21), (1.87, .26)],
        espejo=(.82, 1.05), manillas=((-.05, .84), (-.92, .86)), zpat=.42, zpat_t=.66))


def suv():
    p = [('VidrioAuto', poligono([(.98, 1.14), (.42, 1.56), (-.12, 1.59), (-.12, 1.12)]), (1, 2.05)),
         ('VidrioAuto', poligono([(-.21, 1.12), (-.21, 1.59), (-1.02, 1.57), (-1.12, 1.14)]), (1, 2.05)),
         ('VidrioAuto', poligono([(-1.22, 1.15), (-1.13, 1.56), (-1.6, 1.51), (-1.78, 1.2)]), (1, 2.05)),
         ('VidrioAuto', [(0, 0, 1, 1.17), (0, 0, -1, -1.585), (1, 0, 0, .3), (.0, -1, -.3, -1.08)], (1.6, 3)),
         ('VidrioAuto', [(0, 0, 1, 1.2), (0, 0, -1, -1.55), (-1, 0, 0, 1.7), (.0, -1, -.25, -.98)], (1.2, 3)),
         ('PlasticoNegro', junta(1.0, .4, 1.02, 1.1), (0, 1.1)), ('PlasticoNegro', junta(-.165, .38, -.17, 1.12), (0, 1.1)),
         ('PlasticoNegro', junta(-.98, .72, -1.17, 1.14), (0, 1.1)), ('PlasticoNegro', junta(1.0, .42, -.9, .42), (0, 1.1)),
         ('PlasticoNegro', simple(-3, 3, .1, .4), (0, .5))] + frente(2.2, .74, .9, -2.2, .92, 1.1, (.62, .86), (.3, .46), .48, .5)
    carroceria('Obj_SUV', dict(
        atras=-2.2, frente=2.2, ancho=1.84, rueda=.36, ejes=(1.33, -1.33), piezas=p, aletas=True, aleta='PlasticoNegro', banda=.235, cola=.1,
        techo=[(-2.2, 1.12), (-2.08, 1.28), (-1.75, 1.58), (-1.0, 1.67), (0, 1.69), (.35, 1.66), (1.15, 1.19), (1.7, 1.1), (2.05, 1.0), (2.2, .9)],
        cintura=[(-2.2, 1.08), (-1.5, 1.13), (0, 1.1), (1.1, 1.08), (1.8, 1.0), (2.2, .84)],
        zocalo=[(-2.2, .42), (-1.9, .32), (0, .27), (1.9, .3), (2.2, .36)],
        espejo=(.86, 1.2), manillas=((-.05, .96), (-1.0, .98)), zpat=.5, zpat_t=.78))
    for s in (-1, 1):
        tubo('MetalClaro', (.15, s * .58, 1.715), (-1.4, s * .58, 1.69), .016, lados=8)


def pickup():
    p = [('VidrioAuto', poligono([(1.12, 1.17), (.62, 1.6), (.12, 1.63), (.12, 1.15)]), (1, 2.05)),
         ('VidrioAuto', poligono([(.03, 1.15), (.03, 1.63), (-.6, 1.62), (-.66, 1.17)]), (1, 2.05)),
         ('VidrioAuto', [(0, 0, 1, 1.2), (0, 0, -1, -1.63), (1, 0, 0, .45), (.0, -1, -.3, -1.1)], (1.6, 3)),
         ('VidrioAuto', [(0, 0, 1, 1.22), (0, 0, -1, -1.58), (-1, 0, 0, .72), (.0, -1, -.2, -.9)], (1.6, 3)),
         ('PlasticoNegro', junta(1.14, .48, 1.16, 1.14), (0, 1.1)), ('PlasticoNegro', junta(.075, .45, .07, 1.15), (0, 1.1)),
         ('PlasticoNegro', junta(-.72, .48, -.73, 1.15), (0, 1.1)), ('PlasticoNegro', junta(-.86, .42, -.87, 1.17, .012), (0, 1.1)),
         ('PlasticoNegro', simple(-3, 3, .1, .46), (0, .4))] + frente(2.6, .84, 1.0, -2.6, .82, 1.06, (.68, .98), (.4, .54), .5, .62)
    carroceria('Obj_Pickup', dict(
        atras=-2.6, frente=2.6, ancho=1.86, rueda=.38, ejes=(1.62, -1.5), piezas=p, banda=.25, cola=.03, red=.4, aletas=True, aleta='PlasticoNegro',
        techo=[(-2.6, 1.13), (-.95, 1.135), (-.9, 1.15), (-.7, 1.66), (-.3, 1.735), (.4, 1.735), (.6, 1.7), (1.3, 1.22), (1.9, 1.15), (2.4, 1.06), (2.6, .96)],
        cintura=[(-2.6, 1.1), (-.9, 1.12), (0, 1.13), (1.2, 1.11), (2.1, 1.05), (2.6, .9)],
        zocalo=[(-2.6, .56), (-2.2, .44), (0, .38), (2.2, .4), (2.6, .48)], caida=.07,
        espejo=(1.0, 1.24), manillas=((.18, 1.0), (-.55, 1.0)), zpat=.56, zpat_t=.6))
    # Pick-up: hueco de carga insinuado con borde y lona negra
    caja('PlasticoNegro', -1.75, 0, 1.115, 1.6, 1.5, .035)
    for s in (-1, 1):
        caja('Pintura', -1.75, s * .82, 1.12, 1.66, .09, .05)
    caja('Pintura', -2.56, 0, 1.12, .07, 1.7, .05)
    for s in (-1, 1):
        tubo('PlasticoNegro', (-1.0, s * .72, 1.14), (-1.0, s * .55, 1.66), .032, lados=8)
    tubo('PlasticoNegro', (-1.0, -.55, 1.66), (-1.0, .55, 1.66), .032, lados=8)


def micro():
    p = []
    for i in range(6):
        x = 2.55 - i * 1.18
        p.append(('VidrioAuto', simple(x - 1.1, x, 1.36, 2.32), (.9, 2.4)))
    p += [('VidrioAuto', simple(2.72, 3.7, 1.2, 2.3), (.9, 2.4)),
          ('VidrioAuto', [(0, 0, 1, 1.2), (0, 0, -1, -2.42), (1, 0, 0, 3.86), (0, -1, 0, -1.03)], (0, 3)),
          ('PlasticoNegro', [(0, 0, 1, 2.46), (0, 0, -1, -2.72), (1, 0, 0, 3.8), (0, -1, 0, -.8)], (0, 3)),
          ('VidrioAuto', [(0, 0, 1, 1.45), (0, 0, -1, -2.3), (-1, 0, 0, 3.98), (0, -1, 0, -.9)], (0, 3)),
          ('FranjaMicro', simple(-5, 5, .82, 1.06), (0, 2)), ('PlasticoNegro', simple(-5, 5, .2, .42), (0, .4)),
          ('PlasticoNegro', junta(3.68, .45, 3.7, 2.32, .012), (0, 2.2)), ('PlasticoNegro', junta(2.74, .45, 2.74, 2.32, .012), (0, 2.2)),
          ('Foco', simple(3.85, 5, .62, .8, .66), (0, 3)), ('FocoRojo', simple(-5, -3.9, .9, 1.2, .9), (0, 3))]
    carroceria('Obj_Micro', dict(
        atras=-4.1, frente=4.1, ancho=2.3, rueda=.44, ejes=(2.2, -2.35), piezas=p, banda=.27, punta=.05, cola=.03, redondeo=.35, tumble=.06,
        techo=[(-4.1, 2.75), (-3.9, 2.88), (0, 2.9), (3.8, 2.88), (4.1, 2.72)], cintura=[(-4.1, 1.24), (4.1, 1.24)],
        zocalo=[(-4.1, .4), (0, .34), (4.1, .38)], caida=.05, nx=96, zpat=.44, zpat_t=.5))
    for s in (-1, 1):
        tubo('PlasticoNegro', (4.0, s * 1.05, 2.3), (4.3, s * 1.28, 2.2), .02, lados=6)
        caja('PlasticoNegro', 4.3, s * 1.28, 1.82, .1, .2, .4, base=True)
    caja('MetalClaro', -.6, 0, 2.88, 2.2, 1.3, .16)


def elipsoide(mat, c, a, b, h, giro=0.0, n=18):
    """Volumen redondeado con semiejes a (largo), b (ancho) y h (alto), inclinado en el plano xz."""
    cg, sg = cos(giro), sin(giro)

    def P(i, j):
        t, f = 2 * pi * i / (n * 2), pi * j / n
        k = lambda v, e: math.copysign(abs(v) ** e, v)
        u = (k(cos(t), .8) * k(sin(f), .8), k(sin(t), .8) * k(sin(f), .8), k(cos(f), .8))
        m = (cos(t) * sin(f) / a, sin(t) * sin(f) / b, cos(f) / h)
        L = math.sqrt(sum(q * q for q in m))
        m = tuple(q / L for q in m)
        x, y, z = u[0] * a, u[1] * b, u[2] * h
        return ((c[0] + x * cg - z * sg, c[1] + y, c[2] + x * sg + z * cg), (m[0] * cg - m[2] * sg, m[1], m[0] * sg + m[2] * cg))
    for i in range(n * 2):
        for j in range(n):
            a_, b_, c_, d_ = P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)
            tri_suave(mat, a_, b_, c_)
            tri_suave(mat, a_, c_, d_)


def curvo(mat, P, r, lados=10):
    """Tubo por una polilínea, con esferas en los codos."""
    for a, b in zip(P, P[1:]):
        e = tuple(j - i for i, j in zip(a, b))
        L = math.sqrt(sum(k * k for k in e))
        torno(mat, a, e, [(r, 0), (r, L)], lados)
    for p in P[1:-1]:
        elipsoide(mat, p, r, r, r, n=5)


def moto():
    """Moto naked de 150-200 cc, la clase más común en la ciudad. Ruedas aparte para que giren."""
    grupo('Obj_Moto')
    curvo('Chasis', [(.5, 0, .93), (.3, 0, .82), (-.12, 0, .74), (-.75, 0, .8)], .024)
    curvo('Chasis', [(.5, 0, .88), (.36, 0, .5), (.2, 0, .3), (-.2, 0, .3), (-.24, 0, .72)], .022)
    for s in (-1, 1):
        curvo('MetalClaro', [(.69, s * .105, .31), (.49, s * .1, .98)], .02, 14)
        curvo('MetalClaro', [(.69, s * .105, .31), (.6, s * .103, .62)], .029, 14)
        curvo('Chasis', [(-.18, s * .1, .42), (-.68, s * .1, .33)], .022)
        curvo('MetalClaro', [(-.38, s * .13, .74), (-.55, s * .12, .37)], .017)
        torno('FaroRojo', (-.55, s * .12, .37), (.17, 0, .37), [(.032, .08), (.032, .3)], 12)
        curvo('Chasis', [(.45, s * .05, 1.0), (.42, s * .2, 1.06), (.34, s * .37, 1.05)], .012)
        torno('Goma', (.345, s * .355, 1.05), (-.03, s, -.005), [(.018, -.11), (.019, 0), (.016, .02)], 12)
        curvo('PlasticoNegro', [(.44, s * .22, 1.06), (.4, s * .3, 1.2)], .006, 6)
        elipsoide('PlasticoNegro', (.4, s * .33, 1.24), .02, .075, .045, n=8)
        torno('VidrioAuto', (.379, s * .33, 1.24), (-1, 0, 0), [(.04, 0), (.001, .001)], 12, False)
        curvo('MetalClaro', [(.05, s * .1, .34), (.03, s * .24, .33)], .012, 8)
        elipsoide('Ambar', (.52, s * .17, .9), .035, .03, .02, n=6)
        elipsoide('Ambar', (-.86, s * .13, .8), .035, .03, .02, n=6)
    # Motor con aletas, escape y cadena
    elipsoide('MetalClaro', (.0, 0, .38), .2, .15, .13)
    for k in range(7):
        caja('MetalClaro', .17 + k * .012, 0, .43 + k * .032, .2, .2, .016, base=True)
    caja('Chasis', .19, 0, .43, .13, .13, .24)
    for s in (-1, 1):
        torno('Chasis', (-.03, 0, .38), (0, s, 0), [(.1, .13), (.095, .165), (.001, .17)], 20)
    curvo('MetalClaro', [(.31, -.05, .52), (.38, -.1, .36), (.2, -.15, .24), (-.25, -.17, .27)], .02)
    torno('MetalClaro', (-.22, -.17, .27), (-.55, -.02, .16), [(.022, 0), (.05, .07), (.055, .4), (.045, .45), (.02, .45)], 18)
    caja('Chasis', -.36, .115, .36, .62, .03, .055, base=True)
    # Estanque, asiento, cola y foco
    elipsoide('Pintura', (.22, 0, .92), .27, .155, .125, .12)
    torno('MetalClaro', (.24, 0, 1.035), (0, 0, 1), [(.035, 0), (.033, .015), (.001, .017)], 16)
    elipsoide('Cuero', (-.24, 0, .845), .3, .135, .055, -.05)
    elipsoide('Cuero', (-.6, 0, .895), .2, .115, .05, .1)
    elipsoide('Pintura', (-.72, 0, .84), .2, .095, .05, .22)
    elipsoide('FocoRojo', (-.91, 0, .89), .03, .07, .03, .2, 8)
    for s in (-1, 1):
        elipsoide('Pintura', (-.08, s * .115, .7), .17, .03, .09, .2, 10)
        elipsoide('Pintura', (.4, s * .15, .76), .13, .035, .12, -.4, 10)
    elipsoide('Chasis', (.57, 0, .93), .085, .1, .1, 0, 12)
    torno('Foco', (.6, 0, .93), (1, 0, -.08), [(.088, .03), (.07, .06), (.001, .075)], 20)
    elipsoide('PlasticoNegro', (.5, 0, 1.06), .05, .085, .035, .5, 8)
    elipsoide('PlasticoNegro', (.7, 0, .635), .22, .06, .02, -.1, 10)
    curvo('PlasticoNegro', [(-.8, 0, .8), (-.95, 0, .55)], .012, 6)
    caja('FaroBlanco', -.955, 0, .52, .01, .2, .13, base=True)
    grupo('Obj_MotoRueda')
    R, w = .31, .055
    c = (0, 0, 0)
    torno('Neumatico', c, (0, 1, 0), [(.235, -.04), (.27, -w), (.3, -.034), (R, 0), (.3, .034), (.27, w), (.235, .04)], 40)
    torno('Chasis', c, (0, 1, 0), [(.235, .04), (.215, .03), (.215, -.03), (.235, -.04)], 40, False)
    for i in range(5):
        a = 2 * pi * i / 5
        for s in (-1, 1):
            b = a + s * .22
            tubo('Chasis', (.04 * cos(a), s * .018, .04 * sin(a)), (.22 * cos(b), s * .006, .22 * sin(b)), .011, .009, 6)
    torno('Chasis', c, (0, 1, 0), [(.001, -.06), (.04, -.055), (.04, .055), (.001, .06)], 18, False)
    torno('MetalClaro', c, (0, 1, 0), [(.07, .06), (.13, .06), (.13, .066), (.07, .066)], 30, False)


def todos():
    sedan()
    hatch()
    suv()
    pickup()
    micro()
    moto()


if __name__ == '__main__':
    from malla import exportar
    from pathlib import Path
    todos()
    print(exportar(Path(__file__).resolve().parents[1] / 'MyProject/SourceArt/Faro'))
