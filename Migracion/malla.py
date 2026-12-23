"""Utilidades de malla para el tramo Aguirre-Faro.

Coordenadas en metros: x al oeste, y al norte, h hacia arriba. Al exportar a glTF
se escribe (x, h, y) y Unreal lo importa como X=oeste, Y=norte, Z=arriba en cm.
Las UV van en metros; el tamaño de cada textura lo decide su material en Unreal.
"""
import json
import math
import struct
from collections import defaultdict

mallas = defaultdict(lambda: defaultdict(list))
_grupo = ['Base']


_nivel = [0.0]      # número: altura fija que se suma; None: cada vértice sigue el relieve
_rel = {}


def grupo(nombre):
    _grupo[0] = nombre


def nivel(v):
    """Cambia el modo de altura y devuelve el anterior."""
    ant, _nivel[0] = _nivel[0], v
    return ant


def relieve(d):
    _rel.update(d, nx=len(d['h'][0]), ny=len(d['h']))


def alt(x, y):
    """Altura del terreno (bilineal); fuera de la malla repite el borde."""
    if not _rel:
        return 0.0
    u = min(max((x - _rel['x0']) / _rel['paso'], 0), _rel['nx'] - 1.0001)
    v = min(max((y - _rel['y0']) / _rel['paso'], 0), _rel['ny'] - 1.0001)
    i, j = int(u), int(v)
    u, v = u - i, v - j
    a, b = _rel['h'][j], _rel['h'][j + 1]
    h = (a[i] * (1 - u) + a[i + 1] * u) * (1 - v) + (b[i] * (1 - u) + b[i + 1] * u) * v
    if -60 < x < 55 and -66 < y < 58:       # empalme suave con el cruce modelado a mano, que está a cota 0
        d = max(-45 - x, x - 39, -50 - y, y - 43)
        h -= .07 * max(0, min(1, 1 - d / 9))
    return h


def tri(mat, a, b, c, hacia=None):
    """Añade un triángulo. `hacia` es la dirección exterior aproximada."""
    u = [q - p for p, q in zip(a, b)]
    v = [q - p for p, q in zip(a, c)]
    # Producto vectorial en (x, y, h); el cambio de ejes invierte la orientación.
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    largo = math.sqrt(sum(k * k for k in n))
    if largo < 1e-7:
        return
    n = tuple(k / largo for k in n)
    if hacia is not None and sum(p * q for p, q in zip(n, hacia)) < 0:
        b, c = c, b
        n = tuple(-k for k in n)
    k = _nivel[0]
    if k is None:
        a, b, c = ((q[0], q[1], q[2] + alt(q[0], q[1])) for q in (a, b, c))
    elif k:
        a, b, c = ((q[0], q[1], q[2] + k) for q in (a, b, c))
    mallas[_grupo[0]][mat].append((a, b, c, n))


def faldon(mat, a, b, c, d, hacia=(0, 0, 1)):
    """Cuadrilátero de techo: a-b es el alero y la textura corre pendiente arriba. c puede ser igual a d."""
    L = math.dist(a, b) or 1
    u = tuple((q - p) / L for p, q in zip(a, b))

    def uv(p):
        v = tuple(q - k for k, q in zip(a, p))
        t = sum(i * j for i, j in zip(v, u))
        return (t, math.sqrt(max(0, sum(i * i for i in v) - t * t)))
    for t in ((a, b, c), (a, c, d)):
        n0 = len(mallas[_grupo[0]][mat])
        tri(mat, *t, hacia=hacia)
        if len(mallas[_grupo[0]][mat]) > n0:
            p, q, r, n = mallas[_grupo[0]][mat][-1]
            k = [uv(i) for i in t]
            if (q[0], q[1]) != (t[1][0], t[1][1]):
                k = [k[0], k[2], k[1]]
            mallas[_grupo[0]][mat][-1] = (p, q, r, n, (n, n, n), k)


def quad_uv(mat, P, k, hacia=(0, 0, 1)):
    """Cuadrilátero con UV propias (k: una por vértice)."""
    for i in ((0, 1, 2), (0, 2, 3)):
        L = mallas[_grupo[0]][mat]
        n0 = len(L)
        tri(mat, *[P[j] for j in i], hacia=hacia)
        if len(L) > n0:
            p, q, r, n = L[-1][:4]
            t = [k[j] for j in i]
            if tuple(q[:2]) != tuple(P[i[1]][:2]):
                t = [t[0], t[2], t[1]]
            L[-1] = (p, q, r, n, (n, n, n), t)


def tri_suave(mat, a, b, c):
    """Triángulo con normal por vértice: cada uno es ((x, y, h), (nx, ny, nh))."""
    p, q, r = a[0], b[0], c[0]
    u, v = [j - i for i, j in zip(p, q)], [j - i for i, j in zip(p, r)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    largo = math.sqrt(sum(k * k for k in n))
    if largo < 1e-9:
        return
    n = tuple(k / largo for k in n)
    if sum(n[i] * (a[1][i] + b[1][i] + c[1][i]) for i in range(3)) < 0:
        b, c, n = c, b, tuple(-k for k in n)
    p, q, r = a[0], b[0], c[0]
    k = _nivel[0]
    if k is None:
        p, q, r = ((i[0], i[1], i[2] + alt(i[0], i[1])) for i in (p, q, r))
    elif k:
        p, q, r = ((i[0], i[1], i[2] + k) for i in (p, q, r))
    mallas[_grupo[0]][mat].append((p, q, r, n, (a[1], b[1], c[1])))


def torno(mat, centro, eje, perfil, lados=24, suave=True):
    """Revolución suave en torno a un eje cualquiera. perfil: [(radio, avance)]."""
    L = math.sqrt(sum(k * k for k in eje))
    w = tuple(k / L for k in eje)
    u = (w[1], -w[0], 0) if math.hypot(w[0], w[1]) > .1 else (1, 0, 0)
    m = math.sqrt(sum(k * k for k in u))
    u = tuple(k / m for k in u)
    v = (w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0])
    ns = []
    for i in range(len(perfil)):
        a, b = perfil[max(0, i - 1)], perfil[min(len(perfil) - 1, i + 1)]
        ns.append((b[1] - a[1], a[0] - b[0]))

    def P(k, i, n):
        t = 2 * math.pi * i / lados
        c, s = math.cos(t), math.sin(t)
        r, h = perfil[k]
        m = math.hypot(*n) or 1
        d = tuple(u[j] * c + v[j] * s for j in range(3))
        return (tuple(centro[j] + d[j] * r + w[j] * h for j in range(3)), tuple(d[j] * n[0] / m + w[j] * n[1] / m for j in range(3)))
    for k in range(len(perfil) - 1):
        plana = (perfil[k + 1][1] - perfil[k][1], perfil[k][0] - perfil[k + 1][0])
        n0, n1 = (ns[k], ns[k + 1]) if suave else (plana, plana)
        for i in range(lados):
            a, b, c, d = P(k, i, n0), P(k, i + 1, n0), P(k + 1, i + 1, n1), P(k + 1, i, n1)
            tri_suave(mat, a, b, c)
            tri_suave(mat, a, c, d)


def quad(mat, a, b, c, d, hacia=None):
    tri(mat, a, b, c, hacia)
    tri(mat, a, c, d, hacia)


def plano(mat, x0, x1, y0, y1, h):
    quad(mat, (x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h), (0, 0, 1))


def caja(mat, x, y, h, ax, ay, alto, giro=0.0, tapa=None, base=False):
    """Caja centrada en (x, y) apoyada en h. Giro en radianes."""
    c, s = math.cos(giro), math.sin(giro)

    def p(i, j, k):
        return (x + i * c - j * s, y + i * s + j * c, h + k)
    X, Y = ax / 2, ay / 2
    e = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    quad(tapa or mat, *[p(i, j, alto) for i, j in e], hacia=(0, 0, 1))
    if base:
        quad(mat, *[p(i, j, 0) for i, j in e], hacia=(0, 0, -1))
    for k in range(4):
        (i, j), (m, n) = e[k], e[(k + 1) % 4]
        f = ((i + m) / 2, (j + n) / 2)
        quad(mat, p(i, j, 0), p(m, n, 0), p(m, n, alto), p(i, j, alto),
             (f[0] * c - f[1] * s, f[0] * s + f[1] * c, 0))


def anillo(mat, x, y, perfil, lados=16, fase=0.0, tapa=True):
    """Sólido de revolución a partir de [(radio, altura), ...]."""
    def p(r, h, i):
        t = fase + 2 * math.pi * i / lados
        return (x + r * math.cos(t), y + r * math.sin(t), h)
    for (r0, h0), (r1, h1) in zip(perfil, perfil[1:]):
        for i in range(lados):
            t = fase + 2 * math.pi * (i + .5) / lados
            dr, dh = r1 - r0, h1 - h0
            n = (math.cos(t) * dh, math.sin(t) * dh, -dr)
            quad(mat, p(r0, h0, i), p(r0, h0, i + 1), p(r1, h1, i + 1), p(r1, h1, i), n)
    if tapa and perfil[-1][0] > 1e-3:
        r, h = perfil[-1]
        for i in range(lados):
            tri(mat, (x, y, h), p(r, h, i), p(r, h, i + 1), (0, 0, 1))


def tubo(mat, a, b, r, r2=None, lados=8):
    r2 = r if r2 is None else r2
    d = [q - p for p, q in zip(a, b)]
    L = math.sqrt(sum(k * k for k in d))
    if L < 1e-6:
        return
    d = [k / L for k in d]
    u = (d[1], -d[0], 0) if math.hypot(d[0], d[1]) > 1e-4 else (1, 0, 0)
    m = math.hypot(*u)
    u = tuple(k / m for k in u)
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])

    def p(c, rad, i):
        t = 2 * math.pi * i / lados
        return tuple(c[k] + rad * (u[k] * math.cos(t) + v[k] * math.sin(t)) for k in range(3))
    for i in range(lados):
        t = 2 * math.pi * (i + .5) / lados
        n = tuple(u[k] * math.cos(t) + v[k] * math.sin(t) for k in range(3))
        quad(mat, p(a, r, i), p(a, r, i + 1), p(b, r2, i + 1), p(b, r2, i), n)


def area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def limpiar(p, tol=.05):
    """Quita el cierre, los puntos repetidos y los alineados. Devuelve sentido antihorario."""
    p = [tuple(q) for q in p]
    if len(p) > 1 and math.dist(p[0], p[-1]) < .01:
        p.pop()
    q = [a for i, a in enumerate(p) if math.dist(a, p[i - 1]) > .02]
    cambio = True
    while cambio and len(q) > 3:
        cambio = False
        for i in range(len(q)):
            a, b, c = q[i - 1], q[i], q[(i + 1) % len(q)]
            L = math.dist(a, c)
            if L < .01 or abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / L < tol:
                q.pop(i)
                cambio = True
                break
    return q if area(q) > 0 else q[::-1]


def triangular(p):
    """Recorte de orejas sobre un polígono simple antihorario."""
    p = list(p)
    idx = list(range(len(p)))
    out = []

    def cruz(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    guarda = 0
    while len(idx) > 3 and guarda < 4000:
        guarda += 1
        for k in range(len(idx)):
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = p[i], p[j], p[l]
            if cruz(a, b, c) <= 1e-9:
                continue
            if any(cruz(a, b, p[m]) >= -1e-9 and cruz(b, c, p[m]) >= -1e-9 and cruz(c, a, p[m]) >= -1e-9
                   for m in idx if m not in (i, j, l)):
                continue
            out.append((a, b, c))
            idx.pop(k)
            break
        else:
            break
    if len(idx) == 3:
        out.append(tuple(p[i] for i in idx))
    return out


def losa(mat, pol, h, canto=None, h0=0.0):
    """Polígono horizontal a la altura h, con canto vertical opcional hasta h0."""
    pol = limpiar(pol)
    if len(pol) < 3:
        return
    for a, b, c in triangular(pol):
        tri(mat, (*a, h), (*b, h), (*c, h), (0, 0, 1))
    if canto:
        for a, b in zip(pol, pol[1:] + pol[:1]):
            quad(canto, (*a, h0), (*b, h0), (*b, h), (*a, h), (b[1] - a[1], a[0] - b[0], 0))


def losa_fina(mat, pol, h, paso=16.0):
    """Losa partida en triángulos chicos para que siga el relieve."""
    pol = limpiar(pol)
    if len(pol) < 3:
        return
    pila = triangular(pol)
    while pila:
        t = pila.pop()
        k = max(range(3), key=lambda i: math.dist(t[i], t[(i + 1) % 3]))
        a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
        if math.dist(a, b) > paso:
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            pila += [(a, m, c), (m, b, c)]
        else:
            tri(mat, (*a, h), (*b, h), (*c, h), (0, 0, 1))


def cinta(mat, linea, ancho, h, canto=None, h0=0.0, desfase=0.0):
    """Banda de ancho constante a lo largo de una polilínea, con ingletes."""
    p = [linea[0]]
    for q in linea[1:]:
        if math.dist(p[-1], q) > .05:
            p.append(q)
    if len(p) < 2:
        return
    izq, der = [], []
    for i, q in enumerate(p):
        dirs = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < len(p):
                L = math.dist(p[a], p[b])
                dirs.append(((p[b][0] - p[a][0]) / L, (p[b][1] - p[a][1]) / L))
        n = [-sum(d[1] for d in dirs) / len(dirs), sum(d[0] for d in dirs) / len(dirs)]
        m = math.hypot(*n) or 1
        n = [k / m for k in n]
        esc = min(2.0, 1 / max(.3, -n[0] * dirs[0][1] + n[1] * dirs[0][0]))
        for lado, s in ((izq, 1), (der, -1)):
            o = desfase + s * ancho / 2
            lado.append((q[0] + n[0] * o * esc, q[1] + n[1] * o * esc))
    for i in range(len(p) - 1):
        quad(mat, (*izq[i], h), (*der[i], h), (*der[i + 1], h), (*izq[i + 1], h), (0, 0, 1))
        if canto:
            d = (p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1])
            for lado, s in ((izq, 1), (der, -1)):
                quad(canto, (*lado[i], h0), (*lado[i + 1], h0), (*lado[i + 1], h), (*lado[i], h),
                     (-d[1] * s, d[0] * s, 0))


def dentro(p, pol):
    x, y = p
    r = False
    for (a, b), (c, d) in zip(pol, pol[1:] + pol[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            r = not r
    return r


def exportar(carpeta, prefijo='SM_AF_', credito=''):
    """Un GLB por grupo, con una sección por material. Devuelve el recuento de triángulos."""
    total = {}
    for nombre, mats in mallas.items():
        buf = bytearray()
        vistas, acc, prims, materiales = [], [], [], []

        def atributo(v, dim):
            datos = struct.pack('<%df' % (len(v) * dim), *(k for q in v for k in q))
            vistas.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(datos)))
            buf.extend(datos)
            acc.append(dict(bufferView=len(vistas) - 1, componentType=5126, count=len(v), type='VEC%d' % dim,
                            min=[min(k) for k in zip(*v)], max=[max(k) for k in zip(*v)]))
            return len(acc) - 1
        n = 0
        for mat, tris in sorted(mats.items()):
            if not tris:
                continue
            pos, nor, uv = [], [], []
            for t in tris:
                a, b, c, N = t[:4]
                S = t[4] if len(t) > 4 else (N, N, N)
                eje = max(range(3), key=lambda k: abs(N[k]))
                # El intercambio de ejes invierte el giro, por eso el orden a, c, b.
                if len(t) > 5:
                    uv.extend((t[5][0], t[5][2], t[5][1]))
                for q, M in ((a, S[0]), (c, S[2]), (b, S[1])):
                    pos.append((q[0], q[2], q[1]))
                    nor.append((M[0], M[2], M[1]))
                    if len(t) > 5:
                        continue
                    if eje == 2:
                        uv.append((q[0], q[1]))
                    elif eje == 0:
                        uv.append((q[1], -q[2]))
                    else:
                        uv.append((q[0], -q[2]))
            prims.append(dict(attributes=dict(POSITION=atributo(pos, 3), NORMAL=atributo(nor, 3),
                                              TEXCOORD_0=atributo(uv, 2)), material=len(materiales)))
            materiales.append(dict(name=mat, pbrMetallicRoughness=dict(roughnessFactor=.8, metallicFactor=0)))
            n += len(tris)
        if not n:
            continue
        nom = prefijo + nombre
        js = json.dumps(dict(asset=dict(version='2.0', generator='La Serena', copyright=credito), scene=0,
                             scenes=[dict(nodes=[0])], nodes=[dict(name=nom, mesh=0)],
                             meshes=[dict(name=nom, primitives=prims)], materials=materiales,
                             buffers=[dict(byteLength=len(buf))], bufferViews=vistas, accessors=acc)).encode()
        js += b' ' * (-len(js) % 4)
        (carpeta / (nom + '.glb')).write_bytes(
            struct.pack('<4sIII4s', b'glTF', 2, 28 + len(js) + len(buf), len(js), b'JSON') + js
            + struct.pack('<I4s', len(buf), b'BIN\0') + buf)
        total[nombre] = n
    return total
