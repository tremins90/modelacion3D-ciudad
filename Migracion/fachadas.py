"""Catálogo de fachadas reales de las cuadras de la Plaza de Armas.

Cada entrada describe un edificio: pisos y alturas, color, planta baja, ventanas, balcones y remate. `fuente` dice de dónde sale:
  ICH_nn  ficha municipal de Inmuebles de Conservación Histórica (dirección, pisos, altura, descripción y fotografías)
  Commons fotografía de Wikimedia Commons (ver Referencias_centro.md)
  OSM     solo hay planta y pisos: el aspecto es una interpretación coherente con la cuadra
Para corregir un edificio basta con cambiar sus datos aquí y regenerar. `cuadras.py` informa qué fachadas siguen sin foto.
"""
import math

import ciudad
from malla import alt, anillo, faldon, grupo, limpiar, losa, nivel, quad, torno, tri, tubo
from plaza_armas import Cara, balcon, bandera, base_de
from vehiculos import elipsoide

pi, cos, sin, tan = math.pi, math.cos, math.sin, math.tan
rotulos = []            # texto, x, y, z, giro, tamaño, oscuro


def V(w, h, z=.9, arco=None, bal=None, cada=1, hojas=2, cuadros=2, par=0, reja=False):
    """Tipo de ventana de un piso. bal: 'reja', 'balaustre' o 'repisa'; par: separación si van de a dos."""
    return dict(w=w, h=h, z=z, arco=arco, bal=bal, cada=cada, hojas=hojas, cuadros=cuadros, par=par, reja=reja)


# id de OSM (o propio, negativo) -> descripción. p: planta corregida; si falta se usa la de OSM
CATALOGO = {
    # ---------------------------------------------------------------- Balmaceda, vereda poniente
    804648447: dict(nom='Ex Sociedad Agrícola del Norte', fuente='ICH_90', dir='Cordovez 490',
                    p=[(17.1, 294.2), (-9.6, 295.5), (-14.3, 299.2), (-15.3, 318.1), (-3.6, 319.2), (6.9, 319.9), (7.1, 315.6), (17.6, 316.9)],
                    pisos=(4, 3.1, 3.1), muro='MuroCrema', marco='Almagre', paso=3.4, bajo='locales', fajas=True,
                    v=(V(1.9, 1.5), V(1.9, 1.5)), remate='pretil', pinaculos='Almagre', pilares='Almagre', esquina=(0,), ac='agricola'),
    804648448: dict(nom='Banco de Chile', fuente='ICH_91', dir='Balmaceda 481', p=[(-15.3, 318.1), (-16.9, 341.7), (5.8, 343.5), (6.8, 323.1), (-3.6, 319.2)],
                    pisos=(4.3, 3.1, 2.8), muro='MuroBlanco', marco='MarcoBlanco', paso=3.35, bajo='rejas', fajas=True, carp='Metal',
                    v=(V(1.15, 2.1, .3, bal='reja'), V(1.15, 1.35, .8)), remate='alero', ac='banco_chile'),
    804648449: dict(nom='Comercio Balmaceda 469', fuente='ICH_92', dir='Balmaceda 469', pisos=(4.2, 3, 2.9), muro='MuroCrema', marco='MuroTerracota', base='Piedra',
                    paso=3.9, bajo='locales', v=(V(1.6, 1.5), V(1.6, 1.45)), remate='teja', ac='frontis'),
    804648450: dict(nom='Librería Balmaceda 437', fuente='ICH_93', dir='Balmaceda 437', pisos=(4.2, 3, 2.9), muro='MuroCrema', marco='MarcoBlanco', base='Piedra',
                    p=[(-3.4, 362.6), (-5.6, 384.4), (-20.5, 383.6), (-18.5, 361.3)], paso=3.7, bajo='locales', carp='MarcoBlanco',
                    v=(V(1.25, 2.1, .25, bal='reja', cada=2), V(1.4, 1.4)), remate='alero', ac='portal_piedra'),
    804648451: dict(nom='Mutual de la Armada', fuente='ICH_94', dir='Balmaceda 417 esquina Prat',
                    p=[(-20.5, 383.6), (-22.0, 406.6), (-17.8, 411.5), (3.6, 410.9), (4.2, 399.5), (-8.5, 399.0), (-5.6, 384.4)],
                    pisos=(4.2, 3.1, 3), muro='MuroCrema', marco='Almagre', base='Piedra', paso=3.5, bajo='arcos', carp='MarcoBlanco',
                    v=(V(1.05, 1.5, arco='rebajado'), V(1.05, 1.45, arco='rebajado', bal='balaustre', cada=3)), remate='teja', esquina=(0, 1), ac='mutual'),
    -101: dict(nom='Edificio de oficinas Prat', fuente='ICH_95', dir='Prat, entre Balmaceda y Los Carrera', p=[(3.6, 410.9), (18.6, 410.5), (18.6, 397), (4.2, 397)],
               pisos=(4.2, 3.4, 3), muro='MuroBlanco', marco='MuroTerracota', base='Piedra', paso=3.6, bajo='locales', toldo='rayas', carp='MarcoBlanco',
               v=(V(1.3, 2.3, .25, 'rebajado', 'reja'), V(1.2, 1.4)), remate='teja'),
    -102: dict(nom='Edificio de oficinas Prat (portal)', fuente='ICH_95', dir='Prat, entre Balmaceda y Los Carrera', p=[(18.6, 404.8), (28.0, 404.5), (28.0, 397), (18.6, 397)],
               pisos=(6.2, 3, 2.9), muro='MuroCrema', marco='MarcoBlanco', paso=3.0, bajo='nada', v=(V(1.1, 1.3), V(1.1, 1.3, bal='reja')), remate='pretil', ac='pasaje'),
    # ---------------------------------------------------------------- Balmaceda, vereda oriente
    591314426: dict(nom='Edificio Elías Jacob Feres', fuente='OSM', dir='Prat esquina Balmaceda', p=[(-36.7, 395.6), (-37.9, 411.2), (-41.2, 414.8), (-49.9, 414.9), (-51.5, 395.8)],
                    pisos=(4.4, 3.8), muro='MuroTerracota', marco='MarcoBlanco', paso=3.4, bajo='locales', v=(V(1.1, 2.2, .5, bal='reja', cada=2),), remate='pretil'),
    591314425: dict(nom='Edificio y Galería Providencia', fuente='ICH_39', dir='Balmaceda 432', p=[(-36.7, 395.6), (-51.5, 395.8), (-49.0, 371.4), (-47.0, 354.8), (-32.8, 354.3), (-34.4, 371.1)],
                    pisos=(4.6, 4.4), muro='MuroCrema', marco='MuroOcre', paso=3.3, bajo='locales', letrero='LetreroAzul', fajas=True,
                    v=(V(1.05, 2.3, .7, bal='balaustre', cada=4),), remate='pretil', ac='providencia'),
    543555278: dict(nom='Edificio Los Nictos', fuente='OSM', dir='Balmaceda', p=[(-32.8, 354.3), (-47.0, 354.8), (-46.3, 346.4), (-51.4, 346.3), (-51.6, 335.9), (-31.1, 337.6)],
                    pisos=(3.9, 2.9, 2.9), muro='MuroBlanco', marco='MaderaBarniz', paso=3.4, bajo='arcos', carp='Madera', v=(V(1.5, 1.4), V(1.5, 1.3)), remate='teja'),
    543555277: dict(nom='Caracol Colonial', fuente='OSM', dir='Balmaceda', p=[(-31.1, 337.6), (-29.5, 319.4), (-53.9, 315.5), (-54.2, 335.7)],
                    pisos=(4, 3.2, 3), muro='MuroCrema', marco='Almagre', paso=3.6, bajo='locales', v=(V(1.7, 1.6), V(1.7, 1.4)), remate='teja'),
    543555276: dict(nom='Edificio Moreno', fuente='ICH_38', dir='Balmaceda 510 esquina Cordovez', p=[(-27.8, 302.2), (-33.4, 296.6), (-41.5, 297.1), (-41.9, 317.3), (-29.5, 319.4)],
                    pisos=(3.8, 2.9, 4), muro='MuroCrema', marco='MarcoPiedra', paso=3.3, bajo='locales', marquesina=1.5,
                    v=(V(2.3, 1.75, .7, 'rebajado', hojas=4), V(1.15, 2.3, .8, 'punto', 'repisa')), remate='cornisa', pinaculos='MarcoPiedra', ac='moreno'),
    543555274: dict(nom='Comercio junto al Edificio Moreno', fuente='ICH_38 (foto)', dir='Cordovez', pisos=(3.8, 3.1), muro='MuroOcre', marco='MuroTerracota', paso=3.4,
                    bajo='locales', v=(V(1.3, 1.6),), remate='teja', pend=.75, ac='buhardillas'),
    543555273: dict(nom='Edificio Mahmud Iskandar Buale', fuente='OSM', dir='Cordovez', pisos=(4.2, 3, 3), muro='MuroGris', marco='MarcoBlanco', paso=3.6, bajo='locales',
                    v=(V(2.2, 1.5, hojas=3), V(2.2, 1.5, hojas=3)), remate='pretil', fajas=True),
    # ---------------------------------------------------------------- Cordovez, vereda sur, hacia el oriente
    565256605: dict(nom='BancoEstado', fuente='ICH_36 + Commons', dir='Balmaceda esquina Cordovez', p=[(-24.2, 278.4), (-30.4, 284.6), (-46.6, 284.4), (-43.0, 244.8), (-21.4, 246.2)],
                    pisos=(5, 4), muro='MuroGris', marco='MarcoPiedra', esquina=(0, 1), paso=4.1, bajo='grandes', pilastras=2, zoc=('MarcoPiedra', 1.0),
                    v=(V(1.15, 2.15, .7, bal='reja', cada=2),), remate='cornisa', ac='bancoestado'),
    1410433750: dict(nom='Comercio art déco Cordovez', fuente='ICH_120 + Commons', dir='Cordovez', pisos=(4.2, 3.9), muro='MuroTerracota', marco='MuroCrema', paso=4.2, bajo='locales',
                     v=(V(1.7, 2.3, .6, hojas=3, cuadros=4),), remate='pretil', ac='crestón'),
    565256611: dict(nom='Galería Cordovez', fuente='ICH_120 (foto)', dir='Cordovez', pisos=(4.2, 3.6), muro='MuroCrema', marco='MuroOcre', paso=3.4, bajo='locales',
                    v=(V(1.2, 2.2, .3, bal='balaustre'),), remate='balaustrada'),
    565256612: dict(nom='Ex Hotel Berlín', fuente='ICH_121', dir='Cordovez 535', pisos=(4, 3.1), muro='Almagre', marco='MuroCrema', paso=3.5, bajo='locales', zoc=('Almagre', .8),
                    v=(V(1.9, 1.25, 1.0, hojas=3, cuadros=1),), remate='berlin', ac='berlin'),
    565256606: dict(nom='Itaú', fuente='OSM', dir='Balmaceda', pisos=(4.6, 3.6), muro='MuroCrema', marco='MarcoPiedra', base='Piedra', paso=4, bajo='grandes', v=(V(1.2, 2.0, .7),), remate='cornisa'),
    -103: dict(nom='Juzgado de Letras del Trabajo', fuente='ICH_89', dir='Balmaceda 584', p=[(-17.1, 206.8), (-15.2, 191.1), (-43.1, 190.6), (-49.9, 206.6)],
               pisos=(4.4, 3.4), muro='MuroBlanco', marco='Almagre', paso=2.5, bajo='rejas', zoc=('Almagre', 1.2), fajas=True, v=(V(1.5, 1.6),), remate='pretil', ac='juzgado'),
    565256610: dict(nom='Ex Banco de Chile (octogonal)', fuente='ICH_88', dir='Eduardo de la Barra 502 esquina Balmaceda', pisos=(8,), muro='MuroCrema', marco='MuroOcre', paso=9,
                    bajo='nada', v=(), remate='cornisa', zoc=('MarcoPiedra', 1.9), ac='octogono'),
    # ---------------------------------------------------------------- Cordovez, vereda sur, frente a la Catedral
    90937560: dict(nom='Ripley', fuente='ICH_90 (foto)', dir='Balmaceda esquina Cordovez', pisos=(5, 3.8, 3.7), muro='MuroOcre', marco='MuroCrema', paso=5.2, bajo='locales', pilastras=1,
                   p=[(47.2, 282.5), (49.8, 245.4), (36.4, 244.5), (37.9, 221.6), (21.8, 222.3), (20.8, 235.8), (-3.1, 236.9), (-7.9, 239.8), (-12.7, 274.7), (-14.8, 279.0), (-10.7, 284.5)],
                   v=(V(2.4, 1.9, .9, hojas=3), V(2.4, 1.6, .9, hojas=3)), remate='cornisa', ac='ripley'),
    1009729357: dict(nom='Club de La Serena', fuente='ICH_137 + Commons', dir='Cordovez esquina Los Carrera', p=[(93.7, 280.6), (104.6, 280.0), (110.0, 274.6), (113.1, 241.6), (97.8, 239.9), (96.4, 253.6)],
                     pisos=(6.2,), muro='MuroMenta', marco='MarcoBlanco', paso=3.6, bajo='club', v=(), remate='balaustrada', zoc=('MuroMenta', .9), esquina=(0,), ac='club'),
    1009729358: dict(nom='Comercial HeMa', fuente='OSM', dir='Cordovez', pisos=(4.6, 3.4), muro='MuroBlanco', marco='MarcoBlanco', paso=4.4, bajo='locales', letrero='LetreroRojo', v=(V(2.4, 1.6, hojas=3),),
                     remate='pretil'),
    565162495: dict(nom='Ex CEMA Chile', fuente='ICH_138', dir='Los Carrera 564', p=[(94.2, 192.0), (92.5, 216.4), (100.0, 218.6), (116.6, 218.3), (119.5, 194.3)], pisos=(4.7,), muro='MuroAmarillo', marco='Madera', paso=3.7,
                    bajo='casona', carp='Madera', v=(), remate='madera', zoc=('Almagre', 1.05), madera='Madera', techo='ZincRojo'),
    # ---------------------------------------------------------------- Prat, vereda norte
    557853144: dict(nom='Edificio María Elena', fuente='Commons', dir='Prat esquina Los Carrera', pisos=(4.2, 3.4, 3.2, 3.2), muro='MuroOcre', marco='MuroCrema', paso=3.7, bajo='locales',
                    v=(V(1.2, 1.6), V(1.2, 1.6), V(1.2, 1.5)), remate='cornisa', fajas=True, ac='maria_elena'),
    -104: dict(nom='Casa Piñera', fuente='Commons', dir='Prat 446', p=[(60.3, 421.6), (31.5, 422.6), (31.9, 434.0), (59.5, 433.8)], pisos=(4.9,), muro='MuroAmarillo', marco='MaderaBarniz', paso=3.6,
               bajo='pinera', carp='MaderaBarniz', v=(), remate='madera', madera='MaderaBarniz', techo='Zinc', fondo=5.6, zoc=('MuroAmarillo', .5)),
    -105: dict(nom='Casa roja de Prat', fuente='Commons (solo el borde)', dir='Prat, junto a la Casa Piñera', p=[(31.5, 422.6), (-.3, 423.4), (-1.0, 434), (31.9, 434)], pisos=(5.4,), muro='Almagre', marco='MarcoBlanco',
               paso=3.9, bajo='locales', pilastras=1, v=(), remate='pretil', zoc=('Almagre', .8)),
    90937553: dict(nom='Edificio Italia', fuente='Commons', dir='Prat esquina Balmaceda', p=[(-14.4, 465.4), (-12.1, 442.1), (-1.6, 441.7), (-0.6, 423.3), (-23.6, 423.8), (-28.6, 429.0), (-32.5, 465.4)],
                   pisos=(4, 3.1, 3), muro='MuroRosado', marco='MuroRosado', paso=4.1, bajo='arcos', carp='Madera', v=(V(1.7, 1.7, .8, hojas=3), V(1.7, 1.6, .8, hojas=3)), saledizo=2, remate='teja', teja='Almagre'),
    1009729366: dict(nom='Dirección del Trabajo', fuente='Commons', dir='Balmaceda, junto a La Merced', pisos=(3.4, 3, 2.8), muro='MuroBlanco', marco='MuroGris', paso=3.5, bajo='arcos', carp='Metal',
                     v=(V(1.6, 1.4, arco='rebajado'), V(1.3, 2.1, .1)), corrido=2, remate='teja'),
    # ---------------------------------------------------------------- Contorno de la plaza y Matta
    90937547: dict(nom='Edificio de Servicios Públicos', fuente='Commons', dir='Matta, frente a la plaza', pisos=(4.4, 3.2, 3.2, 3.1), muro='FaroPiedra', marco='MarcoPiedra', paso=4.3, bajo='arcada',
                   carp='Metal', v=(V(2.7, 1.5, hojas=2, cuadros=1),) * 3, pilares='Hormigon', todas=True, remate='teja', teja='Almagre', fajas=True, canes='Hormigon'),
    1067773382: dict(nom='Casa Anastassiou', fuente='ICH_09', dir='Matta', pisos=(3.6, 3.6), muro='MuroBlanco', marco='MarcoBlanco', paso=2.6, bajo='anastassiou', v=(V(.95, 1.8, .8),), remate='cornisa', fajas=True, ac='anastassiou'),
    543555133: dict(nom='Edificio Gabriel González Videla', fuente='OSM', dir='Cordovez esquina Matta', pisos=(4.2, 3, 3, 2.9), muro='MuroBlanco', marco='MarcoPiedra', base='Piedra', paso=3.5, bajo='locales',
                    v=(V(1.4, 1.5), V(1.4, 1.5), V(1.4, 1.4)), remate='teja', fajas=True),
    543555135: dict(nom='Movistar', fuente='OSM', dir='Cordovez, frente a la plaza', p=[(185.2, 275.8), (185.3, 231.6), (195.1, 231.4), (195.8, 238.1), (212.1, 237.6), (213.5, 262.6), (213.2, 272.6), (196.1, 273.0), (196.1, 275.7)],
                    pisos=(4.6, 3.4, 3.4), muro='MuroGris', marco='MarcoBlanco', paso=4, bajo='locales', letrero='LetreroAzul', v=(V(3, 1.8, .8, hojas=3),) * 2, remate='pretil'),
    1069421197: dict(nom='Consulta Médica', fuente='ICH_82', dir='Matta 340', pisos=(4.6,), muro='MuroBlanco', marco='MarcoPiedra', paso=3.6, bajo='rejas', v=(), remate='pretil', zoc=('MuroGris', .8)),
    618569498: dict(nom='Casa Herreros', fuente='OSM', dir='Matta 347', pisos=(5,), muro='MuroBlanco', marco='Madera', paso=3.6, bajo='casona', carp='Madera', v=(), remate='madera', madera='Madera', techo='Zinc', zoc=('MuroGris', .8)),
    # ---------------------------------------------------------------- Matta, villas del Plan Serena
    587989624: dict(nom='Colmena Golden', fuente='ICH_126', dir='Matta 550', pisos=(3.1, 3), muro='MuroCrema', marco='MarcoBlanco', paso=3.4, bajo='villa', carp='Madera', v=(V(1.5, 1.4, bal='reja', cada=2),), remate='teja'),
    587989623: dict(nom='Vivienda Matta 570', fuente='ICH_125', dir='Matta 570', pisos=(3.1, 3), muro='MuroBlanco', marco='MarcoBlanco', paso=3.4, bajo='villa', carp='MarcoBlanco', v=(V(1.7, 1.8, .4, bal='reja'),),
                    remate='teja', ac='buganvilia'),
    587989620: dict(nom='Edificio Oficinas Matta', fuente='ICH_81', dir='Matta 580 esquina De la Barra', pisos=(3.6, 3.4), muro='MuroAmarillo', marco='MuroOcre', paso=2.9, bajo='villa', carp='MaderaBarniz',
                    v=(V(1.3, 1.7, .6, bal='balaustre', cada=3),), remate='teja'),
}
PROPIOS = set(CATALOGO)
CON_ROTULO = {'Banco Estado', 'Banco de Chile', 'Club de La Serena'}         # su letrero ya está en la portada
PORTADAS = ((-27.5, 281.8), (-20, 409), (107.6, 277.6), (-12, 297.4), (-14, 280))    # esquinas que ningún árbol debe tapar
EXTRA = [dict(id=k, p=e['p'], t=dict(building='yes', name=e['nom'])) for k, e in CATALOGO.items() if k < 0]


def vias(V_):
    """Vías de OSM con las plantas corregidas y los edificios que OSM no dibuja."""
    return EXTRA + [dict(v, p=CATALOGO[v['id']]['p']) if CATALOGO.get(v['id'], {}).get('p') else v for v in V_]


def tipo(c, yo):
    """Qué hay delante de una cara: 'calle', 'patio' o 'mediana' (pegada a otro edificio)."""
    otro = 0
    for f in (.15, .5, .85):
        x, y = c.P(c.L * f, 0, 1.3)[:2]
        k = ciudad.hay_edificio(x, y)
        otro += bool(k and k != yo)
    if otro >= 2:
        return 'mediana'
    d = 1.5
    while d < 19:
        x, y = c.P(c.L / 2, 0, d)[:2]
        k = ciudad.hay_edificio(x, y)
        if k and k != yo:
            return 'patio'
        if ciudad.en_calzada(x, y) or ciudad.en_plazas(x, y):
            return 'calle'
        d += .7
    return 'patio'


# ================================================================ piezas
def baranda(c, t0, t1, z, sal=.62, m='Metal'):
    """Balcón de losa con baranda de fierro."""
    c.bloque('MarcoPiedra', t0, t1, z - .14, z, 0, sal)
    for t in (t0 + .1, t1 - .1):
        c.silueta('MarcoPiedra', [(t - .07, z - .5), (t + .07, z - .5), (t + .07, z - .14), (t - .07, z - .14)], 0, sal * .6, False)
    for y in (z + .1, z + .92):
        c.bloque(m, t0 + .02, t1 - .02, y, y + .045, sal - .07, sal - .03)
        for t in (t0 + .02, t1 - .06):
            c.bloque(m, t, t + .04, y, y + .045, 0, sal - .05)
    n = max(2, int((t1 - t0) / .15))
    for i in range(n + 1):
        t = t0 + .04 + (t1 - t0 - .08) * i / n
        tubo(m, c.P(t, z, sal - .05), c.P(t, z + .92, sal - .05), .011, lados=3)


def alero(c, H, ini, fin, mat='Teja', vuelo=.62, fondo=3.2, pend=.34, canes='MaderaBarniz', bordes=True):
    """Faja de techo inclinado sobre una cara. ini y fin: tangente de media esquina en t=0 y t=L (None = medianera)."""
    a = lambda q: -q * ini if ini is not None else 0
    b = lambda q: c.L + q * fin if fin is not None else c.L
    z = lambda q: H + (vuelo - q) * pend
    P = lambda t, q: c.P(t, z(q), q)
    A, B, C, D = P(a(vuelo), vuelo), P(b(vuelo), vuelo), P(b(-fondo), -fondo), P(a(-fondo), -fondo)
    faldon(mat, A, B, C, D)
    q = tuple(-k for k in c.N)
    quad('MuroBlanco', c.P(a(-fondo), H, -fondo), c.P(b(-fondo), H, -fondo), C, D, q)
    m = canes or 'MarcoBlanco'
    quad(m, (*A[:2], H - .13), (*B[:2], H - .13), B, A, c.N)
    quad(m, c.P(0, H - .13, 0), c.P(c.L, H - .13, 0), (*B[:2], H - .13), (*A[:2], H - .13), (0, 0, -1))
    for e, x, k in ((ini, 0, -1), (fin, c.L, 1)):
        if e is None:
            tri('MuroBlanco', c.P(x, H - .13, vuelo), c.P(x, H, -fondo), P(x, -fondo), c.lado(k))
            tri(m, c.P(x, H - .13, vuelo), P(x, -fondo), P(x, vuelo), c.lado(k))
    if canes:
        n = int(c.L / .7)
        for i in range(n):
            t = c.L * (i + .5) / n
            c.bloque(canes, t - .06, t + .06, H - .3, H - .13, 0, vuelo - .1)
    if bordes and mat == 'Teja':
        L = b(vuelo) - a(vuelo)
        n = int(L / .27)
        for i in range(n):
            t = a(vuelo) + L * (i + .5) / n
            tubo(mat, P(t, vuelo + .03), P(t, vuelo - .4), .08, lados=5)


def crestón(c, m, t, w, z, h, marco, medallon=True):
    """Remate central mixtilíneo sobre el pretil."""
    r = w / 2
    p = [(t - r, z), (t + r, z), (t + r, z + h * .3), (t + r * .72, z + h * .42)] + [(t + r * .55 * cos(i * pi / 10), z + h * .5 + h * .5 * sin(i * pi / 10)) for i in range(11)] + [(t - r * .72, z + h * .42), (t - r, z + h * .3)]
    c.silueta(m, p, -.25, .08)
    for a, b in zip(p[2:], p[3:]):
        tubo(marco, c.P(*a, .06), c.P(*b, .06), .07, lados=6)
    if medallon:
        o = [(t + .3 * cos(i * pi / 8), z + h * .58 + .36 * sin(i * pi / 8)) for i in range(16)]
        c.silueta(marco, o, .05, .16, False)


def frontón(c, m, t, w, z, h, q0=0.0, q1=.25):
    c.silueta(m, [(t - w / 2, z), (t + w / 2, z), (t, z + h)], q0, q1)
    for s in (-1, 1):
        a, b = (t + s * w / 2, z), (t, z + h)
        c.silueta('MarcoBlanco' if m != 'Almagre' else m, [a, (a[0], a[1] + .16), (b[0], b[1] + .2), b][::s], q0, q1 + .14)
    c.bloque(m, t - w / 2 - .1, t + w / 2 + .1, z - .14, z, q0, q1 + .14)


def texto(c, s, t, z, q=.2, tam=30, oscuro=0, base=0.0):
    x, y, h = c.P(t, z, q)
    rotulos.append([s, x, y, h + base, math.degrees(math.atan2(c.n[1], c.n[0])), tam, oscuro])


def local(c, t, w, h, e, k, sal=0.0):
    """Vitrina de comercio con letrero, puerta, cortina metálica o toldo."""
    m = e['marco']
    if k % 5 == 4:
        c.vano('Porton', t, .05, w, h, None, m, .12, .08, q=sal, hojas=1)
        for i in range(int(h / .22)):
            c.bloque('Porton', t - w / 2, t + w / 2, .1 + i * .22, .16 + i * .22, sal + .02, sal + .07)
    else:
        c.vano('Vidrio', t, .3, w, h - .25, None, m, .12, .09, q=sal, hojas=3, cuadros=1, carp='Metal', alf=False)
        c.bloque(e.get('zoc', ('Zocalo',))[0], t - w / 2, t + w / 2, 0, .3, sal, sal + .07)
        s = 1 if k % 2 else -1
        c.vano('Vidrio', t + s * w * .3, .04, w * .3, 2.25, None, 'Metal', .05, .11, q=sal + .02, hojas=1, cuadros=1, carp='Metal', alf=False)
    lm = e.get('letrero') or ('LetreroAzul', 'Letrero', 'LetreroRojo', 'LetreroVerde', 'Letrero')[(k * 3 + int(abs(c.a[0]))) % 5]
    c.bloque(lm, t - w / 2 - .05, t + w / 2 + .05, h + .12, h + .66, sal + .02, sal + .16)
    td = e.get('toldo')
    if td == 'rayas' and k % 2:
        n = 8
        for i in range(n):
            x0, x1 = t - w / 2 + w * i / n, t - w / 2 + w * (i + 1) / n
            mm = ('LetreroRojo', 'LonaCrema')[i % 2]
            quad(mm, c.P(x0, h + .1, sal + .17), c.P(x1, h + .1, sal + .17), c.P(x1, h - .5, sal + 1.3), c.P(x0, h - .5, sal + 1.3), (c.n[0] * .4, c.n[1] * .4, 1))
            quad(mm, c.P(x0, h - .7, sal + 1.3), c.P(x1, h - .7, sal + 1.3), c.P(x1, h - .5, sal + 1.3), c.P(x0, h - .5, sal + 1.3), c.N)


def planta_baja(c, e, ts, paso, h0, libres):
    b, m, cp = e['bajo'], e['marco'], e.get('carp', 'MetalClaro')
    medio = len(ts) // 2
    for i, t in enumerate(ts):
        if any(a < t < z for a, z in libres):
            continue
        if b == 'locales':
            local(c, t, min(paso - .6, 3.6), min(3.0, h0 - 1.0), e, i, .08 if e.get('base') else 0)
        elif b == 'rejas':
            if i == 0 and len(ts) > 3 and not e.get('ac'):
                c.vano('Puerta', t, .05, 1.3, 2.6, None, m, .18, .12)
            else:
                c.vano('Vidrio', t, 1.15, min(1.6, paso - .7), min(2.1, h0 - 2), None, m, .15, .1, carp=cp, reja=True)
        elif b == 'grandes':
            w = min(2.2, paso - 1.3)
            c.vano('Vidrio', t, .9, w, h0 - 1.7, 'punto', m, .22, .14, hojas=3, cuadros=3, carp='Metal')
        elif b == 'arcos':
            w = min(2.6, paso - .8)
            q = .08 if e.get('base') else 0
            if i % 4 == 3:
                c.vano('Puerta', t, .05, 1.6, 2.9, 'punto', m, .18, .12, q=q)
            else:
                c.vano('Vidrio', t, .25, w, min(3.0, h0 - .8), 'rebajado', m, .16, .1, q=q, hojas=3, cuadros=1, carp=cp, alf=False)
        elif b == 'casona':
            if i == medio:
                c.vano('Hueco', t, .1, 1.6, 3.1, None, m, .28, .16)
                c.farol(t + 1.45, 2.5)
            elif i % 3 == 0:
                c.vano(cp, t, .1, 1.35, 2.7, None, m, .16, .1)
            else:
                c.vano('Vidrio', t, .85, 1.2, 2.05, None, m, .16, .1, hojas=2, cuadros=4, carp='MarcoBlanco')
        elif b == 'pinera':
            if i == medio:                      # portada de tablero con cornisa y faroles
                c.vano(cp, t, .1, 2.0, 3.0, None, m, .34, .16)
                c.cornisa(m, t - 1.45, t + 1.45, 3.45, .34, .34)
                for s in (-1, 1):
                    c.farol(t + s * 1.75, 2.45)
            else:
                c.vano('Vidrio', t, .3, 1.5, 2.65, None, m, .2, .12, hojas=2, cuadros=1, carp=m, alf=False)
                c.bloque(m, t - .75, t + .75, .3, 1.15, .02, .09)
                c.bloque(m, t - 1.05, t + 1.05, 3.12, 3.26, 0, .24)
                for k in range(11):
                    x = t - .66 + k * .132
                    tubo('Metal', c.P(x, 1.15, .1), c.P(x, 2.9, .1), .01, lados=3)
                if i % 2:
                    c.bloque('Hormigon', t - .95, t + .95, 0, .32, 0, .4)
        elif b == 'club':
            c.vano('Vidrio' if i % 4 != 2 else 'MaderaBarniz', t, 1.15 if i % 4 != 2 else .1, 1.25, 2.9 if i % 4 != 2 else 3.95, 'punto', m, .2, .14, hojas=2, cuadros=3, carp='Madera')
            if i % 4 != 2:
                c.balaustres(m, t - .75, t + .75, .2, .8, .06)
            c.silueta(m, [(t - .22, 4.02), (t + .22, 4.02), (t + .32, 4.62), (t - .32, 4.62)], 0, .22, False)
        elif b == 'arcada':
            c.vano('Hueco', t, .1, paso - 1.0, h0 - .75, 'punto', m, .22, .1)
            c.vano('Vidrio', t, .1, paso - 1.7, 2.5, None, 'Metal', .06, .04, q=.02, hojas=3, cuadros=1, carp='Metal', alf=False)
            if i % 2:
                c.farol(t + paso / 2, 2.6, .12)
        elif b == 'villa':
            if i == medio:
                c.vano('MaderaBarniz', t, .1, 1.2, 2.4, 'punto', m, .2, .12)
            else:
                c.vano('Vidrio', t, .8, 1.2, 1.7, 'punto', m, .14, .09, carp=cp, reja=i % 2 == 0)
        elif b == 'anastassiou':
            if i == medio:
                c.vano('Puerta', t, .1, 1.2, 2.7, None, m, .2, .12)
            else:
                c.vano('Vidrio', t, .9, 1.05, 1.8, None, m, .14, .1, reja=True)


def cara_de_calle(c, e, H, ini, fin):
    m, pisos = e['marco'], e['pisos']
    if e.get('base'):
        c.bloque(e['base'], 0, c.L, -1.6, pisos[0] - .1, 0, .08)
        c.bloque('MarcoPiedra', 0, c.L, pisos[0] - .12, pisos[0] + .1, 0, .2)
    if e.get('zoc'):
        c.bloque(e['zoc'][0], 0, c.L, -1.6, e['zoc'][1], 0, .07)
        c.bloque(m if e['zoc'][0] != 'Almagre' else 'Almagre', 0, c.L, e['zoc'][1], e['zoc'][1] + .08, 0, .11)
    n = max(1, round((c.L - .5) / e['paso']))
    paso = (c.L - .5) / n
    ts = [.25 + paso * (i + .5) for i in range(n)] if c.L > 2.6 else []
    libres = ACENTOS[e['ac']](c, e, H, 'zonas') or [] if e.get('ac') and c is e.get('_frente') else []
    salta = e.get('esquina', ()) if c is ochavo(e) else ()      # pisos que dibuja el acento de la esquina
    if 0 not in salta:
        planta_baja(c, e, ts, paso, pisos[0], libres)
    z = pisos[0]
    for k, (h, v) in enumerate(zip(pisos[1:], e['v'])):
        if e.get('fajas'):
            c.bloque(m, 0, c.L, z - .05, z + .13, 0, .11)
        if e.get('corrido') == k + 1 and ts:
            baranda(c, .3, c.L - .3, z + .02, .95)
        for i, t in enumerate(ts):
            if any(a < t < b for a, b in libres) or k + 1 in salta:
                continue
            q = 0.0
            if e.get('saledizo') and i % e['saledizo'] == 0 and paso > 3:      # cuerpo en voladizo
                q = .85
                if k == 0:
                    alto = sum(pisos[1:1 + len(e['v'])])
                    c.bloque(e['muro'], t - paso * .46, t + paso * .46, z - .1, z + alto, 0, q)
                    c.silueta(e['muro'], [(t - paso * .4, z - .5), (t + paso * .4, z - .5), (t + paso * .46, z - .1), (t - paso * .46, z - .1)], 0, q * .55)
            w = min(v['w'], paso - .5)
            for o in ((-v['par'] / 2, v['par'] / 2) if v['par'] else (0,)):
                c.vano('Vidrio', t + o, z + v['z'], w, v['h'], v['arco'], m, .13, .09, q=q, hojas=v['hojas'], cuadros=v['cuadros'], carp=e.get('carp', 'MetalClaro'),
                       alf=not v['bal'] or i % v['cada'] != v['cada'] // 2)
            if v['bal'] and i % v['cada'] == v['cada'] // 2 and e.get('corrido') != k + 1:
                b0, b1 = t - w / 2 - .35, t + w / 2 + .35
                if v['bal'] == 'reja':
                    baranda(c, b0, b1, z + v['z'] - .1)
                elif v['bal'] == 'balaustre':
                    c.bloque(m, b0, b1, z + v['z'] - .25, z + v['z'] - .08, 0, .7)
                    c.balaustres(m, b0, b1, z + v['z'] - .08, .85, .58, .22, .13)
                else:
                    c.bloque(m, b0, b1, z + v['z'] - .2, z + v['z'] - .04, 0, .32)
        z += h
    if e.get('marquesina'):
        c.bloque('MarcoPiedra', -.2, c.L + .2, pisos[0] - .25, pisos[0], 0, e['marquesina'])
        c.cornisa('MarcoPiedra', 0, c.L, pisos[0] - .02, .16, .2, e['marquesina'] - .1)
    for i in range(0, n + 1, e.get('pilastras') or 10 ** 6):
        t = max(.35, min(c.L - .35, .25 + paso * i))
        c.pilastra(m, t, e.get('zoc', (0, .1))[1], H - .35, .55, sal=.17)
    if e.get('pilares'):
        for i in range(n + 1):
            t = max(.24, min(c.L - .24, .25 + paso * i))
            z1 = pisos[0] if e['pilares'] == 'Almagre' else H - .3
            c.bloque(e['pilares'], t - .22, t + .22, 0, z1, 0, .16)
    r = e['remate']
    if r in ('teja', 'alero'):
        kk = dict(vuelo=.42, fondo=2.6, canes='MarcoBlanco') if r == 'alero' else dict(vuelo=.7, fondo=e.get('fondo', 3.4), canes=e.get('canes', 'MaderaBarniz'))
        alero(c, H, ini, fin, e.get('teja', 'Teja') if e.get('teja') != 'Almagre' else 'Teja', pend=e.get('pend', .34), **kk)
    elif r == 'madera':
        w = e['madera']                          # cornisa serenense: tablero ancho, dentículos y vuelo
        c.bloque(w, 0, c.L, H - .85, H - .62, 0, .16)
        c.cornisa(w, 0, c.L, H - .62, .62, .66)
        for i in range(int(c.L / .34)):
            c.bloque(w, .1 + i * .34, .27 + i * .34, H - .6, H - .42, .1, .3)
        alero(c, H, ini, fin, e['techo'], .72, e.get('fondo', 4.2), .3, None)
    elif r == 'berlin':
        alero(c, H - .1, ini, fin, 'Teja', .7, .2, .5)
        c.bloque('MuroCrema', 0, c.L, H, H + 1.05, -.25, .02)
        c.bloque('MarcoBlanco', -.04, c.L + .04, H + 1.05, H + 1.17, -.32, .1)
    else:
        alto = dict(cornisa=(.6, .62), balaustrada=(.45, .45), pretil=(.34, .32)).get(r)
        c.cornisa(m, 0, c.L, H - alto[0], *alto)
        if r == 'cornisa':
            for i in range(int(c.L / .5)):
                c.bloque(m, .12 + i * .5, .34 + i * .5, H - alto[0] - .16, H - alto[0], 0, .22)
        if r == 'balaustrada':
            pt = [.3 + (c.L - .6) * i / max(1, round(c.L / 3.6)) for i in range(max(1, round(c.L / 3.6)) + 1)] if c.L > 2 else [c.L / 2]
            for a in pt:
                c.bloque(m, a - .28, a + .28, H, H + 1.05, -.36, .1)
                c.bloque(m, a - .34, a + .34, H + 1.05, H + 1.15, -.42, .16)
            for a, b in zip(pt, pt[1:]):
                c.balaustres(m, a + .28, b - .28, H, .95, -.13)
        else:
            c.bloque(e['muro'], 0, c.L, H, H + .85, -.25, 0)
            c.bloque(m, -.04, c.L + .04, H + .85, H + .97, -.32, .09)
        if e.get('pinaculos'):
            for i in range(n + 1):
                c.pinaculo(e['pinaculos'], max(.2, min(c.L - .2, .25 + paso * i)), H + (.97 if r != 'balaustrada' else 1.15), .95, -.12)


# ================================================================ acentos (rasgos únicos). modo 'zonas' devuelve los tramos reservados
def ochavo(e):
    """Cara corta de la esquina, si existe."""
    q = [c for c in e['_calle'] if 4 < c.L < 11]
    return min(q, key=lambda c: c.L) if q else None


def ac_agricola(c, e, H, modo):
    if modo == 'zonas':
        return
    o = ochavo(e)
    m = o.L / 2
    for s in (-1, 1):
        o.pilastra('Almagre', m + s * 2.1, 0, H, .6, sal=.24)
    o.vano('Hueco', m, .05, 2.3, 3.2, None, 'Almagre', .3, .24)
    o.bloque('Almagre', m - 1.7, m + 1.7, 4.0, 5.0, 0, .55)
    o.cornisa('Almagre', m - 1.7, m + 1.7, 7.0, .3, .5)
    frontón(o, 'Almagre', m, 5, H + .97, 1.1, -.25, .15)
    o.pinaculo('Almagre', m, H + 2.0, 1.2, -.1)


def ac_banco_chile(c, e, H, modo):
    m = c.L * .42
    if modo == 'zonas':
        return [(m - 2.2, m + 2.2)]
    M = 'MarcoBlanco'
    for s in (-1, 1):
        for d in (1.5, 2.15):
            c.pilastra(M, m + s * d, 0, 3.7, .42, sal=.3)
    c.vano('Hueco', m, .05, 1.9, 3.1, 'rebajado', M, .2, .3)
    c.bloque(M, m - 2.5, m + 2.5, 3.7, 4.25, 0, .42)
    c.cornisa(M, m - 2.5, m + 2.5, 4.25, .22, .3, .3)
    texto(c, 'BANCO DE CHILE', m, 3.97, .46, 26, 1)
    c.vano('Vidrio', m, 4.9, 1.3, 1.9, None, M, .3, .2, carp='Metal')
    for s in (-1, 1):
        c.silueta(M, [(m + s * .85, 4.6), (m + s * 1.5, 4.6), (m + s * 1.2, 5.4), (m + s * 1.05, 6.2), (m + s * .85, 6.6)][::s], 0, .2, False)
        c.farol(m + s * 2.6, 2.7)
    c.silueta(M, [(m - 1.5, 6.95), (m + 1.5, 6.95), (m + 1.2, 7.4), (m, 7.2), (m - 1.2, 7.4)], 0, .4, False)
    c.vano('Vidrio', m, 8.2, 1.15, 1.35, None, M, .13, .09, carp='Metal')


def ac_frontis(c, e, H, modo):
    if modo == 'zonas':
        return
    m = c.L / 2
    c.silueta('MuroCrema', [(m - 3, H - .2), (m + 3, H - .2), (m, H + 1.7)], -.8, .5)
    frontón(c, 'MarcoPiedra', m, 6.4, H, 1.7, .3, .62)
    c.bloque('MarcoPiedra', m - 3.4, m + 3.4, 4.1, 4.3, 0, .8)
    c.balaustres('MarcoPiedra', m - 3.4, m + 3.4, 4.3, .85, .68, .24, .14)


def ac_portal_piedra(c, e, H, modo):
    m = c.L / 2
    if modo == 'zonas':
        return [(m - 1.9, m + 1.9)]
    P = 'PiedraIglesia'
    for s in (-1, 1):
        c.pilastra(P, m + s * 1.35, 0, 4.1, .55, sal=.3)
        c.silueta(P, [(m + s * .8, 4.6), (m + s * 1.75, 4.6), (m + s * 1.45, 5.4), (m + s * 1.6, 6.1), (m + s * .8, 6.5)][::s], 0, .22, False)
    c.vano('Hueco', m, .05, 1.7, 3.3, None, P, .2, .24)
    c.bloque(P, m - 1.8, m + 1.8, 4.0, 4.55, 0, .5)
    c.vano('Vidrio', m, 4.65, 1.3, 1.9, None, P, .2, .2, carp='MarcoBlanco')
    c.silueta(P, [(m - 1.6, 6.6), (m + 1.6, 6.6), (m + 1.25, 7.0), (m + .5, 7.15), (m, 7.6), (m - .5, 7.15), (m - 1.25, 7.0)], 0, .34, False)
    c.vano('Vidrio', m, 8.1, 1.4, 1.4, None, 'MarcoBlanco', .13, .09, carp='MarcoBlanco')


def ac_mutual(c, e, H, modo):
    if modo == 'zonas':
        return
    o = ochavo(e)
    m = o.L / 2
    o.vano('Hueco', m, .05, 2.4, 3.3, 'punto', 'PiedraIglesia', .45, .22, q=.08)
    balcon(o, m - 1.7, m + 1.7, 4.55, 2, 'Almagre', True)
    for t in (m - .8, m + .8):
        o.vano('Vidrio', t, 5.1, 1.1, 1.7, None, 'Almagre', .1, .08)
    # Cuarto piso retranqueado con su propio tejado
    x, y = o.P(m, 0, -5.2)[:2]
    q = [(x + 3 * cos(a), y + 3 * sin(a)) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
    q = limpiar(q)
    for a, b in zip(q, q[1:] + q[:1]):
        k = Cara(b, a)
        k.muro('MuroCrema', 0, k.L, H, H + 2.6)
        k.vano('Vidrio', k.L / 2, H + 1.2, 1.3, 1.0, None, 'Almagre', .1, .08)
        alero(k, H + 2.6, 1, 1, vuelo=.5, fondo=k.L / 2 - .02, pend=.4)


def ac_pasaje(c, e, H, modo):
    m = c.L / 2
    if modo == 'zonas':
        return
    c.vano('Hueco', m, 0, 4.4, 5.6, 'punto', 'Piedra', .5, .16)
    c.bloque('Hormigon', m - .5, m + .5, 5.95, 6.6, 0, .2)
    c.farol(m, 4.3, .3)


def ac_providencia(c, e, H, modo):
    if modo == 'zonas':
        return
    m = c.L / 2
    crestón(c, 'MuroCrema', m, 6.5, H + .85, 1.5, 'MuroOcre')
    for f in (.15, .85):
        crestón(c, 'MuroCrema', c.L * f, 3, H + .85, .8, 'MuroOcre', False)


def ac_moreno(c, e, H, modo):
    if modo == 'zonas':
        return
    o = ochavo(e)
    m, M = o.L / 2, 'MarcoPiedra'
    x, y = o.P(m, 0, -1.6)[:2]
    for t in (m - 2.4, m + 2.4):
        o.pilastra(M, t, 3.9, H - .5, .5, sal=.22)
    o.silueta('MuroCrema', [(m - 2.2, 6.2), (m + 2.2, 6.2), (m + 2.6, 6.8), (m - 2.6, 6.8)], 0, .8)
    o.bloque(M, m - 2.6, m + 2.6, 6.8, 7.0, 0, .95)
    o.balaustres(M, m - 2.5, m + 2.5, 7.0, .8, .8)
    anillo('MuroCrema', x, y, [(2.5, H + .5), (2.5, H + 1.6), (2.75, H + 1.7), (2.75, H + 1.9), (1.75, H + 2.0), (1.75, H + 3.5)], 8, pi / 8, tapa=False)
    anillo(M, x, y, [(1.75, H + 3.5), (2.05, H + 3.65), (2.05, H + 3.85), (1.7, H + 3.95), (1.5, H + 4.6), (1.0, H + 5.2), (.45, H + 5.5), (.45, H + 6.1), (.6, H + 6.2), (.3, H + 6.5), (.06, H + 7.2), (.01, H + 7.2)], 8, pi / 8, tapa=False)
    for i in range(8):
        g = i * pi / 4
        a = lambda d: (x + 1.64 * cos(g) - d * sin(g), y + 1.64 * sin(g) + d * cos(g))
        k = Cara(a(.5), a(-.5))
        if (k.n[0] * cos(g) + k.n[1] * sin(g)) < 0:
            k = Cara(a(-.5), a(.5))
        k.vano('Hueco', k.L / 2, H + 2.2, .6, 1.1, 'punto', M, .12, .08)


def ac_buhardillas(c, e, H, modo):
    if modo == 'zonas':
        return
    n = max(2, int(c.L / 4))
    for i in range(n):
        t = c.L * (i + .5) / n
        c.bloque('MuroCrema', t - .75, t + .75, H + .3, H + 1.7, -1.9, -.1)
        c.vano('Vidrio', t, H + .6, .9, .95, None, 'MarcoBlanco', .1, .06, q=-.1)
        c.silueta('Teja', [(t - 1, H + 1.7), (t + 1, H + 1.7), (t, H + 2.35)], -2.2, .05)


def ac_bancoestado(c, e, H, modo):
    if modo == 'zonas':
        return
    o = ochavo(e)
    m, M = o.L / 2, 'MarcoPiedra'
    for s in (-1, 1):
        o.pilastra(M, m + s * 1.65, 0, 3.7, .55, sal=.36)
        o.pilastra(M, m + s * (o.L / 2 - .45), 1.0, H - .5, .7, sal=.24)
        o.silueta(M, [(m + s * .5, 4.25), (m + s * 2.2, 4.25), (m + s * 2.2, 4.6), (m + s * 1.3, 5.0), (m + s * .75, 5.6), (m + s * .5, 5.3)][::s], 0, .42, False)
        o.farol(m + s * 2.5, 2.8)
    o.vano('MaderaBarniz', m, .1, 2.2, 3.4, 'rebajado', M, .3, .3)
    o.cornisa(M, m - 2.1, m + 2.1, 3.85, .4, .45)
    o.bloque('LetreroVerde', m - 1.05, m + 1.05, 2.85, 3.3, .1, .22)
    texto(o, 'BancoEstado', m, 3.08, .25, 24)
    o.vano('Vidrio', m, 5.7, 1.2, 2.1, None, M, .24, .16, carp='Madera')
    crestón(o, M, m, 4.6, H + .85, 2.6, 'MuroBlanco')
    o.silueta(M, [(m + .5 * cos(i * pi / 10), H + 2.2 + .72 * sin(i * pi / 10)) for i in range(20)], .06, .2, False)
    o.silueta('Letrero', [(m + .34 * cos(i * pi / 10), H + 2.2 + .54 * sin(i * pi / 10)) for i in range(20)], .2, .24, False)
    torno(M, o.P(m, H + 3.4, -.1), (0, 0, 1), [(.5, 0), (.34, .12), (.28, .4), (.42, .5), (.3, .75), (.12, .95), (.16, 1.1), (.001, 1.5)], 12)
    bandera(*o.P(m + 3.4, H + .9, -.1), 5, o.g + .4, 2.2)


def ac_creston(c, e, H, modo):
    if modo == 'zonas':
        return
    m = c.L / 2
    c.bloque('MuroTerracota', m - 1.9, m + 1.9, H + .85, H + 1.7, -.3, .12)
    c.bloque('MuroCrema', m - 2.1, m + 2.1, H + 1.7, H + 1.9, -.4, .26)
    c.bloque('MuroTerracota', m - 1.2, m + 1.2, H + 1.9, H + 2.25, -.3, .12)
    for i in range(7):
        c.bloque('MuroCrema', m - 1.7 + i * .55, m - 1.55 + i * .55, H + 1.0, H + 1.6, .1, .2)


def ac_berlin(c, e, H, modo):
    m = c.L * .5
    if modo == 'zonas':
        return
    crestón(c, 'MuroCrema', m, 5.6, H + 1.05, 1.15, 'MarcoBlanco')
    c.bloque('Almagre', .2, c.L - .2, 4.0, 4.18, 0, .7)
    texto(c, 'HOTEL  BERLIN', m, 4.55, .16, 52)


def ac_juzgado(c, e, H, modo):
    m = 2.3
    if modo == 'zonas':
        return [(0, 4.2)]
    A = 'Almagre'
    c.vano('Puerta', m, .1, 1.7, 3.1, 'punto', A, .4, .3)
    balcon(c, m - 1.4, m + 1.4, 4.9, 1, A, False)
    c.vano('Vidrio', m, 5.0, 1.3, 2.0, None, A, .2, .12)
    crestón(c, 'MuroBlanco', m, 4.2, H + .85, 1.7, A)
    for t in (m - 1.9, m + 1.9):
        c.pinaculo(A, t, H + 1.35, 1, -.1)
    crestón(c, 'MuroBlanco', c.L - 2.4, 3, H + .85, 1.0, A, False)


def ac_octogono(c, e, H, modo):
    if modo == 'zonas':
        return
    caras = e['_calle'] + e['_patio']
    lej = max(caras, key=lambda k: k.L)
    for o in caras:
        if o.L < 5:
            continue
        m, M = o.L / 2, 'MuroOcre'
        for z in (2.3, 3.3, 4.3, 5.3):
            o.bloque(M, 0, o.L, z, z + .42, 0, .05)
        for s in (-1, 1):
            o.bloque('MuroCrema', m + s * 1.72 - .25, m + s * 1.72 + .25, 1.98, 6.0, 0, .2)
            o.columna('MarcoBlanco', m + s * .72, 1.98, 4.0, .16, .28)
        if o is e['_frente']:
            o.vano('Vidrio', m, .1, 2.0, 3.6, None, 'Metal', .2, .32, hojas=2, carp='Metal')
            for k in range(6):
                o.bloque('Hormigon', m - 2.0, m + 2.0, -1.2, .32 * (6 - k) - .3, .1, .45 + k * .34)
        for t, w in ((m - 1.2, .6), (m, 1.05), (m + 1.2, .6)):
            o.vano('Vidrio', t, 2.1, w, 3.7, None, 'MarcoBlanco', .08, .1, hojas=2, cuadros=3, carp='Madera', reja=False)
            for i in range(int(w / .16)):
                tubo('FaroRojo', o.P(t - w / 2 + .08 + i * .16, 2.1, .17), o.P(t - w / 2 + .08 + i * .16, 5.7, .17), .014, lados=3)
        o.cornisa('MarcoBlanco', m - 2.1, m + 2.1, 6.0, .3, .4)
        if o.L > 6:
            r = [(m + 1.8 * cos(i * pi / 12), 6.3 + .7 * sin(i * pi / 12)) for i in range(13)]
            o.silueta(M, r, 0, .22, False)
            for a, b in zip(r, r[1:]):
                tubo('MarcoBlanco', o.P(*a, .24), o.P(*b, .24), .09, lados=6)


def ac_ripley(c, e, H, modo):
    if modo == 'zonas':
        return
    x, y, r = -7.6, 278.0, 6.6                 # rotonda de la esquina
    M, B = 'MuroOcre', 'MuroCrema'
    anillo(M, x, y, [(r, -1.5), (r, H + 1.8)], 48, tapa=False)
    for z, a in ((4.6, .35), (8.2, .22), (H + 1.0, .3)):
        anillo(B, x, y, [(r, z), (r + a, z + .12), (r + a, z + .42), (r, z + .5)], 48, tapa=False)
    anillo(B, x, y, [(r, H + 1.8), (r + .35, H + 1.95), (r + .35, H + 2.3), (r + .75, H + 2.6), (r + .75, H + 2.95), (r - .2, H + 3.1), (r * .5, H + 4.0), (.4, H + 4.5), (.3, H + 5.0), (.01, H + 5.4)], 48, tapa=False)
    for i in range(48):
        g = i * pi / 24
        k = (x + (r + .5) * cos(g), y + (r + .5) * sin(g))
        a = Cara((k[0] + .16 * sin(g), k[1] - .16 * cos(g)), (k[0] - .16 * sin(g), k[1] + .16 * cos(g)))
        a.bloque(B, 0, a.L, H + 2.35, H + 2.6, -.2, .12)
    for i in range(14):
        g = pi * .22 + i * pi / 9
        w = .92
        p = [(x + (r + .04) * cos(g + s * w / r), y + (r + .04) * sin(g + s * w / r)) for s in (1, -1)]
        a = Cara(*p)
        if a.n[0] * cos(g) + a.n[1] * sin(g) < 0:
            a = Cara(*p[::-1])
        if ciudad.hay_edificio(*a.P(a.L / 2, 0, 2.2)[:2]):
            continue
        a.vano('Vidrio', a.L / 2, 5.4, 1.6, H - 5.0, None, B, .14, .16, hojas=2, cuadros=5, alf=False)
        a.vano('Vidrio', a.L / 2, .1, 1.7, 3.9, None, 'Metal', .08, .1, hojas=2, cuadros=2, carp='Metal', alf=False)


def ac_club(c, e, H, modo):
    if modo == 'zonas':
        return
    o = ochavo(e)
    m, M = o.L / 2, 'MarcoBlanco'
    for s in (-1, 1):
        o.columna(M, m + s * 1.75, .1, 4.7, .27, .75)
        o.pilastra(M, m + s * 1.75, .1, 4.8, .6, sal=.2)
    o.bloque(M, m - 2.4, m + 2.4, 4.8, 5.4, 0, 1.15)
    o.cornisa(M, m - 2.4, m + 2.4, 5.4, .35, .4, .9)
    o.vano('MaderaBarniz', m, .1, 1.7, 4.0, 'punto', M, .3, .22)
    texto(o, 'CLUB SOCIAL', m, 5.1, 1.2, 22, 1)
    for k in range(2):
        o.bloque('Hormigon', m - 2.5 + k * .2, m + 2.5 - k * .2, -.5, .02 + .12 * k, 0, 1.5 - k * .35)


def ac_maria_elena(c, e, H, modo):
    if modo == 'zonas':
        return
    for o in e['_calle']:
        if o.L < 12:
            continue
        for t in ((3.6, o.L - 3.6) if o.L > 18 else (o.L / 2,)):
            for z0, w in ((7.8, 5.4),):        # gran medio punto que une dos pisos
                o.bloque('MuroOcre', t - 3.4, t + 3.4, 4.4, H + 1.5, 0, .5)
                o.bloque('MuroCrema', t - 3.5, t + 3.5, H + 1.5, H + 1.75, -.3, .7)
                o.vano('Vidrio', t, z0, w, 4.6, 'punto', 'MuroCrema', .3, .14, q=.5, hojas=4, cuadros=2, carp='Metal')
                for s in (-.55, .55):
                    tubo('MuroOcre', o.P(t + s * 1.6, z0, .72), o.P(t + s * 1.6, z0 + 4.0, .72), .2, lados=10)
                o.bloque('MuroCrema', t - 2.9, t + 2.9, z0 - .35, z0, .5, .95)
                o.balaustres('MuroOcre', t - 2.8, t + 2.8, z0, .8, .85, .3, .14)
    # Pirámide vidriada sobre el patio
    x, y, a = 82.0, 442.0, 6.2
    q = [(x + a * i, y + a * j) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for s, t in zip(q, q[1:] + q[:1]):
        k = Cara(t, s)
        k.muro('MarcoBlanco', 0, k.L, H, H + 1.6)
        for i in range(6):
            k.vano('Vidrio', k.L * (i + .5) / 6, H + .4, 1.6, .9, None, 'MarcoBlanco', .06, .05, hojas=1, cuadros=1, alf=False)
        faldon('Zinc', (*t, H + 1.6), (*s, H + 1.6), (x, y, H + 6.2), (x, y, H + 6.2))


def ac_anastassiou(c, e, H, modo):
    m = c.L / 2
    if modo == 'zonas':
        return
    M = 'MarcoBlanco'
    c.bloque('MuroBlanco', m - 1.35, m + 1.35, 3.9, 6.4, 0, .75)          # bow window
    c.silueta('MuroBlanco', [(m - .9, 3.3), (m + .9, 3.3), (m + 1.35, 3.9), (m - 1.35, 3.9)], 0, .5)
    c.vano('Vidrio', m, 4.7, 2.2, 1.45, None, M, .1, .08, q=.75, hojas=4, cuadros=2, carp=M)
    c.balaustres(M, m - 1.2, m + 1.2, 3.95, .6, .78, .2, .1)
    c.bloque(M, m - 1.5, m + 1.5, 6.4, 6.55, 0, .9)
    for i in range(9):
        t = c.L * (i + .5) / 9
        elipsoide(M, c.P(t, H - 1.0, .02), .1, .1, .11, n=8)


def ac_buganvilia(c, e, H, modo):
    if modo == 'zonas':
        return
    enredadera(c, 1.0, min(c.L - 1, 6), .2, 4.2, .5)


ACENTOS = {k[3:]: v for k, v in list(globals().items()) if k.startswith('ac_')}
ACENTOS['crestón'] = ac_creston


def enredadera(c, t0, t1, z0, z1, q=.3, n=None, flor='FlorBuganvilia'):
    """Mata de buganvilia: hojas y brácteas sueltas sobre un volumen irregular."""
    n = n or int((t1 - t0) * (z1 - z0) * 46)
    h = lambda i, k: (sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1
    for i in range(n):
        a, b = h(i, 1), h(i, 2)
        t, z = t0 + (t1 - t0) * a, z0 + (z1 - z0) * b
        s = q + .55 * h(i, 3) * (1 - (2 * a - 1) ** 2 * .6)
        r = .09 + .09 * h(i, 4)
        g, d = h(i, 5) * 2 * pi, h(i, 6) * 1.6 - .8
        P = [c.P(t + r * cos(g + k * pi / 2), z + r * sin(g + k * pi / 2), s + r * d * cos(k * pi / 2)) for k in range(4)]
        quad(flor if h(i, 7) < .62 else ('Hoja', 'HojaClara')[i % 2], *P, c.N)
    for k in range(3):
        x = (t0 + t1) / 2 + (k - 1) * .25
        tubo('Corteza', c.P(x, 0, .2), c.P(x + (k - 1) * .8, z1 * .7, q), .07, .03, 6)


# ================================================================ construcción
def todas(rot):
    """Levanta el catálogo completo. Se llama después de ciudad.preparar y de trazar las calles."""
    hechos = {}
    for E in ciudad.edif:
        e = CATALOGO.get(E['id'])
        if not e:
            continue
        e = dict(e)
        p = limpiar(E['p'], .12)
        ant = nivel(base_de(p, .0) if len(p) < 9 else base_de(p, .0))
        k0 = base_de(p, .0)
        grupo('Fachada_%s' % ('A' if E['c'][0] < -5 else 'B' if E['c'][0] < 62 else 'C' if E['c'][0] < 150 else 'D'))
        H = sum(e['pisos'])
        C = [Cara(b, a) for a, b in zip(p, p[1:] + p[:1])]
        T = [tipo(c, E['i']) for c in C]
        if e.get('todas'):                       # misma fachada también hacia los costados abiertos
            T = ['calle' if t == 'patio' and c.L > 3 else t for c, t in zip(C, T)]
        giro = []                                # tangente de media esquina en cada vértice p[i]
        for i in range(len(p)):
            a, b, d = p[i - 1], p[i], p[(i + 1) % len(p)]
            g = math.atan2((b[0] - a[0]) * (d[1] - b[1]) - (b[1] - a[1]) * (d[0] - b[0]), (b[0] - a[0]) * (d[0] - b[0]) + (b[1] - a[1]) * (d[1] - b[1]))
            giro.append(tan(g / 2) if abs(g) < 2.4 else 0)
        e['_calle'] = [c for c, t in zip(C, T) if t == 'calle']
        e['_patio'] = [c for c, t in zip(C, T) if t == 'patio']
        largas = [c for c in e['_calle'] if c.L > 5] or e['_calle'] or C
        x0 = {'Los Carrera': 110, 'Matta': 240, 'Balmaceda': -25}.get(next((k for k in ('Los Carrera', 'Matta', 'Balmaceda') if e['dir'].startswith(k)), ''))
        cx, cy = E['c']
        if x0 is not None:                       # fachada principal: la que mira a la calle de la dirección
            e['_frente'] = max(largas, key=lambda c: c.n[0] * (x0 - cx) / abs(x0 - cx or 1))
        else:
            s = 1 if cy < 290 or 380 < cy < 415 else -1
            e['_frente'] = max(largas, key=lambda c: c.n[1] * s * 2 + c.L * .01)
        n = len(p)
        for i, (c, t) in enumerate(zip(C, T)):
            c.muro(e['muro'], 0, c.L, -2.2, H)
            if t == 'calle':
                sig = T[(i + 1) % n] == 'calle'
                prv = T[i - 1] == 'calle'
                cara_de_calle(c, e, H, giro[(i + 1) % n] if sig else None, giro[i] if prv else None)
            else:
                c.bloque(e['muro'], 0, c.L, H, H + .5, -.2, 0)
                if t == 'patio':
                    m = max(1, int(c.L / 4))
                    z = 0
                    for h in e['pisos']:
                        for j in range(m):
                            if c.L > 3:
                                c.vano('Vidrio', c.L * (j + .5) / m, z + 1, 1.1, 1.3, None, 'MarcoBlanco', .1, .06, carp='MetalClaro')
                        z += h
        losa('TechoGris', p, H + .02)
        antes = len(rotulos)
        if e.get('ac'):
            ACENTOS[e['ac']](e['_frente'], e, H, 'obra')
        for r in rotulos[antes:]:
            r[3] += k0
        nivel(ant)
        E.update(H=H, est='catalogo', det=2, muro=e['muro'])
        hechos[E['id']] = T.count('calle')
    rot.extend(rotulos)
    print('fachadas de catálogo', len(hechos), 'de', len(CATALOGO), 'faltan', [CATALOGO[k]['nom'] for k in CATALOGO if k not in hechos],
          'sin frente a la calle', [CATALOGO[k]['nom'] for k, v in hechos.items() if not v])
