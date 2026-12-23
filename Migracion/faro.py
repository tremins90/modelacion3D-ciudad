"""Faro Monumental de La Serena, modelado a partir de fotografías de Wikimedia Commons.

Escala: el fuerte mide 17 x 17 m en OSM. Con esa medida la vista frontal da una
torre de 3,4 m de lado, un muro de 4,1 m y unos 25 m hasta la linterna.
"""
import math
from malla import anillo, caja, grupo, losa, quad, tri, tubo

CX, CY = 2327.8, 32.5
LADO = 17.0
PISO = 1.30


def vano(eje, signo, plano_, centro, h, ancho, alto, borde=.2, mat='Vidrio', dientes=True):
    """Vano en arco con marco de sillares rojos sobre un muro paralelo a los ejes."""
    def P(t, z, sal):
        d = plano_ + signo * sal
        return (d, centro + t, z) if eje == 'x' else (centro + t, d, z)
    n = (signo, 0, 0) if eje == 'x' else (0, signo, 0)
    r = ancho / 2
    recto = alto - r

    def arco(rad, i, m=10):
        a = math.pi * i / m
        return rad * math.cos(a), h + recto + rad * math.sin(a)
    # Hueco oscuro
    quad(mat, P(-r, h, .03), P(r, h, .03), P(r, h + recto, .03), P(-r, h + recto, .03), n)
    for i in range(10):
        a, b = arco(r, i), arco(r, i + 1)
        tri(mat, P(0, h + recto, .03), P(*a, .03), P(*b, .03), n)
    # Jambas dentadas
    filas = max(3, round(recto / .28))
    for s in (-1, 1):
        for i in range(filas):
            w = borde * (1.45 if dientes and i % 2 == 0 else 1.0)
            z0, z1 = h + recto * i / filas + .012, h + recto * (i + 1) / filas - .012
            a, b = s * r, s * (r + w)
            quad('FaroRojo', P(a, z0, .09), P(b, z0, .09), P(b, z1, .09), P(a, z1, .09), n)
            quad('FaroRojo', P(b, z0, 0), P(b, z0, .09), P(b, z1, .09), P(b, z1, 0),
                 (0, s, 0) if eje == 'x' else (s, 0, 0))
            quad('FaroRojo', P(a, z0, 0), P(a, z0, .09), P(a, z1, .09), P(a, z1, 0),
                 (0, -s, 0) if eje == 'x' else (-s, 0, 0))
    # Dovelas
    for i in range(10):
        w = borde * (1.45 if dientes and i % 2 == 0 else 1.05)
        a, b, c, d = arco(r, i), arco(r, i + 1), arco(r + w, i + 1), arco(r + w, i)
        quad('FaroRojo', P(*a, .09), P(*b, .09), P(*c, .09), P(*d, .09), n)
        quad('FaroRojo', P(*c, 0), P(*d, 0), P(*d, .09), P(*c, .09), (0, 0, 1))
    # Alféizar
    if h > PISO + .3:
        c = P(0, h - .13, .07)
        caja('FaroRojo', c[0], c[1], c[2], .18 if eje == 'x' else ancho + borde * 2.4,
             ancho + borde * 2.4 if eje == 'x' else .18, .13)


def almenas(cx, cy, lado, h, n, alto=.42, fondo=.32):
    """Coronamiento: cuerpo rojo y albardilla blanca en cada merlón."""
    paso = lado / n
    for s in (-1, 1):
        for i in range(n):
            t = -lado / 2 + paso * (i + .5)
            for x, y, ax, ay in ((cx + s * (lado - fondo) / 2, cy + t, fondo, paso * .72),
                                 (cx + t, cy + s * (lado - fondo) / 2, paso * .72, fondo)):
                caja('FaroRojo', x, y, h, ax, ay, alto - .1)
                caja('FaroBlanco', x, y, h + alto - .1, ax + .07, ay + .07, .1, base=True)


def garita(x, y):
    """Garita circular en voladizo con cúpula roja."""
    h = PISO + 2.35
    anillo('FaroPiedra', x, y, [(.05, h - .3), (.24, h - .22), (.2, h - .05), (.3, h), (.78, h + .5), (.86, h + .56),
                                (.86, h + .7), (.8, h + .74), (.8, h + 2.45)], 24, tapa=False)
    anillo('FaroRojo', x, y, [(.8, h + 2.42), (.99, h + 2.45), (.99, h + 2.56), (.9, h + 2.62), (.84, h + 2.8),
                              (.68, h + 3.02), (.42, h + 3.2), (.12, h + 3.28), (.1, h + 3.34)], 24, tapa=False)
    anillo('FaroRojo', x, y, [(.02, h + 3.32), (.13, h + 3.4), (.15, h + 3.48), (.11, h + 3.57), (.001, h + 3.62)],
           12, tapa=False)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        caja('Vidrio', x + .79 * math.cos(a), y + .79 * math.sin(a), h + 1.75, .06, .24, .36, a)


def fuerte():
    m = LADO / 2
    caja('FaroCrema', CX, CY, PISO, LADO, LADO, 2.75, tapa='Hormigon')
    caja('FaroRojo', CX, CY, PISO, LADO + .12, LADO + .12, .28, tapa='FaroRojo')
    # Franja roja y cornisa
    z = PISO + 2.75
    for s in (-1, 1):
        for x, y, ax, ay in ((CX + s * (m - .12), CY, .36, LADO + .12), (CX, CY + s * (m - .12), LADO + .12, .36)):
            caja('FaroRojo', x, y, z, ax, ay, 1.0)
            caja('FaroRojo', x + (s * .05 if ax < 1 else 0), y + (s * .05 if ay < 1 else 0), z - .16,
                 ax + .1, ay + .1, .16, base=True)
    # Juntas claras de los sillares de la franja
    for s in (-1, 1):
        for fila in range(1, 3):
            zz = z + fila * .34
            caja('FaroJunta', CX + s * (m + .062), CY, zz, .012, LADO, .018)
            caja('FaroJunta', CX, CY + s * (m + .062), zz, LADO, .012, .018)
        for fila in range(3):
            for i in range(17):
                t = -m + 1.0 * i + (.5 if fila % 2 else 0) + .3
                if t > m - .2:
                    continue
                caja('FaroJunta', CX + s * (m + .062), CY + t, z + fila * .34, .012, .018, .34)
                caja('FaroJunta', CX + t, CY + s * (m + .062), z + fila * .34, .018, .012, .34)
    almenas(CX, CY, LADO + .12, z + 1.0, 14)
    # Pilastras rojas de esquina bajo las garitas
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = CX + sx * m, CY + sy * m
            for i in range(6):
                w = .82 if i % 2 == 0 else .62
                caja('FaroRojo', x - sx * (w / 2 - .06), y - sy * (w / 2 - .06), PISO + i * .39, w, w, .37)
            garita(x + sx * .1, y + sy * .1)
    # Vanos: cinco por fachada, con la puerta en el centro del lado de la ciudad
    for t in (-6.2, -3.1, 0, 3.1, 6.2):
        for eje, s, d, c in (('x', -1, CX - m, CY), ('x', 1, CX + m, CY), ('y', -1, CY - m, CX), ('y', 1, CY + m, CX)):
            if t == 0 and (eje, s) != ('x', 1):
                vano(eje, s, d, c, PISO + .02, 1.35, 2.15, .3, 'Madera')
            else:
                vano(eje, s, d, c + t, PISO + .75, .62, 1.3, .2)


def torre():
    b, t = 1.74, 1.60
    z0, z1 = PISO + 2.5, 19.35

    def esquina(i, h):
        k = (h - z0) / (z1 - z0)
        r = b + (t - b) * k
        sx, sy = ((-1, -1), (1, -1), (1, 1), (-1, 1))[i % 4]
        return (CX + sx * r, CY + sy * r, h)
    for i in range(4):
        n = ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[i]
        quad('FaroCrema', esquina(i, z0), esquina(i + 1, z0), esquina(i + 1, z1), esquina(i, z1), n)
    # Vanos en las caras de la ciudad y del mar
    for z in (7.5, 10.5, 13.5, 16.5):
        r = b + (t - b) * (z - z0) / (z1 - z0)
        for s in (-1, 1):
            vano('x', s, CX + s * r, CY, z, .42, 1.0, .19)
    vano('x', -1, CX - b, CY, PISO + 3.8, .85, 1.75, .26, 'Madera')
    # Matacán: ménsulas y arquillos blancos bajo el balcón rojo
    zc = z1
    caja('FaroBlanco', CX, CY, zc - .12, 2 * t + .14, 2 * t + .14, .12, base=True)
    for s in (-1, 1):
        for i in range(5):
            q = -1.6 + i * .8
            for k, sal in enumerate((.1, .2, .32)):
                caja('FaroRojo', CX + s * (t + sal / 2), CY + q, zc + .1 + k * .26, sal, .26, .28, base=True)
                caja('FaroRojo', CX + q, CY + s * (t + sal / 2), zc + .1 + k * .26, .26, sal, .28, base=True)
    caja('FaroRojo', CX, CY, zc + .86, 4.0, 4.0, 1.0, tapa='Hormigon', base=True)
    for s in (-1, 1):
        for fila in range(1, 3):
            caja('FaroJunta', CX + s * 2.004, CY, zc + .86 + fila * .33, .012, 4, .018)
            caja('FaroJunta', CX, CY + s * 2.004, zc + .86 + fila * .33, 4, .012, .018)
        for fila in range(3):
            for i in range(5):
                q = -1.7 + i * .8 + (.4 if fila % 2 else 0)
                if q < 1.95:
                    caja('FaroJunta', CX + s * 2.004, CY + q, zc + .86 + fila * .33, .012, .018, .33)
                    caja('FaroJunta', CX + q, CY + s * 2.004, zc + .86 + fila * .33, .018, .012, .33)
    almenas(CX, CY, 4.0, zc + 1.86, 5, .45, .26)
    # Linterna octogonal
    z = zc + 1.86
    f = math.pi / 8
    anillo('FaroBlanco', CX, CY, [(1.15, z), (1.15, z + .55), (1.22, z + .55), (1.22, z + .63)], 8, f)
    anillo('VidrioLinterna', CX, CY, [(1.04, z + .63), (1.04, z + 2.3)], 8, f, False)
    for i in range(8):
        a = f + i * math.pi / 4
        p = (CX + 1.07 * math.cos(a), CY + 1.07 * math.sin(a))
        tubo('MetalClaro', (*p, z + .6), (*p, z + 2.35), .05)
        q = (CX + 1.07 * math.cos(a + math.pi / 4), CY + 1.07 * math.sin(a + math.pi / 4))
        for h in (1.2, 1.75):
            tubo('MetalClaro', (*p, z + h), (*q, z + h), .022, lados=5)
    anillo('CobreOscuro', CX, CY, [(1.28, z + 2.3), (1.28, z + 2.42), (1.1, z + 2.55), (.72, z + 2.86), (.3, z + 3.05),
                                   (.17, z + 3.1), (.17, z + 3.3), (.24, z + 3.34), (.05, z + 3.5)], 8, f, False)
    anillo('Lampara', CX, CY, [(.05, z + .8), (.34, z + .95), (.42, z + 1.4), (.34, z + 1.85), (.05, z + 2.0)], 12,
           tapa=False)
    tubo('Metal', (CX, CY, z + 3.45), (CX, CY, z + 4.7), .025)
    tubo('Metal', (CX, CY - .42, z + 4.15), (CX, CY + .42, z + 4.15), .02)
    tubo('Metal', (CX - .3, CY, z + 3.95), (CX + .3, CY, z + 3.95), .02)
    tubo('Metal', (CX + 1.6, CY + 1.6, z), (CX + 1.6, CY + 1.6, z + 5), .035, .015)


def escalinata(x_frente):
    """Escalera ancha y rampas hacia la ciudad."""
    n = 8
    huella, alto = .36, PISO / 8
    for i in range(n):
        x = x_frente - huella * (n - i)
        for j, (a, b) in enumerate(((-5.2, 5.2),)):
            caja('FaroPeldano', x + huella / 2 + (n - i - 1) * huella / 2, CY, i * alto,
                 huella * (n - i), b - a, alto + .001)
    for s in (-1, 1):
        y = CY + s * 5.45
        caja('FaroBlanco', x_frente - n * huella / 2, y, 0, n * huella + .5, .42, PISO + .32)
        caja('FaroRojo', x_frente - n * huella / 2, y, PISO + .32, n * huella + .6, .5, .1, base=True)
        # Rampa lateral con baranda
        a, b = CY + s * 5.7, CY + s * 15.8
        x0, x1 = x_frente - 1.7, x_frente - .05
        quad('Hormigon', (x0, a, PISO), (x1, a, PISO), (x1, b, .06), (x0, b, .06), (0, 0, 1))
        quad('FaroBlanco', (x0, a, 0), (x0, b, 0), (x0, b, .06), (x0, a, PISO), (-1, 0, 0))
        for h in (.5, .95):
            tubo('MetalClaro', (x0 + .08, a, PISO + h), (x0 + .08, b, .06 + h), .028)
        for i in range(8):
            t = i / 7
            y = a + (b - a) * t
            z = PISO + (.06 - PISO) * t
            tubo('MetalClaro', (x0 + .08, y, z), (x0 + .08, y, z + .95), .026)


def canon(x, y, h, yaw):
    c, s = math.cos(yaw), math.sin(yaw)

    def p(d, z):
        return (x + c * d, y + s * d, h + z)
    tubo('HierroViejo', p(-1.1, .72), p(-.4, .78), .2, .19, 12)
    tubo('HierroViejo', p(-.4, .78), p(1.45, .95), .19, .12, 12)
    tubo('HierroViejo', p(1.45, .95), p(1.6, .965), .16, .15, 12)
    caja('Hormigon', x, y, h, 1.3, .7, .56, yaw)


def explanada(pol):
    """Plataforma con la planta exacta de OSM. El antepecho se abre en la escalinata."""
    losa('FaroPiso', pol, PISO, None)
    for a, b in zip(pol, pol[1:] + pol[:1]):
        L = math.dist(a, b)
        n = (b[1] - a[1], a[0] - b[0], 0)
        quad('FaroPiedra', (*a, -1.6), (*b, -1.6), (*b, PISO), (*a, PISO), n)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if m[0] < 2311.5 and abs(m[1] - CY) < 17.2:
            continue
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        alto = .95 if L < 1.8 else .62
        ux, uy = n[0] / L, n[1] / L
        caja('FaroPiedra', m[0] - ux * .2, m[1] - uy * .2, PISO, L + .12, .42, alto, ang)
        caja('FaroRojo', m[0] - ux * .2, m[1] - uy * .2, PISO + alto, L + .16, .5, .1, ang, base=True)


def construir(pol_explanada):
    grupo('Faro')
    explanada(pol_explanada)
    fuerte()
    torre()
    # La planta de OSM tiene un descanso que sobresale: las gradas nacen desde su borde
    escalinata(min(q[0] for q in pol_explanada if abs(q[1] - CY) < 6) + .02)
    canon(2346.6, 32.9, PISO + .02, 0)
    canon(2344.0, 21.0, PISO, -.2)
    canon(2344.0, 45.0, PISO, .2)
