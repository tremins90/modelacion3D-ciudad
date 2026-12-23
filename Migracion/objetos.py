"""Mobiliario, vegetación y autos. Cada objeto se modela en el origen y se instancia en Unreal."""
import math
import random
from malla import anillo, caja, grupo, quad, tri, tubo

cos, sin, pi = math.cos, math.sin, math.pi


def luminaria():
    """Farol doble curvo, como los de la avenida en las capturas de 2025."""
    grupo('Obj_Luminaria')
    anillo('Hormigon', 0, 0, [(.28, 0), (.28, .12)], 8)
    tubo('Metal', (0, 0, .1), (0, 0, 5.2), .085, .06)
    for s in (-1, 1):
        ant = (0, 0, 5.0)
        for i in range(1, 9):
            t = i / 8 * pi / 2
            p = (0, s * 1.75 * (1 - cos(t)), 5.0 + 2.5 * sin(t))
            tubo('Metal', ant, p, .045, .042, 6)
            ant = p
        caja('Metal', 0, s * 2.05, 7.46, .26, .72, .09, base=True)
        caja('Lampara', 0, s * 2.07, 7.44, .2, .6, .03, base=True)


def escano():
    grupo('Obj_Escano')
    for s in (-1, 1):
        caja('Hormigon', s * .72, 0, 0, .12, .5, .42)
        caja('Metal', s * .72, -.23, .42, .06, .05, .45)
    for i in range(5):
        caja('Madera', 0, -.18 + i * .1, .42, 1.8, .085, .045, base=True)
    for i in range(3):
        caja('Madera', 0, -.25, .55 + i * .12, 1.8, .04, .095, base=True)


def basurero():
    grupo('Obj_Basurero')
    tubo('Metal', (0, 0, 0), (0, 0, 1.05), .035)
    anillo('Verde', .22, 0, [(.15, .4), (.2, .42), (.22, .95), (.24, .97), (.2, .97)], 12)


def pedestal():
    grupo('Obj_Pedestal')
    for a, h, z in ((1.5, .16, 0), (1.2, .14, .16), (.86, 1.05, .3), (1.02, .1, 1.35)):
        caja('Marmol', 0, 0, z, a, a, h, base=True)


def busto():
    """Monolito del busto. La figura (genérica, no un retrato) es BustoMarmol, de Poly Haven."""
    grupo('Obj_Busto')
    caja('Piedra', 0, 0, 0, 1.1, 1.1, .2)
    caja('Piedra', 0, 0, .2, .62, .56, 1.25)
    caja('Bronce', -.29, 0, .85, .04, .4, .25)


def obelisco():
    grupo('Obj_Obelisco')
    caja('Piedra', 0, 0, 0, 2.6, 2.6, .25)
    caja('Piedra', 0, 0, .25, 1.7, 1.7, .45)
    a, b, h0, h1 = .55, .34, .7, 3.35
    e = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for i in range(4):
        (x, y), (u, v) = e[i], e[(i + 1) % 4]
        n = (x + u, y + v, .1)
        quad('Piedra', (x * a, y * a, h0), (u * a, v * a, h0), (u * b, v * b, h1), (x * b, y * b, h1), n)
        tri('Piedra', (x * b, y * b, h1), (u * b, v * b, h1), (0, 0, 3.7), n)


def semaforo():
    grupo('Obj_Semaforo')
    tubo('Metal', (0, 0, 0), (0, 0, 3.6), .07)
    caja('Metal', 0, 0, 0, .3, .3, .25)
    caja('Metal', -.12, 0, 2.7, .22, .34, .98, base=True)
    for i, m in enumerate(('SenalVerde', 'LenteApagada', 'LenteApagada')):
        tubo(m, (-.225, 0, 2.87 + i * .31), (-.245, 0, 2.87 + i * .31), .11, .11, 14)
        anillo_c = [(-.246, .11 * cos(j * pi / 7), 2.87 + i * .31 + .11 * sin(j * pi / 7)) for j in range(14)]
        for j in range(14):
            tri(m, (-.246, 0, 2.87 + i * .31), anillo_c[j], anillo_c[j - 1], (-1, 0, 0))


def paradero():
    grupo('Obj_Paradero')
    for s in (-1, 1):
        tubo('Metal', (s * 1.8, .6, 0), (s * 1.8, .6, 2.4), .05)
        tubo('Metal', (s * 1.8, -.5, 0), (s * 1.8, -.5, 2.4), .05)
    caja('MetalClaro', 0, 0, 2.4, 4.2, 1.7, .1, base=True)
    caja('Vidrio', 0, .6, .4, 3.4, .03, 1.7)
    caja('Madera', 0, .3, .45, 3.0, .4, .06, base=True)
    for s in (-1, 1):
        caja('Metal', s * 1.2, .3, 0, .08, .3, .45)
    caja('Azul', 2.4, -.5, 1.9, .5, .05, .55, base=True)
    tubo('Metal', (2.4, -.5, 0), (2.4, -.5, 1.95), .03)


def arbol(nombre, semilla, alto, copa, claro):
    """Árbol de copa irregular formado por tarjetas de hojas pequeñas."""
    grupo(nombre)
    r = random.Random(semilla)
    U = r.uniform
    ramas = []

    def rama(a, b, w, v):
        tubo('Corteza', a, b, w, v, 7 if w > .08 else 4)
    p = (0, 0, -.1)
    w = .24
    for i in range(4):
        q = (p[0] + U(-.18, .18), p[1] + U(-.18, .18), p[2] + alto * .17)
        rama(p, q, w, w * .84)
        p, w = q, w * .84
        if i > 0:
            ramas.append((p, w))
    puntas = []
    for i in range(11):
        base, bw = ramas[i % len(ramas)]
        a = i * 2.4 + U(-.3, .3)
        d = copa * U(.45, .8)
        m = (base[0] + d * .55 * cos(a), base[1] + d * .55 * sin(a), base[2] + U(.5, 1.3))
        rama(base, m, bw * .55, .055)
        for _ in range(3):
            b = a + U(-.8, .8)
            t = (m[0] + d * U(.3, .8) * cos(b), m[1] + d * U(.3, .8) * sin(b), m[2] + U(.3, 1.6))
            rama(m, t, .05, .015)
            puntas.append(t)
    for t in puntas:
        for _ in range(4):
            c = (t[0] + U(-.6, .6), t[1] + U(-.6, .6), t[2] + U(-.3, .7))
            for _ in range(105):
                a, e, d = U(0, 2 * pi), U(-1, 1), U(.25, .85)
                k = math.sqrt(1 - e * e)
                n = (k * cos(a), k * sin(a), e)
                x, y, z = (c[i] + n[i] * d * (.95, .95, .62)[i] for i in range(3))
                g = U(0, 2 * pi)
                l, an = U(.075, .135), U(.028, .05)
                dx, dy, dz = l * cos(g), l * sin(g), U(-.12, .06)
                ex, ey = -an * sin(g), an * cos(g)
                mat = 'HojaClara' if U(0, 1) < claro else 'Hoja'
                quad(mat, (x - dx, y - dy, z - dz), (x + ex, y + ey, z + .02), (x + dx, y + dy, z + dz),
                     (x - ex, y - ey, z + .02), (n[0], n[1], n[2] + .6))


def palmera(nombre, semilla, alto, frondas):
    grupo(nombre)
    r = random.Random(semilla)
    U = r.uniform
    perfil = [(.42, 0), (.34, .35)]
    n = int(alto / .32)
    for i in range(1, n):
        z = .35 + (alto - .35) * i / n
        perfil += [(.27 + (.05 if i % 2 else 0) + .08 * max(0, i / n - .85) * 6, z)]
    anillo('CortezaPalma', 0, 0, perfil + [(.12, alto + .25)], 10)
    for i in range(frondas):
        a = i * 2.39996 + U(-.1, .1)
        e = 1.15 - 1.75 * i / frondas
        L = U(2.5, 3.3)
        ant = None
        for j in range(9):
            t = j / 8
            d = L * t * cos(e * (1 - .3 * t))
            z = alto + .1 + L * t * sin(e) - 1.75 * t * t
            p = (d * cos(a), d * sin(a), z)
            if ant:
                tubo('HojaClara', ant, p, .028 * (1.1 - t), .024 * (1.1 - t), 3)
                for h in range(9):
                    f = h / 9
                    c = tuple(u + (v - u) * f for u, v in zip(ant, p))
                    lar = .62 * math.sin(pi * min(1, .16 + t * .86)) + .1
                    for s in (-1, 1):
                        b = a + s * 1.05
                        q = (c[0] + lar * cos(b), c[1] + lar * sin(b), c[2] - lar * .42)
                        ex, ey = .017 * cos(a), .017 * sin(a)
                        tri('HojaPalma', (c[0] - ex, c[1] - ey, c[2]), (c[0] + ex, c[1] + ey, c[2]), q, (0, 0, 1))
            ant = p


def arbusto():
    grupo('Obj_Arbusto')
    r = random.Random(7)
    U = r.uniform
    for _ in range(420):
        a, e = U(0, 2 * pi), U(0, 1)
        d = U(.5, 1)
        k = math.sqrt(1 - e * e)
        x, y, z = .62 * d * k * cos(a), .62 * d * k * sin(a), .08 + .62 * d * e
        g = U(0, 2 * pi)
        l = U(.05, .11)
        quad('HojaClara' if U(0, 1) < .35 else 'Hoja', (x - l * cos(g), y - l * sin(g), z - .03),
             (x + l * .5 * sin(g), y - l * .5 * cos(g), z), (x + l * cos(g), y + l * sin(g), z + .05),
             (x - l * .5 * sin(g), y + l * .5 * cos(g), z), (k * cos(a), k * sin(a), e + .4))


def arbol_lejano():
    """Copa liviana para calles y patios alejados del recorrido."""
    grupo('Obj_ArbolC')
    r = random.Random(17)
    U = r.uniform
    tubo('Corteza', (0, 0, -.2), (.08, .05, 1.9), .16, .11, 6)
    bolas = []
    for i in range(7):
        a = i * 2.4
        c = (1.15 * cos(a) * (i > 0), 1.15 * sin(a) * (i > 0), 3.3 + U(-.5, .9))
        tubo('Corteza', (.08, .05, 1.8), c, .07, .02, 4)
        bolas.append(c)
    for c in bolas:
        for _ in range(230):
            a, e, d = U(0, 2 * pi), U(-1, 1), U(.55, 1.05)
            k = math.sqrt(1 - e * e)
            n = (k * cos(a), k * sin(a), e)
            x, y, z = c[0] + n[0] * d * 1.25, c[1] + n[1] * d * 1.25, c[2] + n[2] * d * .95
            g, l, w = U(0, 2 * pi), U(.14, .24), U(.05, .09)
            dx, dy = l * cos(g), l * sin(g)
            quad('HojaClara' if U(0, 1) < .3 else 'Hoja', (x - dx, y - dy, z - .05), (x - w * sin(g), y + w * cos(g), z), (x + dx, y + dy, z + .03),
                 (x + w * sin(g), y - w * cos(g), z), (n[0], n[1], n[2] + .5))


def matorral():
    """Mata costera seca: ramas finas y hojas pajizas."""
    grupo('Obj_Matorral')
    r = random.Random(21)
    U = r.uniform
    for _ in range(95):
        a, i = U(0, 2 * pi), U(.15, 1.1)
        L = U(.35, .85)
        p, q = (U(-.12, .12), U(-.12, .12), -.05), None
        q = (p[0] + L * sin(i) * cos(a), p[1] + L * sin(i) * sin(a), L * cos(i))
        tubo('Corteza', p, q, .006, .002, 3)
        for _ in range(7):
            t = U(.35, 1)
            c = tuple(u + (v - u) * t for u, v in zip(p, q))
            g, l = U(0, 2 * pi), U(.03, .075)
            tri('HojaSeca' if U(0, 1) < .62 else 'HojaClara', c, (c[0] + l * cos(g), c[1] + l * sin(g), c[2] + l * .6),
                (c[0] + l * .5 * cos(g + .7), c[1] + l * .5 * sin(g + .7), c[2] + l), (cos(a), sin(a), .7))


def mata():
    """Mata de pasto de 45 briznas."""
    grupo('Obj_MataPasto')
    r = random.Random(3)
    U = r.uniform
    for i in range(45):
        x, y, a = U(-.22, .22), U(-.22, .22), U(0, 2 * pi)
        h, q, w = U(.05, .13), U(.02, .07), U(.0025, .005)
        ex, ey = -w * sin(a), w * cos(a)
        m = (x + q * .35 * cos(a), y + q * .35 * sin(a), h * .6)
        mat = 'HojaClara' if i % 3 == 0 else 'Hoja'
        quad(mat, (x - ex, y - ey, 0), (x + ex, y + ey, 0), (m[0] + ex, m[1] + ey, m[2]), (m[0] - ex, m[1] - ey, m[2]), (0, 0, 1))
        tri(mat, (m[0] - ex, m[1] - ey, m[2]), (m[0] + ex, m[1] + ey, m[2]), (x + q * cos(a), y + q * sin(a), h), (0, 0, 1))


def poste():
    """Poste de hormigón con crucetas y aisladores, como los del centro."""
    grupo('Obj_Poste')
    anillo('Hormigon', 0, 0, [(.17, -.2), (.1, 9.6)], 10)
    for z, l in ((9.2, 1.9), (8.4, 1.5)):
        caja('Madera', 0, 0, z, .11, l, .12, base=True)
        for y in (-l / 2 + .1, 0, l / 2 - .1):
            anillo('MarcoBlanco', 0, y, [(.04, z + .12), (.05, z + .2), (.025, z + .3)], 8)
    tubo('MetalClaro', (.12, .3, 7.3), (.12, .3, 8.2), .19, lados=12)


def todos():
    poste()
    mata()
    luminaria()
    escano()
    basurero()
    pedestal()
    busto()
    obelisco()
    semaforo()
    paradero()
    arbol('Obj_ArbolA', 11, 5.4, 3.3, .25)
    arbol('Obj_ArbolB', 29, 4.4, 2.6, .55)
    palmera('Obj_PalmaA', 3, 7.5, 34)
    palmera('Obj_PalmaB', 8, 4.8, 30)
    arbusto()
    arbol_lejano()
    matorral()


# ---------------------------------------------------------------- casco histórico
def farol():
    """Farol de la plaza: poste negro y linterna trapezoidal más ancha arriba."""
    grupo('Obj_Farol')
    anillo('Hormigon', 0, 0, [(.3, -.1), (.3, .1), (.22, .16)], 12)
    anillo('PlasticoNegro', 0, 0, [(.11, .1), (.11, .5), (.075, .58), (.06, 3.5), (.075, 3.52), (.075, 3.6), (.05, 3.64), (.05, 3.8)], 14)
    e = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    z0, z1, a, b = 3.98, 4.42, .13, .25
    for x, y in e:
        tubo('PlasticoNegro', (0, 0, 3.72), (x * a, y * a, z0), .016, lados=5)
        tubo('PlasticoNegro', (x * a, y * a, z0), (x * b, y * b, z1), .016, lados=5)
    for (x, y), (u, v) in zip(e, e[1:] + e[:1]):
        n = (x + u, y + v, -.3)
        quad('Lampara', (x * a, y * a, z0), (u * a, v * a, z0), (u * b * .97, v * b * .97, z1), (x * b * .97, y * b * .97, z1), n)
        tri('PlasticoNegro', (x * .3, y * .3, z1), (u * .3, v * .3, z1), (0, 0, z1 + .17), (x + u, y + v, 1))
        quad('PlasticoNegro', (x * .3, y * .3, z1 - .04), (u * .3, v * .3, z1 - .04), (u * .3, v * .3, z1), (x * .3, y * .3, z1), n)
    quad('PlasticoNegro', *[(x * .3, y * .3, z1 - .04) for x, y in e], (0, 0, -1))
    quad('PlasticoNegro', *[(x * a, y * a, z0) for x, y in e], (0, 0, -1))


def bolardo():
    grupo('Obj_Bolardo')
    anillo('HierroViejo', 0, 0, [(.17, -.1), (.17, .1), (.14, .14), (.115, .42), (.15, .46), (.15, .52), (.1, .56), (.085, .62), (.001, .68)], 14)


def domo():
    """Tope de media esfera de las calles peatonales."""
    grupo('Obj_Domo')
    anillo('HierroViejo', 0, 0, [(.21, -.05)] + [(.21 * cos(i * pi / 14), .02 + .16 * sin(i * pi / 14)) for i in range(7)] + [(.001, .18)], 18)


def agapanto():
    grupo('Obj_Agapanto')
    r = random.Random(12)
    for i in range(70):
        a, L = r.uniform(0, 2 * pi), r.uniform(.4, .75)
        w, ant = .016, (r.uniform(-.1, .1), r.uniform(-.1, .1), 0)
        o = ant
        for j in range(1, 6):
            t = j / 5
            p = (o[0] + L * t * cos(a) * .8, o[1] + L * t * sin(a) * .8, L * (1.5 * t - 1.25 * t * t))
            k = w * (1 - t * .8)
            quad('Hoja' if i % 3 else 'HojaClara', (ant[0] - w * sin(a), ant[1] + w * cos(a), ant[2]), (ant[0] + w * sin(a), ant[1] - w * cos(a), ant[2]),
                 (p[0] + k * sin(a), p[1] - k * cos(a), p[2]), (p[0] - k * sin(a), p[1] + k * cos(a), p[2]), (0, 0, 1))
            ant = p
    for i in range(5):
        a, h = i * 1.3, r.uniform(.7, .95)
        c = (.2 * cos(a), .2 * sin(a), h)
        tubo('Hoja', (0, 0, 0), c, .008, lados=4)
        for _ in range(26):
            g, e = r.uniform(0, 2 * pi), r.uniform(-.5, 1.4)
            q = (c[0] + .09 * cos(g) * cos(e), c[1] + .09 * sin(g) * cos(e), c[2] + .09 * sin(e))
            quad('FlorLila', (q[0] - .02, q[1], q[2]), (q[0], q[1] - .02, q[2] + .012), (q[0] + .02, q[1], q[2]), (q[0], q[1] + .02, q[2] - .012), (cos(g), sin(g), .6))


def jardinera():
    """Macetero de hormigón con flores, como los de los paseos peatonales."""
    grupo('Obj_Jardinera')
    caja('Hormigon', 0, 0, 0, 1.7, .72, .1)
    caja('PiedraIglesia', 0, 0, .1, 1.6, .62, .42)
    caja('Hormigon', 0, 0, .52, 1.7, .72, .08, base=True)
    r = random.Random(4)
    for i in range(520):
        x, y = r.uniform(-.76, .76), r.uniform(-.28, .28)
        z, g, l = .6 + r.uniform(0, .38) * (1 - (x / .9) ** 2), r.uniform(0, 2 * pi), r.uniform(.04, .08)
        m = ('FlorRoja' if x > .2 else 'FlorLila' if x < -.3 else 'FlorAmarilla') if i % 5 == 0 else ('Hoja', 'HojaClara')[i % 2]
        k = .5 if i % 5 == 0 else 1
        quad(m, (x - l * cos(g) * k, y - l * sin(g) * k, z), (x + l * .4 * sin(g), y - l * .4 * cos(g), z + .02), (x + l * cos(g) * k, y + l * sin(g) * k, z + .03), (x - l * .4 * sin(g), y + l * .4 * cos(g), z + .02),
             (cos(g) * .4, sin(g) * .4, 1))


def terraza():
    """Mesa de café con quitasol y cuatro sillas de madera."""
    grupo('Obj_Terraza')
    tubo('MetalClaro', (0, 0, 0), (0, 0, 2.7), .03)
    anillo('Hormigon', 0, 0, [(.28, 0), (.28, .08), (.06, .12)], 14)
    anillo('MaderaBarniz', 0, 0, [(.45, .72), (.45, .76)], 22)
    n = 8
    for i in range(n):
        a, b = i * 2 * pi / n, (i + 1) * 2 * pi / n
        p, q = (1.5 * cos(a), 1.5 * sin(a), 2.2), (1.5 * cos(b), 1.5 * sin(b), 2.2)
        tri('LonaCrema', p, q, (0, 0, 2.72), (0, 0, 1))
        tri('LonaCrema', p, q, (0, 0, 2.69), (0, 0, -1))
        for s in (1, -1):
            quad('LonaCrema', (*p[:2], 2.02), (*q[:2], 2.02), q, p, (s * (p[0] + q[0]), s * (p[1] + q[1]), 0))
        tubo('MetalClaro', (0, 0, 2.62), (p[0], p[1], 2.18), .01, lados=4)
    for i in range(4):
        g = i * pi / 2 + .4
        o = lambda f, l: (f * cos(g) - l * sin(g), f * sin(g) + l * cos(g))
        x, y = o(.85, 0)
        caja('MaderaBarniz', x, y, .44, .42, .42, .04, g, base=True)
        for f in (.67, 1.03):
            for l in (-.18, .18):
                caja('MaderaBarniz', *o(f, l), 0, .035, .035, .9 if f > 1 else .44, g)
        for z in (.6, .72, .84):
            caja('MaderaBarniz', *o(1.03, 0), z, .025, .36, .07, g, base=True)


def araucaria():
    """Araucaria excelsa: pisos horizontales de ramas en cono."""
    grupo('Obj_Araucaria')
    r = random.Random(2)
    U = r.uniform
    H = 17.0
    tubo('Corteza', (0, 0, -.2), (0, 0, H * .6), .3, .16, 12)
    tubo('Corteza', (0, 0, H * .6), (0, 0, H), .16, .03, 8)
    z = 2.6
    while z < H - .3:
        t = (z - 2.6) / (H - 2.6)
        L, n = 3.7 * (1 - t) ** .8 + .25, 7 if t < .8 else 5
        g0 = U(0, 6)
        for i in range(n):
            g = g0 + 2 * pi * i / n + U(-.12, .12)
            l = L * U(.85, 1.1)
            P = lambda s: (l * s * cos(g), l * s * sin(g), z - .28 * l * s * (1 - s) * 1.6 + .22 * l * s * s)
            for j in range(4):
                tubo('Corteza', P(j / 4), P((j + 1) / 4), .05 * (1 - j / 4) * (1 - t * .5) + .008, lados=4)
            m = int(l * 16)
            for j in range(m):
                s = .14 + .86 * j / m
                c = P(s)
                for k in (-1, 1):
                    a = g + k * U(.9, 1.25)
                    d = (.22 + .55 * sin(pi * min(1, s * .95)) * min(1, l / 2.4)) * U(.8, 1.1)
                    e = (c[0] + d * cos(a), c[1] + d * sin(a), c[2] + d * U(-.05, .25))
                    w = .055
                    quad('HojaPino', c, ((c[0] + e[0]) / 2 - w * sin(a), (c[1] + e[1]) / 2 + w * cos(a), (c[2] + e[2]) / 2 + .02), e,
                         ((c[0] + e[0]) / 2 + w * sin(a), (c[1] + e[1]) / 2 - w * cos(a), (c[2] + e[2]) / 2 - .02), (0, 0, 1))
                    h = (c[0] + d * .7 * cos(a), c[1] + d * .7 * sin(a), c[2] + d * .35)
                    quad('HojaPino', c, ((c[0] + h[0]) / 2, (c[1] + h[1]) / 2, (c[2] + h[2]) / 2 + w), h, ((c[0] + h[0]) / 2, (c[1] + h[1]) / 2, (c[2] + h[2]) / 2 - w), (cos(a + 1.5), sin(a + 1.5), .3))
        z += .62 - .25 * t


def arbol_grande():
    """Pimiento de la plaza: tronco grueso y retorcido, copa ancha y baja con hojas finas y ramillas colgantes."""
    grupo('Obj_ArbolG')
    r = random.Random(41)
    U = r.uniform

    def rama(a, b, w, v, n=5):
        ant = a
        d = (U(-.18, .18), U(-.18, .18))
        for i in range(1, n + 1):
            t = i / n
            p = tuple(a[k] + (b[k] - a[k]) * t + (d[k] * sin(pi * t) if k < 2 else .15 * sin(pi * t)) for k in range(3))
            tubo('Corteza', ant, p, w + (v - w) * (i - 1) / n, w + (v - w) * t, 9 if w > .1 else 5)
            ant = p
    anillo('Corteza', 0, 0, [(.62, -.2), (.46, .12), (.38, .5)], 14, tapa=False)
    rama((0, 0, .3), (.12, -.08, 2.1), .4, .32)
    puntas = []
    for i in range(6):
        a = i * 2 * pi / 6 + U(-.3, .3)
        l = U(1.7, 2.6)
        m = (.12 + l * cos(a), -.08 + l * sin(a), 2.1 + U(1.0, 1.9))
        rama((.12, -.08, 2.0), m, .2, .11)
        for j in range(3):
            b = a + (j - 1) * .75 + U(-.2, .2)
            q = (m[0] + U(1.1, 2.1) * cos(b), m[1] + U(1.1, 2.1) * sin(b), m[2] + U(.4, 1.5))
            rama(m, q, .09, .035, 4)
            puntas.append(q)
            for _ in range(2):
                g = b + U(-1, 1)
                e = (q[0] + U(.4, .9) * cos(g), q[1] + U(.4, .9) * sin(g), q[2] + U(-.1, .6))
                rama(q, e, .03, .01, 2)
                puntas.append(e)
    puntas += [(.12 + U(-1.6, 1.6), U(-1.6, 1.6), U(4.2, 5.4)) for _ in range(9)]
    for c in puntas:
        for _ in range(95):                 # ramillas caídas con hojuelas a ambos lados
            a, e, d = U(0, 2 * pi), U(-.5, 1), U(.35, 1.0)
            k = math.sqrt(1 - e * e)
            p = (c[0] + 1.05 * d * k * cos(a), c[1] + 1.05 * d * k * sin(a), c[2] + .6 * d * e)
            L, g = U(.25, .55), a + U(-.5, .5)
            f = (L * .45 * cos(g), L * .45 * sin(g), -L * .85)
            mat = 'HojaClara' if U(0, 1) < .4 else 'Hoja'
            for h in range(5):
                t = h / 5
                s = tuple(p[i] + f[i] * t for i in range(3))
                for z in (-1, 1):
                    w = U(.09, .15)
                    u = (s[0] - z * w * sin(g), s[1] + z * w * cos(g), s[2] - .05)
                    tri(mat, (s[0], s[1], s[2] + .028), (s[0], s[1], s[2] - .028), u, (k * cos(a), k * sin(a), e + .5))
                    tri(mat, (s[0] + .028 * cos(g), s[1] + .028 * sin(g), s[2]), (s[0] - .028 * cos(g), s[1] - .028 * sin(g), s[2]), u, (k * cos(a), k * sin(a), e + .6))


def centro():
    farol()
    bolardo()
    domo()
    agapanto()
    jardinera()
    terraza()
    araucaria()
    arbol_grande()
    palmera('Obj_PalmaAlta', 5, 13.0, 40)
