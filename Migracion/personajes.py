"""Convierte los maniquíes de Epic en el protagonista y en tres zombis.

Lee SourceArt/Personajes/SKM_*_Simple.glb (exportados desde Unreal) y conserva huesos y pesos,
de modo que todas las animaciones del maniquí siguen sirviendo. Ejes glTF: x lateral, y arriba, z al frente.
"""
import json
import math
import random
import struct
from collections import defaultdict
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / 'MyProject/SourceArt/Personajes'
sin, cos, pi, exp = math.sin, math.cos, math.pi, math.exp


def leer(f):
    b = (DIR / f).read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    j, d = json.loads(b[20:20 + n]), b[28 + n:]

    def acc(i):
        a = j['accessors'][i]
        v = j['bufferViews'][a['bufferView']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        t, w = {5126: ('f', 4), 5123: ('H', 2), 5125: ('I', 4), 5121: ('B', 1)}[a['componentType']]
        s = v.get('byteStride', c * w)
        r = [struct.unpack_from('<%d%s' % (c, t), d, o + k * s) for k in range(a['count'])]
        if a.get('normalized'):
            q = {'B': 255, 'H': 65535}[t]
            r = [tuple(x / q for x in e) for e in r]
        return [e[0] for e in r] if c == 1 else r
    return j, acc


def ruido(p, f, s=0.0):
    x, y, z = (k * f + s for k in p)
    return (sin(x * 1.7 + 1.3 * sin(y * 1.1)) + sin(y * 1.9 + 1.1 * sin(z * 1.3 + s)) + sin(z * 1.6 + 1.4 * sin(x * .9))) / 3


def suave(x, a, b):
    t = max(0., min(1., (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Cuerpo:
    def __init__(s, archivo):
        s.j, acc = leer(archivo)
        s.huesos = [s.j['nodes'][k].get('name') for k in s.j['skins'][0]['joints']]
        s.ibm = acc(s.j['skins'][0]['inverseBindMatrices'])
        s.pos_h = {}
        for n, m in zip(s.huesos, s.ibm):
            r = [m[0:3], m[4:7], m[8:11]]
            t = m[12:15]
            s.pos_h[n] = tuple(-sum(r[i][k] * t[k] for k in range(3)) for i in range(3))
        s.pos, s.uv, s.pesos, s.tri, s.dom = [], [], [], [], []
        for p in s.j['meshes'][0]['primitives']:
            a, base = p['attributes'], len(s.pos)
            s.pos += acc(a['POSITION'])
            s.uv += acc(a['TEXCOORD_0'])
            for j0, j1, w0, w1 in zip(acc(a['JOINTS_0']), acc(a['JOINTS_1']), acc(a['WEIGHTS_0']), acc(a['WEIGHTS_1'])):
                s.pesos.append((j0 + j1, w0 + w1))
                k = max(range(8), key=lambda i: (w0 + w1)[i])
                s.dom.append(s.huesos[(j0 + j1)[k]])
            q = acc(p['indices'])
            s.tri += [tuple(base + k for k in q[i:i + 3]) for i in range(0, len(q), 3)]
        # Soldar por posición para tener normales continuas
        ids = {}
        s.sold = [ids.setdefault(tuple(round(k, 4) for k in p), len(ids)) for p in s.pos]
        s.nor = s.normales(s.pos, s.tri, s.sold, len(ids))
        s.salida = defaultdict(list)

    @staticmethod
    def normales(pos, tris, sold, n):
        ac = [[0., 0., 0.] for _ in range(n)]
        for a, b, c in tris:
            A, B, C = pos[a], pos[b], pos[c]
            u = [B[i] - A[i] for i in range(3)]
            v = [C[i] - A[i] for i in range(3)]
            m = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            for k in (a, b, c):
                q = ac[sold[k]]
                for i in range(3):
                    q[i] += m[i]
        r = []
        for q in ac:
            L = math.sqrt(sum(k * k for k in q)) or 1
            r.append(tuple(k / L for k in q))
        return [r[k] for k in sold]

    def vestir(s, clasificar, grosor):
        """clasificar(centro, hueso) -> material o None. grosor(material, p, hueso) -> metros."""
        mats = []
        for t in s.tri:
            c = tuple(sum(s.pos[k][i] for k in t) / 3 for i in range(3))
            mats.append(clasificar(c, s.dom[t[0]]))
        cache, idx, pos, uv, pes, sold, tri = {}, {}, [], [], [], [], defaultdict(list)
        lados = {}
        for t, m in zip(s.tri, mats):
            if m is None:
                continue
            q = []
            for k in t:
                if (k, m) not in idx:
                    e = cache.get((s.sold[k], m))
                    if e is None:
                        e = cache[(s.sold[k], m)] = grosor(m, s.pos[k], s.dom[k])
                    idx[(k, m)] = len(pos)
                    pos.append(tuple(s.pos[k][i] + s.nor[k][i] * e for i in range(3)))
                    uv.append(s.uv[k])
                    pes.append(s.pesos[k])
                    sold.append((s.sold[k], m))
                q.append(idx[(k, m)])
            tri[m].append(tuple(q))
            for i in range(3):
                a, b = t[i], t[(i + 1) % 3]
                lados.setdefault((s.sold[a], s.sold[b]), (m, q[i], q[(i + 1) % 3]))
        # Cerrar el escalón entre prendas de distinto grosor
        for (a, b), (m, i, k) in list(lados.items()):
            o = lados.get((b, a))
            if o and o[0] < m:
                tri[m] += [(k, i, o[1]), (o[1], i, o[2])]
        u = {}
        sid = [u.setdefault(k, len(u)) for k in sold]
        nor = s.normales(pos, [t for L in tri.values() for t in L], sid, len(u))
        for m, L in tri.items():
            for t in L:
                s.salida[m].append(tuple((pos[k], nor[k], uv[k], pes[k]) for k in t))

    # ---------------------------------------------- ropa: superficie continua alrededor del cuerpo
    def prenda(s, eje, filtro, nu, nv, grosor, material, corte=None, mancha=None, rmin=.02, frente=(0, 0, 1)):
        """Tubo que envuelve los vértices filtrados. eje: polilínea; grosor(u, v, p) en metros;
        material: nombre. corte y mancha(u, v, p): campos; donde son > 0 se rasga la tela o pasa a TelaSangre.
        u en metros a lo largo del eje, v en 0..1 alrededor."""
        cr = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
        dt = lambda a, b: sum(x * y for x, y in zip(a, b))

        def un(a):
            L = math.sqrt(dt(a, a)) or 1
            return tuple(k / L for k in a)
        seg, L = [], 0.
        for A, B in zip(eje, eje[1:]):
            d = tuple(b - a for a, b in zip(A, B))
            n = math.sqrt(dt(d, d))
            seg.append((A, un(d), n, L))
            L += n

        def marco(t):
            b = un(tuple(f - t[i] * dt(frente, t) for i, f in enumerate(frente)))
            return cr(t, b), b
        R = [[0.] * nv for _ in range(nu + 1)]
        W = [[defaultdict(float) for _ in range(nv)] for _ in range(nu + 1)]
        mar = [marco(g[1]) for g in seg]
        for p, h, w in zip(s.pos, s.dom, s.pesos):
            if not filtro(p, h):
                continue
            mejor = None
            for (A, t, n, l0), (a, b) in zip(seg, mar):
                q = tuple(x - y for x, y in zip(p, A))
                k = dt(q, t)
                if -.02 < k < n + .02:
                    x, z = dt(q, a), dt(q, b)
                    r = math.hypot(x, z)
                    if mejor is None or r < mejor[0]:
                        mejor = (r, l0 + k, math.atan2(x, z) / (2 * pi) % 1)
            if not mejor:
                continue
            i, j = round(max(0, min(1, mejor[1] / L)) * nu), int(mejor[2] * nv) % nv
            R[i][j] = max(R[i][j], mejor[0])
            for k, x in zip(*w):
                if x > .01:
                    W[i][j][k] += x
        for i in range(nu + 1):
            for j in range(nv):
                t = sum(W[i][j].values())
                W[i][j] = {k: x / t for k, x in W[i][j].items()} if t else None
        hay = [[x > 0 for x in f] for f in R]
        for paso in range(26):
            R2, W2 = [f[:] for f in R], [f[:] for f in W]
            for i in range(nu + 1):
                for j in range(nv):
                    ve = [(a, b % nv) for a, b in ((i, j - 1), (i, j + 1), (i - 1, j), (i + 1, j)) if 0 <= a <= nu]
                    ve = [q for q in ve if R[q[0]][q[1]] > 0]
                    if not ve or (hay[i][j] and paso < 14 and paso % 5):
                        continue
                    if hay[i][j]:
                        m = sum(R[a][b] for a, b in ve) / len(ve)
                        R2[i][j] = max(R[i][j] * .5 + m * .5, m * .97)
                        ve = ve + [(i, j)] * 2
                    else:
                        R2[i][j] = sum(R[a][b] for a, b in ve) / len(ve)
                    q = defaultdict(float)
                    for a, b in ve:
                        for k, x in W[a][b].items():
                            q[k] += x / len(ve)
                    W2[i][j] = q
            R, W = R2, W2
        P, Pe = [], []
        for i in range(nu + 1):
            d = i / nu * L
            g = next((k for k in range(len(seg)) if d <= seg[k][3] + seg[k][2] + 1e-6), len(seg) - 1)
            A, t, n, l0 = seg[g]
            c = tuple(A[k] + t[k] * (d - l0) for k in range(3))
            a, b = mar[g]
            f, fp = [], []
            for j in range(nv):
                an = 2 * pi * (j + .5) / nv
                p0 = tuple(c[k] + (a[k] * sin(an) + b[k] * cos(an)) * R[i][j] for k in range(3))
                r = max(rmin, R[i][j] + grosor(d, (j + .5) / nv, p0))
                f.append((tuple(c[k] + (a[k] * sin(an) + b[k] * cos(an)) * r for k in range(3)), ((j + .5) / nv * 2 * pi * .13, d)))
                m = sorted((W[i][j] or {0: 1.}).items(), key=lambda k: -k[1])[:8]
                e = sum(k[1] for k in m)
                m = [(k, x / e) for k, x in m] + [(0, 0.)] * (8 - len(m))
                fp.append((tuple(k for k, _ in m), tuple(x for _, x in m)))
            P.append(f)
            Pe.append(fp)
        ix = lambda q: q[0] * nv + q[1]
        T = []
        for i in range(nu):
            for j in range(nv):
                k = (j + 1) % nv
                T += [((i, j), (i, k), (i + 1, k)), ((i, j), (i + 1, k), (i + 1, j))]
        nor = s.normales([p[0] for f in P for p in f], [tuple(ix(q) for q in t) for t in T], list(range((nu + 1) * nv)), (nu + 1) * nv)
        campo = lambda f: {(i, j): f(i / nu * L, (j + .5) / nv, P[i][j][0]) for i in range(nu + 1) for j in range(nv)} if f else None
        fc, fm = campo(corte), campo(mancha)
        V = {(i, j): (P[i][j][0], nor[ix((i, j))], P[i][j][1], Pe[i][j], fc[(i, j)] if fc else -1, fm[(i, j)] if fm else -1)
             for i in range(nu + 1) for j in range(nv)}

        def mezcla(a, b, k):
            if a[0] > b[0]:
                a, b = b, a
            t = a[k] / (a[k] - b[k])
            i = lambda x, y: tuple(p + (q - p) * t for p, q in zip(x, y))
            return (i(a[0], b[0]), un(i(a[1], b[1])), i(a[2], b[2]), a[3] if t < .5 else b[3],
                    a[4] + (b[4] - a[4]) * t, a[5] + (b[5] - a[5]) * t)

        def parte(pol, k, signo):
            r = []
            for a, b in zip(pol, pol[1:] + pol[:1]):
                if a[k] * signo > 0:
                    r.append(a)
                if a[k] * b[k] < 0:
                    r.append(mezcla(a, b, k))
            return r
        for t in T:
            pol = [V[q] for q in t]
            if fc:
                pol = parte(pol, 4, -1)
            for m, q in ((material, parte(pol, 5, -1) if fm else pol), ('TelaSangre', parte(pol, 5, 1) if fm else [])):
                for k in range(1, len(q) - 1):
                    s.salida[m].append(tuple(x[:4] for x in (q[0], q[k], q[k + 1])))
        return L

    def puntos(s):
        h = s.pos_h
        cx = (0, 0, h['spine_01'][2] + .01)
        return h, cx

    def torso(s, y0, y1, grosor, material, corte=None, mancha=None, nu=74, nv=84):
        z = s.pos_h['spine_01'][2] + .005
        return s.prenda([(0, y0, z), (0, y1, z)],
                        lambda p, h: any(k in h for k in ('spine', 'clavicle', 'pelvis', 'neck', 'thigh')) and (abs(p[0]) < .215),
                        nu, nv, grosor, material, corte, mancha)

    def manga(s, l, fin, grosor, material, corte=None, mancha=None, nu=64, nv=36):
        h = s.pos_h
        A, B, C = h['upperarm_' + l], h['lowerarm_' + l], h['hand_' + l]
        d = [B[i] - A[i] for i in range(3)]
        A = tuple(A[i] - d[i] * .13 for i in range(3))
        C = tuple(B[i] + (C[i] - B[i]) * fin for i in range(3))
        return s.prenda([A, B, C], lambda p, k: k.endswith('_' + l) and 'arm' in k, nu, nv, grosor, material, corte, mancha)

    def pernera(s, l, y1, grosor, material, corte=None, mancha=None, nu=70, nv=44):
        h = s.pos_h
        A, B, C = h['thigh_' + l], h['calf_' + l], h['foot_' + l]
        t = (B[1] - y1) / (B[1] - C[1])
        C = tuple(B[i] + (C[i] - B[i]) * t for i in range(3))
        A = (A[0] * .95, A[1] - .01, A[2])
        return s.prenda([A, B, C], lambda p, k: (p[0] > .002) == (A[0] > 0) and ('thigh' in k or 'calf' in k or 'pelvis' in k),
                        nu, nv, grosor, material, corte, mancha)

    # ---------------------------------------------- piezas rígidas
    def pieza(s, mat, tris, hueso, suaviza=True):
        h = s.huesos.index(hueso)
        pes = ((h, 0, 0, 0, 0, 0, 0, 0), (1., 0., 0., 0., 0., 0., 0., 0.))
        P = [p for t in tris for p in t]
        ids = {}
        sold = [ids.setdefault(tuple(round(k, 4) for k in p), len(ids)) if suaviza else i for i, p in enumerate(P)]
        T = [(i, i + 1, i + 2) for i in range(0, len(P), 3)]
        nor = s.normales(P, T, sold, len(P))
        for t in T:
            s.salida[mat].append(tuple((P[k], nor[k], (P[k][0] + P[k][2], P[k][1]), pes) for k in t))

    def rejilla(s, mat, f, n, m, hueso, cierra=True):
        """Superficie f(i, j) con i en 0..n (vertical) y j en 0..m (alrededor)."""
        P = [[f(i / n, j / m) for j in range(m + 1)] for i in range(n + 1)]
        T = []
        for i in range(n):
            for j in range(m):
                a, b, c, d = P[i][j], P[i][j + 1], P[i + 1][j + 1], P[i + 1][j]
                T += [(a, b, c), (a, c, d)]
        s.pieza(mat, T, hueso)

    def bloque(s, mat, c, t, hueso, r=.25, giro=0.):
        """Caja redondeada (superelipsoide) de medidas t."""
        def f(u, v):
            a, b = -pi / 2 + pi * u, 2 * pi * v

            def e(x):
                return math.copysign(abs(x) ** r, x)
            x, y, z = t[0] / 2 * e(cos(a)) * e(sin(b)), t[1] / 2 * e(sin(a)), t[2] / 2 * e(cos(a)) * e(cos(b))
            return (c[0] + x * cos(giro) + z * sin(giro), c[1] + y, c[2] - x * sin(giro) + z * cos(giro))
        s.rejilla(mat, f, 14, 24, hueso)

    def contorno(s, y, excluye=('arm', 'hand', 'clav', 'index', 'middle', 'ring', 'pinky', 'thumb')):
        """Radio máximo del cuerpo por ángulo a una altura, para cinturones y correas."""
        R = [0.] * 48
        cz = s.pos_h['spine_01'][2] + .01
        for p, d in zip(s.pos, s.dom):
            if abs(p[1] - y) < .02 and not any(e in d for e in excluye):
                k = int((math.atan2(p[0], p[2] - cz) / (2 * pi) % 1) * 48)
                R[k] = max(R[k], math.hypot(p[0], p[2] - cz))
        for k in range(48):
            if R[k] == 0:
                R[k] = max(R[k - 1], R[(k + 1) % 48], .1)
        return [(R[k - 1] + R[k] * 2 + R[(k + 1) % 48]) / 4 for k in range(48)], cz

    def cinturon(s, mat, y, alto, extra, hueso):
        R, cz = s.contorno(y)

        def f(u, v):
            k = (v * 48) % 48
            i = int(k)
            r = R[i] + (R[(i + 1) % 48] - R[i]) * (k - i) + extra
            q = ((0, 0), (0, 1), (1, 1), (1, 0))[min(3, int(u * 3 + .01))]
            return (sin(2 * pi * v) * (r + (.009 if q[1] else -.01)), y + alto * (q[0] - .5),
                    cz + cos(2 * pi * v) * (r + (.009 if q[1] else -.01)))
        s.rejilla(mat, f, 3, 48, hueso)

    # ---------------------------------------------- cabeza
    def cabeza(s, piel, zombi=0., semilla=0, ancho=1.0):
        h = s.pos_h['head']
        C = (0, h[1] + .085, h[2] + .026)
        s.C = C
        r = random.Random(semilla)
        asim = r.uniform(-.006, .006) * zombi

        def radio(x, y, z):
            """Desplazamiento del rostro en función de la dirección unitaria."""
            k = 0.
            if z > 0:
                g = lambda cx, cy, sx, sy: exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
                k += .024 * g(0, -.13, .085, .15) + .012 * g(0, -.23, .13, .07)          # nariz
                k -= (.011 + .012 * zombi) * (g(-.34, .06, .17, .1) + g(.34, .06, .17, .1))   # cuencas
                k += .007 * g(0, .21, .5, .07)                                        # cejas
                k += .006 * (g(-.5, -.16, .18, .13) + g(.5, -.16, .18, .13)) * (1 - 2.2 * zombi)  # pómulos
                k += .006 * g(0, -.44, .2, .045) + .005 * g(0, -.55, .18, .045)          # labios
                k -= (.006 + .03 * zombi) * g(asim * 8, -.5, .2, .035 + .055 * zombi)      # boca
                k += .011 * g(0, -.76, .22, .1)                                        # mentón
            return k + zombi * .0028 * ruido((x, y, z), 9, semilla)

        def f(u, v):
            a, b = -pi / 2 + pi * u, 2 * pi * v
            x, y, z = cos(a) * sin(b), sin(a), cos(a) * cos(b)
            man = 1 - .3 * suave(-y, .15, 1.0)
            k = radio(x, y, z)
            q = [x * (.076 * ancho * man + k), y * .113 + (k * y), z * ((.097 if z < 0 else .088) * (1 - .12 * suave(-y, .3, 1)) + k)]
            if y < -.2 and z < 0:
                q[2] *= 1 - .35 * suave(-y, .2, .9)
            return (C[0] + q[0], C[1] + q[1], C[2] + q[2])
        s.f_cab = f
        s.rejilla(piel, f, 60, 72, 'head')
        # Orejas
        for l in (-1, 1):
            s.bloque(piel, (l * .078 * ancho, C[1] - .012, C[2] - .008), (.018, .06, .036), 'head', .7, l * .35)
        # Ojos
        for l in (-1, 1):
            c = (l * .0305, C[1] + .008, C[2] + .0685 - .006 * zombi)
            s.bloque('OjoZombi' if zombi else 'OjoBlanco', c, (.027, .024, .024), 'head', 1.)
            s.bloque('Pupila', (c[0], c[1], c[2] + .0085), (.011, .011, .0085), 'head', 1.)
        if zombi:
            s.bloque('Boca', (asim * .7, C[1] - .0565, C[2] + .057), (.046, .034, .03), 'head', .8)
            for i in range(6):
                for q in (-1, 1):
                    if r.random() < .8:
                        s.bloque('Diente', (asim * .7 - .0165 + i * .0066, C[1] - .0565 + q * .0125,
                                            C[2] + .0735 - abs(i - 2.5) * .0016), (.0058, .011, .005), 'head', .5)
        # Cuello
        n = s.pos_h['neck_01']

        def g(u, v):
            t = 2 * pi * v
            R = .058 + .012 * (1 - u) ** 2
            return (R * sin(t), n[1] - .03 + (C[1] - .05 - n[1] + .03) * u, n[2] - .004 + (C[2] - .012 - n[2]) * u + R * cos(t))
        s.rejilla(piel, g, 8, 28, 'neck_02')

    def casquete(s, mat, y0, extra, borde=None, mechones=0., semilla=1):
        """Pelo o gorro: porción superior de la cabeza con holgura."""
        C = s.C

        def f(u, v):
            t = 2 * pi * v
            z = cos(t)
            corte = y0 + (borde(z, sin(t)) if borde else 0)
            a = corte + (pi / 2 - corte) * u
            x, y, w = cos(a) * sin(t), sin(a), cos(a) * cos(t)
            e = extra * (.35 if u < .02 else 1) + mechones * ruido((x, y, w), 14, semilla)
            return (C[0] + x * (.076 + e), C[1] + y * (.113 + e), C[2] + w * ((.097 if w < 0 else .088) + e))
        s.rejilla(mat, f, 26, 64, 'head')

    def guardar(s, nombre):
        buf, vistas, acc, prim = bytearray(), [], [], []

        def at(v, t, c, tipo):
            n = len(v[0]) if tipo != 'SCALAR' else 1
            pl = [k for q in v for k in q] if n > 1 else v
            d = struct.pack('<%d%s' % (len(pl), t), *pl)
            vistas.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(d)))
            buf.extend(d + bytes(-len(d) % 4))
            a = dict(bufferView=len(vistas) - 1, componentType=c, count=len(v), type=tipo)
            if tipo == 'VEC3':
                a.update(min=[min(k) for k in zip(*v)], max=[max(k) for k in zip(*v)])
            acc.append(a)
            return len(acc) - 1
        mats, n = [], 0
        for m, T in sorted(s.salida.items()):
            ids, V, I = {}, [], []
            for t in T:
                for v in t:
                    k = (tuple(round(q, 5) for q in v[0]), tuple(round(q, 2) for q in v[1]), v[2])
                    if k not in ids:
                        ids[k] = len(V)
                        V.append(v)
                    I.append(ids[k])
            prim.append(dict(material=len(mats), indices=at(I, 'I', 5125, 'SCALAR'), attributes=dict(
                POSITION=at([v[0] for v in V], 'f', 5126, 'VEC3'), NORMAL=at([v[1] for v in V], 'f', 5126, 'VEC3'),
                TEXCOORD_0=at([v[2] for v in V], 'f', 5126, 'VEC2'),
                JOINTS_0=at([v[3][0][:4] for v in V], 'H', 5123, 'VEC4'), JOINTS_1=at([v[3][0][4:] for v in V], 'H', 5123, 'VEC4'),
                WEIGHTS_0=at([v[3][1][:4] for v in V], 'f', 5126, 'VEC4'), WEIGHTS_1=at([v[3][1][4:] for v in V], 'f', 5126, 'VEC4'))))
            mats.append(dict(name=m, doubleSided=True))
            n += len(T)
        ib = at(s.ibm, 'f', 5126, 'MAT4')
        j = dict(asset=dict(version='2.0', generator='La Serena'), scene=0, scenes=s.j['scenes'], nodes=s.j['nodes'],
                 meshes=[dict(name=nombre, primitives=prim)], materials=mats, accessors=acc, bufferViews=vistas,
                 buffers=[dict(byteLength=len(buf))], skins=[dict(s.j['skins'][0], inverseBindMatrices=ib)])
        js = json.dumps(j).encode()
        js += b' ' * (-len(js) % 4)
        (DIR / (nombre + '.glb')).write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(js) + len(buf), len(js), b'JSON')
                                             + js + struct.pack('<I4s', len(buf), b'BIN\0') + buf)
        print(nombre, n, 'triángulos', [m['name'] for m in mats])


def zona(h):
    for k in ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb'):
        if k in h:
            return 'mano'
    for k, v in dict(foot='pie', ball='pie', calf='pierna', thigh='pierna', pelvis='pierna', spine='torso', clavicle='torso',
                     upperarm='brazo', lowerarm='antebrazo', neck='cuello', head='cabeza').items():
        if k in h:
            return v
    return 'torso'


def pliegues(p, s=0.):
    return ruido((p[0] * 1.3, p[1] * 2.3, p[2]), 17, s) * .6 + ruido(p, 38, s + 2) * .25


def arrugas(u, v, s, juntas=(), a=.005):
    """Pliegues suaves más acumulación de tela en codos, rodillas y puños."""
    x, y = cos(2 * pi * v), sin(2 * pi * v)
    k = a * (.7 * ruido((x * .55, u * 5, y * .55), 3.1, s) + .35 * ruido((x, u * 9, y), 4.3, s + 3))
    for j, an, am in juntas:
        g = exp(-((u - j) / an) ** 2)
        k += am * g * (.55 + .45 * sin(u * 165 + 2.2 * sin(2 * pi * v + s) + 1.5 * x))
    return k


def protagonista():
    c = Cuerpo('SKM_Manny_Simple.glb')
    H = c.pos_h
    cin = H['pelvis'][1] + .035
    cuello = H['neck_01'][1]
    mu = {l: H['hand_' + l] for l in 'lr'}

    def clas(p, h):
        z = zona(h)
        if z == 'mano':
            return 'Guante' if math.dist(p, mu['l' if p[0] > 0 else 'r']) < .085 else 'PielHeroe'
        if z == 'pie' or (z == 'pierna' and p[1] < .27):
            return 'Bota'
        return None
    c.vestir(clas, lambda m, p, h: {'Bota': .011, 'Guante': .004}.get(m, .001))
    # Camisa bajo el chaleco, mangas arremangadas, chaleco y jeans
    c.torso(cin - .05, cuello + .012, lambda u, v, p: .012 + arrugas(u, v, 1, a=.004), 'Chaqueta')
    alto = cuello - .035 - (cin + .03)
    c.torso(cin + .03, cuello - .035, lambda u, v, p: .026 + arrugas(u, v, 2, a=.0025) - .012 * suave(u, alto - .05, alto) + .003 * (abs((u * 14) % 1 - .5) < .06),
            'Chaleco')
    for l, s0 in (('l', 4), ('r', 9)):
        ua = math.dist(H['upperarm_' + l], H['lowerarm_' + l]) * 1.13
        la = math.dist(H['lowerarm_' + l], H['hand_' + l]) * .5
        c.manga(l, .5, lambda u, v, p: .012 + arrugas(u, v, s0, ((ua, .06, .008),)) + .009 * (u > ua + la - .05) - .05 * suave(.045 - u, 0, .045),
                'Chaqueta')
        an = H['calf_' + l][1]
        lt = math.dist(H['thigh_' + l], H['calf_' + l])
        c.pernera(l, .215, lambda u, v, p: .011 + .012 * suave(u, lt, lt + .2) + arrugas(u, v, s0 + 1, ((lt + .02, .07, .006), (lt + .21, .05, .009))),
                  'Jean')
        c.manga(l, .97, lambda u, v, p: -.002, 'PielHeroe', lambda u, v, p: ua + la - .03 - u)
    c.torso(H['thigh_l'][1] - .085, cin + .02, lambda u, v, p: .013 + arrugas(u, v, 6, a=.003), 'Jean', nu=24)
    c.cabeza('PielHeroe')
    c.casquete('PeloOscuro', -.42, .006, lambda z, x: .95 * suave(z, -.1, .75), .002)
    # Jockey con visera
    c.casquete('Jockey', .24, .012, lambda z, x: -.05 * z)
    C = c.C

    def visera(u, v):
        a = (v - .5) * 2.1
        r = .1 + .068 * u * (1 - .25 * abs(v - .5) * 2)
        return (r * sin(a) * .88, C[1] + .034 - .02 * u - .035 * abs(sin(a)) ** 2, C[2] + r * cos(a))
    c.rejilla('Jockey', visera, 6, 20, 'head')
    # Barba corta y lentes de sol
    base = c.f_cab

    def barba(u, v):
        p = base(.04 + .31 * u - .0 * v, (v - .5) * .56)
        d = [p[i] - C[i] for i in range(3)]
        k = 1 + .035 * min(1, 4 * u * (1.02 - u) * 2) * (1 if u < .97 else 0)
        return tuple(C[i] + d[i] * k for i in range(3))
    c.rejilla('PeloOscuro', barba, 14, 30, 'head')
    for l in (-1, 1):
        c.bloque('Lente', (l * .032, C[1] + .006, C[2] + .0865), (.05, .034, .012), 'head', .55, l * .22)
        c.bloque('Metal', (l * .074, C[1] + .012, C[2] + .035), (.005, .007, .11), 'head', .4)
    c.bloque('Metal', (0, C[1] + .012, C[2] + .094), (.02, .005, .006), 'head', .5)
    # Mochila, bolsillos del chaleco, cinturón, pistolera y rodilleras
    e4 = c.pos_h['spine_04']
    esp = min(p[2] for p, d in zip(c.pos, c.dom) if 'spine' in d and abs(p[1] - e4[1]) < .06 and abs(p[0]) < .05)
    c.bloque('Mochila', (0, e4[1] + .0, esp - .085), (.29, .43, .17), 'spine_04', .38)
    c.bloque('MochilaOscura', (0, e4[1] - .08, esp - .175), (.21, .2, .07), 'spine_04', .4)
    c.bloque('MochilaOscura', (0, e4[1] + .185, esp - .075), (.3, .085, .175), 'spine_04', .5)
    c.bloque('Manta', (0, e4[1] + .255, esp - .075), (.34, .1, .1), 'spine_04', .75)
    for l in (-1, 1):
        c.bloque('MochilaOscura', (l * .165, e4[1] - .06, esp - .08), (.06, .2, .11), 'spine_04', .45)
        c.bloque('Metal', (l * .1, e4[1] - .08, esp - .213), (.022, .03, .008), 'spine_04', .3)
    frente = max(p[2] for p, d in zip(c.pos, c.dom) if 'spine' in d and abs(p[1] - e4[1] + .12) < .03 and abs(p[0]) < .1)
    for i in range(3):
        c.bloque('MochilaOscura', (-.09 + i * .09, e4[1] - .13, frente + .048), (.075, .12, .05), 'spine_03', .35,
                 (-.09 + i * .09) * 2)
        c.bloque('Metal', (-.09 + i * .09, e4[1] - .095, frente + .077), (.016, .016, .006), 'spine_03', .4, (-.09 + i * .09) * 2)
    c.cinturon('Cuero', cin + .012, .046, .02, 'pelvis')
    R, cz = c.contorno(cin)
    c.bloque('Metal', (0, cin + .012, cz + R[0] + .033), (.055, .042, .012), 'pelvis', .3)
    m = c.pos_h['thigh_r']
    c.bloque('Cuero', (-.195 if m[0] < 0 else .195, .8, m[2] + .0), (.055, .2, .1), 'thigh_r', .4)
    for l in 'lr':
        k = c.pos_h['calf_' + l]
        c.bloque('Goma', (k[0], k[1] + .01, k[2] + .06), (.105, .15, .06), 'calf_' + l, .55)
    # Cuello de la chaqueta
    n = c.pos_h['neck_01']

    def cue(u, v):
        t = 2 * pi * v
        R = .083 - .006 * u + .004 * sin(5 * t)
        return (R * sin(t) * 1.08, n[1] - .035 + .062 * u - .03 * max(0, cos(t)) ** 3, n[2] + .002 + R * cos(t))
    c.rejilla('Chaqueta', cue, 4, 36, 'neck_01')
    c.guardar('SK_LS_Cazador')


def zombi(nombre, archivo, tela, pantalon, semilla, corbata=False, vestido=False, pelo='PeloOscuro', largo=False):
    c = Cuerpo(archivo)
    H = c.pos_h
    cin = H['pelvis'][1] + .02
    r = random.Random(semilla)
    roto = r.choice((-1, 1))
    cuello = H['neck_01'][1]

    def clas(p, h):
        z = zona(h)
        if z in ('cabeza', 'cuello'):
            return None
        if z == 'pie' and p[0] * roto <= 0:
            return 'Zapato'
        sangre = ruido(p, 11, semilla + 5) + .5 * ruido(p, 47, semilla)
        return 'Sangre' if sangre > (.15 if z == 'mano' else .62) else 'PielZombi'

    def gros(m, p, h):
        if m == 'Zapato':
            return .01
        return -.005 + .0025 * ruido(p, 45, semilla)
    c.vestir(clas, gros)

    def rotura(p, limite=.8):
        return ruido(p, 19, semilla) + .5 * ruido(p, 53, semilla + 1) - limite

    def mancha(u, v, p):
        return (ruido(p, 12, semilla + 5) + .5 * ruido(p, 41, semilla)
                + 1.5 * exp(-((p[1] - 1.4) / .15) ** 2) * exp(-(p[0] / .12) ** 2) * (p[2] > 0)) - .95
    # Torso, con el borde inferior rasgado por fuera del pantalón
    bajo = cin - (.02 if vestido else .085)
    c.torso(bajo, cuello + .01, lambda u, v, p: .016 + .01 * suave(.12 - u, 0, .12) + arrugas(u, v, semilla, a=.007),
            tela, lambda u, v, p: max(rotura(p), -1 if vestido else (.03 + .028 * ruido((cos(2 * pi * v) * 2, sin(2 * pi * v) * 2, u), 3, semilla) - u) * 25), mancha)
    for l in 'lr':
        lado = 1 if H['hand_' + l][0] > 0 else -1
        ua = math.dist(H['upperarm_' + l], H['lowerarm_' + l]) * 1.13
        corto = tela == 'TelaVerde' or vestido
        largo_m = (ua * .62 if corto else ua * .8) if lado == roto else (ua * .7 if corto else ua + .17)
        c.manga(l, .97, lambda u, v, p: .014 + (.012 * suave(u, ua * .3, ua * .7) if corto else 0) + arrugas(u, v, semilla + lado, ((ua, .05, .007),), .006) - .05 * suave(.045 - u, 0, .045),
                tela, lambda u, v, p: max(rotura(p), (u - largo_m - .035 * ruido((cos(2 * pi * v), sin(2 * pi * v), 0), 4, semilla)) * 25), mancha)
        if not vestido:
            lt = math.dist(H['thigh_' + l], H['calf_' + l])
            y1 = H['calf_' + l][1] + .02 if lado == roto else .1
            fin_p = lt - .06 if lado == roto else lt + .37
            c.pernera(l, .075, lambda u, v, p: .013 + .016 * suave(u, lt * .5, lt + .25) + arrugas(u, v, semilla + 4 + lado, ((lt, .06, .007), (lt + .32, .06, .008)), .006),
                      pantalon, lambda u, v, p: max(rotura(p, .95), (u - fin_p - .05 * ruido((cos(2 * pi * v), sin(2 * pi * v), 0), 4, semilla)) * 25))
    if vestido:
        y1, z = H['calf_l'][1] - .06, H['pelvis'][2]
        L = cin - y1
        c.prenda([(0, cin + .015, z), (0, y1, z)], lambda p, k: any(q in k for q in ('pelvis', 'thigh', 'calf', 'spine')), 44, 96,
                 lambda u, v, p: .016 + .075 * suave(u, .1, L) + (.004 + .02 * suave(u, .08, L)) * sin(2 * pi * v * 13 + sin(2 * pi * v * 3)) + arrugas(u, v, semilla, a=.004),
                 tela, lambda u, v, p: max(rotura(p), (u - L + .06 - .06 * ruido((cos(2 * pi * v) * 2, sin(2 * pi * v) * 2, 0), 4, semilla)) * 25), mancha)
        c.cinturon('Cuero', cin + .015, .03, .026, 'pelvis')
    else:
        c.torso(H['thigh_l'][1] - .085, cin + .02, lambda u, v, p: .013 + arrugas(u, v, 6, a=.003), pantalon, nu=24)
    c.cabeza('PielZombi', 1., semilla, .97)
    C = c.C
    c.casquete(pelo, -.25, .006, lambda z, x: 1.0 * suave(z, -.1, .8) + .35 * ruido((x, z, 0), 5, semilla), .011, semilla)
    if largo:
        def mech(u, v):
            t = pi * (.42 + 1.16 * v)
            R = .092 + .012 * u + .01 * ruido((v * 9, u, 0), 3, semilla)
            return (R * sin(t), C[1] + .05 - .3 * u - .06 * u * ruido((v * 14, 0, 0), 4, semilla), C[2] - .004 + R * cos(t) * 1.05)
        c.rejilla(pelo, mech, 12, 44, 'head')
    # Herida en el cráneo y sangre en el mentón
    base = c.f_cab

    def herida(u, v):
        a = 2 * pi * v
        q = base(.76 + .085 * u * sin(a) * (1 + .2 * sin(5 * a)), .1 * roto + .075 * u * cos(a) * (1 + .25 * sin(3 * a)))
        return tuple(C[i] + (q[i] - C[i]) * (1.012 + .05 * u * (1 - u)) for i in range(3))
    c.rejilla('Sangre', herida, 5, 26, 'head')

    def baba(u, v):
        q = base(.05 + .23 * u, (v - .5) * (.2 + .05 * sin(u * 9)))
        return tuple(C[i] + (q[i] - C[i]) * 1.014 for i in range(3))
    c.rejilla('Sangre', baba, 10, 14, 'head')
    if corbata:
        y0 = 1.07
        c.torso(y0, cuello - .01, lambda u, v, p: .031 + arrugas(u, v, semilla, a=.007), 'Corbata',
                lambda u, v, p: max(abs(p[0] - .012 * sin(u * 9)) - (.045 - .05 * suave(u, .04, .42) + .022 * suave(u, .4, .43)) + .06 * suave(.05 - u, 0, .05),
                                    -p[2]) * 25, nu=60, nv=240)
    c.guardar(nombre)


def civil(nombre, archivo, semilla, mujer=False, corto=False):
    """Peatón: camisa o polera, jeans y zapatos. Los colores se cambian por actor en ue_3_nivel.py."""
    c = Cuerpo(archivo)
    H = c.pos_h
    cin, cuello = H['pelvis'][1] + .02, H['neck_01'][1]

    def clas(p, h):
        z = zona(h)
        return None if z in ('cabeza', 'cuello') else 'Zapato' if z == 'pie' else 'TelaCamisa' if z in ('torso', 'brazo') else 'Jean' if z == 'pierna' else 'PielHeroe'
    c.vestir(clas, lambda m, p, h: .01 if m == 'Zapato' else .001)
    c.torso(cin - .1, cuello + .01, lambda u, v, p: .02 + .012 * suave(.14 - u, 0, .14) + arrugas(u, v, semilla, a=.005), 'TelaCamisa')
    for l in 'lr':
        ua = math.dist(H['upperarm_' + l], H['lowerarm_' + l]) * 1.13
        la = math.dist(H['lowerarm_' + l], H['hand_' + l])
        fin = ua * .6 if corto else ua + la - .05
        c.manga(l, .5 if corto else .93, lambda u, v, p: .014 + (.012 * suave(u, ua * .25, ua * .6) if corto else 0) + arrugas(u, v, semilla + 2, ((ua, .05, .006),), .005) - .05 * suave(.045 - u, 0, .045),
                'TelaCamisa', lambda u, v, p: (u - fin) * 25)
        lt = math.dist(H['thigh_' + l], H['calf_' + l])
        c.pernera(l, .075, lambda u, v, p: .012 + .012 * suave(u, lt * .5, lt + .25) + arrugas(u, v, semilla + 4, ((lt, .06, .006), (lt + .32, .06, .008)), .005), 'Jean')
    c.torso(H['thigh_l'][1] - .085, cin + .02, lambda u, v, p: .013 + arrugas(u, v, 6, a=.003), 'Jean', nu=24)
    c.cabeza('PielHeroe')
    C = c.C
    c.casquete('PeloOscuro', -.25, .008, lambda z, x: 1.0 * suave(z, -.1, .8) + .08 * ruido((x, z, 0), 5, semilla), .008, semilla)
    if mujer:
        def mech(u, v):
            t = pi * (.42 + 1.16 * v)
            R = .094 + .012 * u + .005 * ruido((v * 9, u, 0), 3, semilla)
            return (R * sin(t), C[1] + .05 - .27 * u - .02 * u * ruido((v * 14, 0, 0), 4, semilla), C[2] - .004 + R * cos(t) * 1.05)
        c.rejilla('PeloOscuro', mech, 12, 44, 'head')
    c.cinturon('Cuero', cin + .005, .03, .02, 'pelvis')
    c.guardar(nombre)


if __name__ == '__main__':
    import sys
    t = dict(
        heroe=protagonista,
        z1=lambda: zombi('SK_LS_Zombi_Oficina', 'SKM_Manny_Simple.glb', 'TelaCamisa', 'TelaOscura', 3, corbata=True),
        z2=lambda: zombi('SK_LS_Zombi_Turista', 'SKM_Manny_Simple.glb', 'TelaVerde', 'JeanViejo', 8, pelo='PeloCano'),
        z3=lambda: zombi('SK_LS_Zombi_Vecina', 'SKM_Quinn_Simple.glb', 'TelaRoja', 'TelaRoja', 14, vestido=True, largo=True),
        c1=lambda: civil('SK_LS_Civil_Hombre', 'SKM_Manny_Simple.glb', 21),
        c2=lambda: civil('SK_LS_Civil_Mujer', 'SKM_Quinn_Simple.glb', 33, mujer=True),
        c3=lambda: civil('SK_LS_Civil_Joven', 'SKM_Manny_Simple.glb', 45, corto=True))
    for k in (sys.argv[1:] or t):
        t[k]()
