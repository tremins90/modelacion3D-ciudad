"""Cinco esculturas de mármol de inspiración clásica para los pedestales de la avenida.

Interpretativas: evocan la colección de copias clásicas del paseo, no reproducen obras concretas.
"""
import json
import math
import struct
import sys
from pathlib import Path

from personajes import Cuerpo, arrugas, exp, pi, ruido, sin, cos, suave, zona

SAL = Path(__file__).resolve().parents[1] / 'MyProject/SourceArt/Faro'


def rot(eje, g):
    g = math.radians(g)
    c, s = cos(g), sin(g)
    return {'x': ((1, 0, 0), (0, c, -s), (0, s, c)), 'y': ((c, 0, s), (0, 1, 0), (-s, 0, c)), 'z': ((c, -s, 0), (s, c, 0), (0, 0, 1))}[eje]


def mm(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def mv(a, v):
    return tuple(sum(a[i][k] * v[k] for k in range(3)) for i in range(3))


class Estatua(Cuerpo):
    def cuerpo(s, desnudo=True):
        H = s.pos_h
        s.vestir(lambda p, h: 'Marmol' if zona(h) in ('mano', 'pie') else None, lambda m, p, h: 0.)
        ab = lambda u, v, p: (.004 * cos(2 * pi * v) * sin(u * 34) if p[2] > .05 else 0) + .001
        s.torso(H['pelvis'][1] - .06, H['neck_01'][1] + .02, ab, 'Marmol')
        s.torso(H['thigh_l'][1] - .09, H['pelvis'][1] + .02, lambda u, v, p: .001, 'Marmol', nu=20)
        for l in 'lr':
            s.manga(l, 1.02, lambda u, v, p: .001 - .05 * suave(.045 - u, 0, .045), 'Marmol')
            s.pernera(l, .07, lambda u, v, p: .001, 'Marmol')
        s.cabeza('Marmol')
        s.casquete('Marmol', -.3, .012, lambda z, x: .95 * suave(z, -.1, .8), .008, 5)

    def pano(s, y0, y1, vuelo, sem, huesos=('pelvis', 'thigh', 'calf', 'foot', 'spine'), corte=None, base=.02, pl=11):
        """Paño con pliegues verticales entre dos alturas (y0 arriba)."""
        z = s.pos_h['pelvis'][2]
        L = y0 - y1
        s.prenda([(0, y0, z), (0, y1, z)], lambda p, k: any(q in k for q in huesos), int(L * 60) + 8, 120,
                 lambda u, v, p: base + vuelo * suave(u, 0, L) + (.006 + .02 * suave(u, 0, L * .6)) * sin(2 * pi * v * pl + 2.2 * sin(2 * pi * v * 2 + sem) + 3 * u)
                 + arrugas(u, v, sem, a=.006), 'Marmol', corte)

    def posar(s, giros):
        hijos = {n.get('name'): [s.j['nodes'][k].get('name') for k in n.get('children', [])] for n in s.j['nodes']}
        T = {}

        def baja(n, R, t):
            p = s.pos_h.get(n)
            if p:
                for e, g in giros.get(n, ()):
                    q = rot(e, g)
                    R2 = mm(R, q)
                    # x' = R(q(x-p)+p)+t
                    d = tuple(p[i] - mv(q, p)[i] for i in range(3))
                    t = tuple(mv(R, d)[i] + t[i] for i in range(3))
                    R = R2
                T[n] = (R, t)
            for h in hijos.get(n, []):
                baja(h, R, t)
        baja('root', ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0, 0, 0))
        L = [T.get(n, T['root']) for n in s.huesos]
        for m, tr in s.salida.items():
            for i, t in enumerate(tr):
                r = []
                for p, n, uv, (js, ws) in t:
                    P, Q = [0.] * 3, [0.] * 3
                    for j, w in zip(js, ws):
                        if w > .002:
                            R, d = L[j]
                            a, b = mv(R, p), mv(R, n)
                            for k in range(3):
                                P[k] += w * (a[k] + d[k])
                                Q[k] += w * b[k]
                    k = math.sqrt(sum(x * x for x in Q)) or 1
                    r.append((tuple(P), tuple(x / k for x in Q), uv, (js, ws)))
                tr[i] = tuple(r)

    def tronco(s, x, z, alto):
        s.rejilla('Marmol', lambda u, v: (x + (.1 - .035 * u + .014 * ruido((cos(2 * pi * v) * 2, u * 3, sin(2 * pi * v) * 2), 3)) * cos(2 * pi * v),
                                         alto * u, z - (.1 - .035 * u) * sin(2 * pi * v)), 16, 24, 'root')

    def traje(s):
        """Terno de los años cincuenta: chaqueta larga, pantalón recto, zapatos."""
        H = s.pos_h
        cad = H['pelvis'][1]
        s.vestir(lambda p, h: 'Marmol' if zona(h) in ('mano', 'pie') else None, lambda m, p, h: .012 if zona(h) == 'pie' else 0., )
        s.torso(cad - .24, H['neck_01'][1] - .01, lambda u, v, p: .026 + .03 * suave(cad + .1 - p[1], 0, .34) + arrugas(u, v, 5, a=.005), 'Marmol')
        s.torso(H['neck_01'][1] - .05, H['neck_01'][1] + .03, lambda u, v, p: .014, 'Marmol', nu=12)
        for l in 'lr':
            s.manga(l, .97, lambda u, v, p: .024 + arrugas(u, v, 8, a=.007), 'Marmol')
            s.pernera(l, .05, lambda u, v, p: .026 + .012 * suave(.5 - p[1], 0, .45) + arrugas(u, v, 3, a=.007), 'Marmol')
        s.cabeza('Marmol')
        s.casquete('Marmol', -.12, .008, lambda z, x: .8 * suave(z, -.1, .8), .004, 3)

    def exportar(s, nombre, mat='Marmol'):
        s.bloque('Marmol', (0, -.045, .02), (.62, .09, .56), 'root', .12)
        V, I, ids = [], [], {}
        base = min(v[0][1] for t in s.salida['Marmol'] for v in t)
        for t in s.salida['Marmol']:
            for v in t:
                k = (tuple(round(q, 4) for q in v[0]), tuple(round(q, 1) for q in v[1]))
                if k not in ids:
                    ids[k] = len(V)
                    x, y, z = v[0]
                    a, b, c = v[1]
                    V.append(((z, y - base, -x), (c, b, -a), (x + z, y)))   # el frente queda hacia +X
                I.append(ids[k])
        buf, vis, acc = b'', [], []
        for d, t, tipo, n in ((I, 'I', 'SCALAR', 1), ([q for v in V for q in v[0]], 'f', 'VEC3', 3),
                              ([q for v in V for q in v[1]], 'f', 'VEC3', 3), ([q for v in V for q in v[2]], 'f', 'VEC2', 2)):
            b = struct.pack('<%d%s' % (len(d), t), *d)
            vis.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b)))
            acc.append(dict(bufferView=len(vis) - 1, componentType=5125 if t == 'I' else 5126, count=len(d) // n, type=tipo))
            buf += b
        P = [v[0] for v in V]
        acc[1].update(min=[min(k) for k in zip(*P)], max=[max(k) for k in zip(*P)])
        j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=nombre)], materials=[dict(name=mat, doubleSided=True)],
                 meshes=[dict(name=nombre, primitives=[dict(material=0, indices=0, attributes=dict(POSITION=1, NORMAL=2, TEXCOORD_0=3))])],
                 accessors=acc, bufferViews=vis, buffers=[dict(byteLength=len(buf))])
        js = json.dumps(j).encode()
        js += b' ' * (-len(js) % 4)
        (SAL / (nombre + '.glb')).write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(js) + len(buf), len(js), b'JSON') + js
                                            + struct.pack('<I4s', len(buf), b'BIN\0') + buf)
        print(nombre, len(I) // 3, 'triángulos')


CONTRA = {'pelvis': [('z', 4)], 'spine_02': [('z', -5)], 'thigh_r': [('x', -14), ('z', -3)], 'calf_r': [('x', 24)], 'thigh_l': [('z', -4)], 'neck_01': [('y', 18), ('z', 4)]}


def videla():
    """Figura de bronce de pie, con terno y el brazo derecho en alto, como en el monumento de la plaza."""
    e = Estatua('SKM_Manny_Simple.glb')
    e.traje()
    e.posar({'upperarm_r': [('z', -72), ('x', -14)], 'lowerarm_r': [('z', -42)], 'upperarm_l': [('z', -30), ('x', 8)], 'lowerarm_l': [('y', -70), ('x', -45)],
             'thigh_l': [('z', -3), ('x', -7)], 'thigh_r': [('z', 2)]})
    e.exportar('SM_AF_Obj_Escultura6', 'Bronce')


def hacer(k):
    if k == 5:
        return videla()
    muj = k in (0, 3)
    e = Estatua('SKM_%s_Simple.glb' % ('Quinn' if muj else 'Manny'))
    H = e.pos_h
    e.cuerpo()
    cad = H['pelvis'][1]
    if k == 0:      # figura femenina con paño a la cadera
        e.pano(cad + .02, .05, .1, 2)
        g = {'upperarm_l': [('z', -28), ('x', -18)], 'lowerarm_l': [('y', -75), ('x', -35)], 'upperarm_r': [('z', 32), ('x', -30)], 'lowerarm_r': [('y', 95), ('x', -20)]}
    elif k == 1:    # atleta con el brazo en alto
        e.pano(cad + .03, cad - .24, .035, 4, pl=8)
        e.tronco(.2, -.12, .78)
        g = {'upperarm_l': [('z', 95), ('x', -10)], 'lowerarm_l': [('z', 35)], 'upperarm_r': [('z', 30)], 'lowerarm_r': [('x', -25)], 'spine_03': [('z', 6)]}
    elif k == 2:    # orador con manto
        e.pano(H['spine_04'][1] + .1, .05, .1, 7, huesos=('pelvis', 'thigh', 'calf', 'foot', 'spine', 'clavicle'), base=.03, pl=12,
               corte=lambda u, v, p: (p[0] * .9 + (p[1] - H['spine_04'][1]) - .03) * 20)
        g = {'upperarm_r': [('z', 22), ('x', -55)], 'lowerarm_r': [('x', -30)], 'upperarm_l': [('z', -34)], 'lowerarm_l': [('y', -60), ('x', -30)]}
    elif k == 3:    # bañista
        e.pano(cad - .03, cad - .5, .06, 9, pl=9)
        e.tronco(-.2, -.1, .7)
        g = {'upperarm_l': [('z', 100), ('x', -20)], 'lowerarm_l': [('z', 120)], 'upperarm_r': [('z', 34)], 'lowerarm_r': [('x', -40), ('y', 40)]}
    else:           # pensador de pie con túnica
        e.pano(H['neck_01'][1] - .03, .04, .11, 12, huesos=('pelvis', 'thigh', 'calf', 'foot', 'spine', 'clavicle'), base=.028, pl=14)
        g = {'upperarm_r': [('z', 34), ('x', -40)], 'lowerarm_r': [('y', 60), ('x', -95)], 'upperarm_l': [('z', -34), ('x', -25)], 'lowerarm_l': [('y', -90)], 'head': [('x', 14)]}
    e.posar({**CONTRA, **g})
    e.exportar('SM_AF_Obj_Escultura%d' % (k + 1))


if __name__ == '__main__':
    for k in ([int(x) for x in sys.argv[1:]] or range(6)):
        hacer(k)
