"""Ejecutar en el Python de Unreal. Importa texturas y crea los materiales de /Game/LaSerena/Faro."""
import asyncio
import json
import pathlib
import unreal as u

lib = u.EditorAssetLibrary
mel = u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
MP = u.MaterialProperty
BASE = '/Game/LaSerena/Faro'
proy = pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
raiz = proy.parent.parent

# ------------------------------------------------ texturas
tareas = []
for f in sorted((proy / 'SourceArt/Faro/Texturas').glob('*.png')):
    tareas.append((f, f.stem))
for n in ('Asphalt', 'Sidewalk', 'Grass', 'GroundBase', 'RoofTile', 'WallWhite', 'Stone', 'TreeTrunk'):
    tareas.append((raiz / 'LaSerena/Texturas' / (n + '.png'), 'T_AF_' + n))
PH = proy / 'SourceArt/PolyHaven'
for f in sorted((PH / 'Texturas').glob('*.jpg')):
    tareas.append((f, 'T_AF_' + f.stem[5:]))
imp = []
for f, n in tareas:
    if lib.does_asset_exist(BASE + '/Texturas/' + n):
        continue
    t = u.AssetImportTask()
    t.filename, t.destination_path, t.destination_name = str(f), BASE + '/Texturas', n
    t.automated, t.save = True, True
    imp.append(t)
if imp:
    tools.import_asset_tasks(imp)
for f, n in tareas:
    if n.endswith('_N'):
        t = lib.load_asset(BASE + '/Texturas/' + n)
        t.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property('srgb', False)
        lib.save_loaded_asset(t, False)
    elif n.endswith('_R'):
        t = lib.load_asset(BASE + '/Texturas/' + n)
        t.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_MASKS)
        t.set_editor_property('srgb', False)
        lib.save_loaded_asset(t, False)
T = lambda n: lib.load_asset(BASE + '/Texturas/T_AF_' + n)
await asyncio.sleep(0)


def nuevo(nombre):
    p = BASE + '/Materiales/' + nombre
    if lib.does_asset_exist(p):
        m = lib.load_asset(p)
        mel.delete_all_material_expressions(m)
        return m
    return tools.create_asset(nombre, BASE + '/Materiales', u.Material, u.MaterialFactoryNew())


class G:
    """Atajos para construir el grafo."""

    def __init__(s, m):
        s.m, s.y = m, 0

    def n(s, cls, x=-600, **k):
        e = mel.create_material_expression(s.m, getattr(u, 'MaterialExpression' + cls), x, s.y)
        s.y += 130
        for a, v in k.items():
            e.set_editor_property(a, v)
        return e

    def c(s, a, b, pin='', sal=''):
        assert mel.connect_material_expressions(a, sal, b, pin), (a.get_name(), sal, b.get_name(), pin)
        return b

    def op(s, cls, a, b, sa='', sb=''):
        e = s.n(cls, -300)
        s.c(a, e, 'A', sa)
        s.c(b, e, 'B', sb)
        return e

    def esc(s, nombre, v):
        return s.n('ScalarParameter', -900, parameter_name=nombre, default_value=v)

    def vec(s, nombre, v):
        return s.n('VectorParameter', -900, parameter_name=nombre, default_value=u.LinearColor(*v))

    def fin(s, e, prop, sal=''):
        assert mel.connect_material_property(e, sal, prop), prop


def maestro(nombre, hoja=False):
    m = nuevo(nombre)
    g = G(m)
    uv = g.op('Divide', g.n('TextureCoordinate', -1200), g.esc('Tamano', 3.0))
    tex = g.n('TextureSampleParameter2D', -700, parameter_name='Textura', texture=T('WallWhite'))
    g.c(uv, tex, 'UVs')
    gris = g.n('Desaturation', -500)
    g.c(tex, gris, '', 'RGB')
    g.c(g.esc('Desaturar', 1.0), gris, 'Fraction')
    # Variación amplia en coordenadas de mundo para romper la repetición
    wp = g.n('WorldPosition', -1500)
    xy = g.n('ComponentMask', -1350, r=True, g=True, b=False, a=False)
    g.c(wp, xy)
    mz = g.n('ComponentMask', -1350, r=False, g=False, b=True, a=False)
    g.c(wp, mz)
    sm = g.op('Add', xy, mz)
    r = g.n('TextureSample', -700, texture=T('Stone'))
    g.c(g.op('Divide', sm, g.n('Constant', -900, r=1730.0)), r, 'UVs')
    r2 = g.n('TextureSample', -700, texture=T('GroundBase'))
    g.c(g.op('Divide', sm, g.n('Constant', -900, r=5210.0)), r2, 'UVs')
    ruido = g.op('Multiply', r, r2, 'G', 'G')
    ruido = g.op('Multiply', ruido, g.n('Constant', -900, r=3.6))
    var = g.n('LinearInterpolate', -200, const_a=1.0)
    g.c(ruido, var, 'B')
    g.c(g.esc('Variacion', .35), var, 'Alpha')
    col = g.op('Multiply', gris, g.vec('Tinte', (1, 1, 1, 1)))
    col = g.op('Multiply', col, var)
    if hoja:
        pr = g.n('PerInstanceRandom', -900)
        l = g.n('LinearInterpolate', -200, const_a=.72, const_b=1.22)
        g.c(pr, l, 'Alpha')
        col = g.op('Multiply', col, l)
    else:
        # Chorreos de lluvia y polvo en los muros: la misma textura estirada en vertical
        es = g.n('Constant2Vector', -900, r=.31, g=.035)
        ch = g.n('TextureSample', -700, texture=T('Stone'))
        g.c(g.op('Multiply', g.n('TextureCoordinate', -1200), es), ch, 'UVs')
        sa = g.n('Saturate', -250)
        g.c(g.op('Multiply', ch, g.n('Constant', -900, r=2.1), 'G'), sa)
        cl = g.n('LinearInterpolate', -200, const_a=1.0)
        g.c(sa, cl, 'B')
        g.c(g.esc('Chorreo', 0.0), cl, 'Alpha')
        col = g.op('Multiply', col, cl)
    g.fin(col, MP.MP_BASE_COLOR)
    rg = g.op('Add', g.esc('Rugosidad', .8), g.op('Multiply', g.op('Subtract', ruido, g.n('Constant', -900, r=1.0)),
                                               g.n('Constant', -900, r=.12)))
    rt = g.n('TextureSampleParameter2D', -700, parameter_name='TexRugosidad', texture=T('white_stucco_R'),
             sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    g.c(uv, rt, 'UVs')
    rm = g.n('LinearInterpolate', -200, const_a=1.0)
    g.c(g.op('Divide', rt, g.esc('MediaRugosidad', .88), 'R'), rm, 'B')
    g.c(g.esc('UsoTexRugosidad', 0.0), rm, 'Alpha')
    g.fin(g.op('Multiply', rg, rm), MP.MP_ROUGHNESS)
    g.fin(g.esc('Metal', 0.0), MP.MP_METALLIC)
    g.fin(g.esc('Especular', .4), MP.MP_SPECULAR)
    nm = g.n('TextureSampleParameter2D', -700, parameter_name='Normal', texture=T('WallWhite_N'),
             sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    g.c(uv, nm, 'UVs')
    fl = g.n('LinearInterpolate', -200)
    g.c(g.n('Constant3Vector', -900, constant=u.LinearColor(0, 0, 1)), fl, 'A')
    g.c(nm, fl, 'B', 'RGB')
    g.c(g.esc('Relieve', 1.0), fl, 'Alpha')
    g.fin(fl, MP.MP_NORMAL)
    g.fin(g.op('Multiply', g.vec('EmisivoColor', (1, .85, .6, 1)), g.esc('Emisivo', 0.0)), MP.MP_EMISSIVE_COLOR)
    if hoja:
        m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        m.set_editor_property('two_sided', True)
        g.fin(g.op('Multiply', col, g.n('Constant', -900, r=.55)), MP.MP_SUBSURFACE_COLOR)
    mel.set_base_material_usage(m, u.MaterialUsage.MATUSAGE_NANITE)
    mel.set_base_material_usage(m, u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    mel.recompile_material(m)
    lib.save_loaded_asset(m, False)
    return m


base = maestro('M_AF_Base')
await asyncio.sleep(0)
hojas = maestro('M_AF_Hojas', True)
await asyncio.sleep(0)

# ------------------------------------------------ mar y espuma
m = nuevo('M_AF_Mar')
g = G(m)
wp = g.n('WorldPosition', -1500)
xy = g.n('ComponentMask', -1350, r=True, g=True, b=False, a=False)
g.c(wp, xy)
suma = None
for esc, vx, vy in ((900.0, -.035, .012), (3100.0, -.012, -.006), (260.0, -.09, .05)):
    p = g.n('Panner', -900, speed_x=vx, speed_y=vy)
    g.c(g.op('Divide', xy, g.n('Constant', -1200, r=esc)), p, 'Coordinate')
    t = g.n('TextureSample', -700, texture=T('Olas_N'), sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    g.c(p, t, 'UVs')
    suma = g.op('Add', suma, t, '', 'RGB') if suma else g.op('Add', t, g.n('Constant', -900, r=0.0), 'RGB')
plana = g.op('Multiply', suma, g.n('Constant3Vector', -900, constant=u.LinearColor(.3, .3, 1)))
nz = g.n('Normalize', -200)
g.c(plana, nz)
g.fin(nz, MP.MP_NORMAL)
fr = g.n('Fresnel', -500, exponent=4.0, base_reflect_fraction=.03)
co = g.n('LinearInterpolate', -200)
g.c(g.n('Constant3Vector', -900, constant=u.LinearColor(.004, .02, .026)), co, 'A')
g.c(g.n('Constant3Vector', -900, constant=u.LinearColor(.012, .035, .045)), co, 'B')
g.c(fr, co, 'Alpha')
g.fin(co, MP.MP_BASE_COLOR)
g.fin(g.n('Constant', -300, r=.07), MP.MP_ROUGHNESS)
g.fin(g.n('Constant', -300, r=.6), MP.MP_SPECULAR)
mel.set_base_material_usage(m, u.MaterialUsage.MATUSAGE_NANITE)
mel.recompile_material(m)
lib.save_loaded_asset(m, False)

m = nuevo('M_AF_Espuma')
m.set_editor_property('blend_mode', u.BlendMode.BLEND_TRANSLUCENT)
g = G(m)
wp = g.n('WorldPosition', -1500)
xy = g.n('ComponentMask', -1350, r=True, g=True, b=False, a=False)
g.c(wp, xy)
capas = []
for esc, vx, vy in ((170.0, -.05, .01), (263.0, -.02, -.02)):
    p = g.n('Panner', -900, speed_x=vx, speed_y=vy)
    g.c(g.op('Divide', xy, g.n('Constant', -1200, r=esc)), p, 'Coordinate')
    t = g.n('TextureSample', -700, texture=T('Olas_N'), sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    g.c(p, t, 'UVs')
    capas.append(t)
k = g.op('Add', capas[0], capas[1], 'R', 'G')
ab = g.n('Abs', -300)
g.c(k, ab)
pw = g.n('OneMinus', -250)
g.c(g.op('Multiply', ab, g.n('Constant', -900, r=2.6)), pw)
sa = g.n('Saturate', -200)
g.c(pw, sa)
po = g.n('Power', -180, const_exponent=1.1)
g.c(sa, po, 'Base')
uv = g.n('TextureCoordinate', -1300)
v = g.n('ComponentMask', -1200, r=False, g=True, b=False, a=False)
g.c(uv, v)
# La espuma se deshilacha hacia los bordes de cada ola: borde = 4v(1-v)
iv = g.n('OneMinus', -1100)
g.c(v, iv)
bo = g.op('Multiply', g.op('Multiply', v, iv), g.n('Constant', -900, r=4.6))
rs = g.n('Saturate', -200)
g.c(g.op('Subtract', g.op('Multiply', g.op('Add', po, g.n('Constant', -900, r=.55)), bo), g.n('Constant', -900, r=.42)), rs)
g.fin(rs, MP.MP_OPACITY)
g.fin(g.n('Constant3Vector', -300, constant=u.LinearColor(.85, .9, .9)), MP.MP_BASE_COLOR)
g.fin(g.n('Constant', -300, r=.6), MP.MP_ROUGHNESS)
mel.recompile_material(m)
lib.save_loaded_asset(m, False)
await asyncio.sleep(0)


def hexa(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return u.LinearColor(*[k / 12.92 if k <= .04045 else ((k + .055) / 1.055) ** 2.4 for k in v], 1)


# nombre: textura, tamaño en m, color, rugosidad, desaturar, relieve, extra
W, ST, GR = 'WallWhite', 'Stone', 'GroundBase'
TABLA = {
    'Asfalto': ('Asphalt', 4, 'b4b2ae', .86, 1, 1), 'Vereda': ('Sidewalk', 2.4, 'dcd0c4', .85, .45, 1),
    'Baldosa': ('Sidewalk', 2.4, 'f0dcc4', .8, .55, 1), 'Solera': (ST, 2, 'b9b5ad', .85, 1, 1),
    'SoleraAmarilla': (ST, 2, 'e0ad3c', .8, 1, 1), 'PinturaBlanca': (W, 1.5, 'e6e4dc', .7, 1, .5),
    'Ciclovia': ('Asphalt', 4, '', .85, 1, 1), 'Pasto': ('Grass', 2.2, 'a9a878', .95, .35, 1),
    'Tierra': (GR, 5, 'e8d8bd', .97, .3, 1), 'Arena': (GR, 4, 'fff0d6', .97, .3, 1),
    'ArenaHumeda': (GR, 5, 'a8967c', .38, .5, .5), 'Cerro': (GR, 260, '8f7d66', 1, .3, .6),
    'Cancha': (GR, 6, 'b0683f', .9, 1, .4), 'AguaQuieta': (W, 4, '2f7f90', .08, 1, .2),
    'MuroBlanco': (W, 3, 'f1ece1', .9, 1, 1), 'MuroCrema': (W, 3, 'ecd9ae', .9, 1, 1),
    'MuroOcre': (W, 3, 'd3a45e', .9, 1, 1), 'MuroTerracota': (W, 3, 'b8583f', .9, 1, 1),
    'MuroGris': (W, 3, 'b9b7b0', .9, 1, 1), 'Zocalo': (ST, 2, '86796c', .9, 1, 1),
    'Teja': ('RoofTile', 1.9, 'd9a98f', .85, .1, 1), 'TechoGris': ('Asphalt', 5, 'ffffff', .92, 1, 1),
    'MarcoBlanco': (W, 2, 'f3f0e8', .7, 1, .5), 'Vidrio': (W, 9, '1c2a33', .06, 1, .05),
    'VidrioLinterna': (W, 9, '6f8d96', .05, 1, 0), 'Metal': (W, 1, '34383b', .42, 1, .3, dict(Metal=.8)),
    'MetalClaro': (W, 1, 'a9aeb0', .38, 1, .3, dict(Metal=.85)), 'Madera': ('TreeTrunk', 1.2, 'c08d62', .7, .5, .5),
    'Hormigon': (ST, 3, 'aca79d', .9, 1, 1), 'Piedra': (ST, 1.6, 'a5988a', .88, 1, 1),
    'Roca': (ST, 1.8, '6d675f', .92, 1, 1.0), 'Marmol': (ST, 2.4, 'f3f0ea', .32, 1, .3),
    'Bronce': (W, 1, '6b4a2c', .42, 1, .4, dict(Metal=.9)), 'CobreOscuro': (W, 1, '4d3d36', .5, 1, .4, dict(Metal=.6)),
    'HierroViejo': (ST, 1, '3a3431', .62, 1, 1, dict(Metal=.7)), 'Goma': (W, 1, '1d1d1e', .85, 1, .4),
    'FaroBlanco': (W, 3, 'f6f3ec', .85, 1, 1), 'FaroCrema': (W, 3, 'f3ead3', .88, 1, 1),
    'FaroPiedra': (ST, 1.7, 'efe9db', .88, 1, 1), 'FaroRojo': (W, 2, '9c3429', .8, 1, 1),
    'FaroJunta': (W, 2, 'd9b9ab', .9, 1, .3), 'FaroPiso': ('Sidewalk', 2.8, 'cbb9a4', .86, .6, 1),
    'FaroPeldano': (ST, 2, '9a5a48', .85, 1, 1), 'CortezaPalma': ('TreeTrunk', 1.1, 'c4b096', .95, .8, 1),
    'Corteza': ('TreeTrunk', 1.0, 'b09a86', .95, .6, 1),
    'PinturaRoja': (W, 5, 'a11d1a', .22, 1, 0), 'PinturaGris': (W, 5, '70767b', .22, 1, 0, dict(Metal=.4)),
    'PinturaAutoBlanca': (W, 5, 'eeeeea', .22, 1, 0), 'PinturaAzul': (W, 5, '1f3f70', .22, 1, 0),
    'Azul': (W, 2, '2d5fa8', .5, 1, 0), 'Verde': (W, 2, '14653f', .5, 1, 0), 'LenteApagada': (W, 1, '2b2320', .3, 1, 0),
    'Roja': (W, 1, 'b01812', .3, 1, 0, dict(Emisivo=.4)), 'SenalVerde': (W, 1, '1fcf70', .3, 1, 0, dict(Emisivo=6)),
    'Lampara': (W, 1, 'fff4dc', .3, 1, 0, dict(Emisivo=3)),
}
TABLA.update({
    'PlasticoNegro': (W, 1, '15161a', .5, 1, 0), 'Neumatico': (W, .6, '1b1b1c', .9, 1, .3), 'Llanta': (W, 1, 'b4b8bc', .28, 1, 0, dict(Metal=.95)),
    'Foco': (W, 1, 'aeb6ba', .12, 1, 0, dict(Metal=.85, Especular=1)), 'FocoRojo': (W, 1, '6e0605', .06, 1, 0, dict(Especular=1)),
    'Ambar': (W, 1, 'd9780f', .12, 1, 0), 'Chasis': (W, 1, '1d1f22', .38, 1, 0, dict(Metal=.6)), 'Cuero': (W, 1, '17151a', .62, 1, .4),
    'FranjaMicro': (W, 5, '1d6f8f', .25, 1, 0), 'VidrioAuto': (W, 9, '07090a', .03, 1, 0, dict(Especular=1)),
    'Letrero': (W, 3, 'e8e4d8', .45, 1, 0), 'LetreroAzul': (W, 3, '20508c', .45, 1, 0), 'LetreroRojo': (W, 3, 'a3221c', .45, 1, 0),
    'LetreroVerde': (W, 3, '1f6b40', .45, 1, 0), 'Porton': (W, 2, '4c4a46', .6, 1, .4, dict(Metal=.4)), 'Riel': (W, 1, '6b5a4d', .5, 1, .3, dict(Metal=.8)),
    'Balasto': (ST, 1.2, '7d7468', .95, 1, 1)})
TABLA.update({      # casco histórico
    'BanderaAzul': (W, 2, '1c3f8f', .75, 1, .4), 'BanderaRoja': (W, 2, 'c8202a', .75, 1, .4), 'LonaCrema': (W, 1.5, 'ece3cd', .85, 1, .6),
    'Celeste': (W, 2, '79bcc4', .35, 1, .3), 'Chorro': (W, 1, 'e6f2f5', .08, 1, 0, dict(Especular=1, Emisivo=.12)), 'Hueco': (W, 2, '0b0a0a', .95, 1, 0),
    'FlorRoja': (W, 1, 'c0282f', .7, 1, 0), 'FlorLila': (W, 1, '8d7cc4', .7, 1, 0), 'FlorAmarilla': (W, 1, 'e3b02c', .7, 1, 0),
    'FlorBuganvilia': (W, 1, '9b2f9e', .7, 1, 0)})
TABLA['Ciclovia'] = ('Asphalt', 4, 'd98f7c', .85, 1, 1)
HOJAS = {'Hoja': '53683a', 'HojaClara': '76854a', 'HojaPalma': '667a45', 'HojaSeca': '9a8a5c', 'HojaPino': '3d5236'}


def instancia(nombre, padre):
    p = BASE + '/Materiales/MI_' + nombre
    mi = lib.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset(
        'MI_' + nombre, BASE + '/Materiales', u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, padre)
    return mi


# Las texturas oscuras se compensan para que el tinte sea el color final aproximado.
GAN = {'Asphalt': 1.25, 'Sidewalk': 1.7, 'Grass': 1.9, 'GroundBase': 2.6, 'RoofTile': 1.5, 'WallWhite': 1.12,
       'Stone': 1.4, 'TreeTrunk': 2.6}
for n, v in TABLA.items():
    tex, tam, c, rug, des, rel = v[:6]
    mi = instancia(n, base)
    mel.set_material_instance_texture_parameter_value(mi, 'Textura', T(tex))
    mel.set_material_instance_texture_parameter_value(mi, 'Normal', T(tex + '_N'))
    k, a = hexa(c), GAN[tex]
    mel.set_material_instance_vector_parameter_value(mi, 'Tinte', u.LinearColor(k.r * a, k.g * a, k.b * a, 1))
    d = dict(Tamano=tam, Rugosidad=rug, Desaturar=des, Relieve=rel)
    if rug < .4 or n.startswith('Pintura'):
        d['Variacion'] = .08
    d.update(v[6] if len(v) > 6 else {})
    for a, b in d.items():
        mel.set_material_instance_scalar_parameter_value(mi, a, float(b))
    mel.update_material_instance(mi)
    lib.save_loaded_asset(mi, False)
for n, c in HOJAS.items():
    mi = instancia(n, hojas)
    k = hexa(c)
    mel.set_material_instance_vector_parameter_value(mi, 'Tinte', k)
    for a, b in dict(Tamano=1.0, Rugosidad=.62, Relieve=0.0, Variacion=.25).items():
        mel.set_material_instance_scalar_parameter_value(mi, a, b)
    mel.update_material_instance(mi)
    lib.save_loaded_asset(mi, False)
# ------------------------------------------------ superficies fotográficas (Poly Haven, CC0)
# nombre: textura, tamaño en m, color medio final, rugosidad, desaturar, relieve, variación
FOTO = {
    'Asfalto': ('asphalt_02', 5, '6f6e6b', .93, .8, 1, .55), 'Ciclovia': ('asphalt_04', 5, '96604f', .9, 1, .7, .4),
    'TechoGris': ('grey_plaster_02', 7, '85827b', .92, .8, .5, .5), 'Puerta': ('white_stucco', 1.5, '4e3022', .5, 1, .3, .35), 'Vereda': ('rectangular_paving', 3.2, 'a3948a', .88, .55, .9, .45),
    'Baldosa': ('rectangular_paving', 3.2, 'b0988a', .85, .5, .9, .4), 'FaroPiso': ('rectangular_paving', 3.2, 'b8a28c', .86, .4, .9, .4),
    'Pasto': ('leafy_grass', 2.6, '5c6236', .95, .35, 1, .55), 'Patio': ('dirt_aerial_03', 6, '8d8374', .96, .55, .8, .4),
    'Zinc': ('corrugated_iron_02', 2.6, '8e908f', .5, .8, 1, .55), 'ZincOxido': ('worn_corrugated_iron', 2.6, '8a7467', .7, .1, 1, .6),
    'ZincRojo': ('corrugated_iron_02', 2.6, '743c30', .6, 1, 1, .5), 'Cultivo': ('farm_furrows', 4, '5e5a3a', .97, .3, 1, .5),
    'MuroAdobe': ('painted_plaster_wall', 3, 'd0c2a4', .92, .7, .9, .3), 'MuroCeleste': ('painted_plaster_wall', 3, '9db4ba', .92, 1, .9, .3),
    'Arena': ('aerial_beach_01', 7, '9d8d77', .97, .35, .9, .4), 'ArenaHumeda': ('coast_sand_01', 6, '5e5347', .4, .3, .5, .35),
    'Solera': ('brushed_concrete', 2, 'b1aca1', .88, .7, .7, .4), 'SoleraAmarilla': ('brushed_concrete', 2, 'd6a337', .8, 1, .7, .5),
    'MuroBlanco': ('white_stucco', 2.2, 'e2dccf', .9, .6, 1, .3), 'MuroCrema': ('white_stucco', 2.2, 'd8c59e', .9, .6, 1, .32),
    'MuroOcre': ('painted_plaster_wall', 3, 'c0a070', .9, .8, .9, .3), 'MuroTerracota': ('painted_plaster_wall', 3, '96544a', .88, .8, .9, .3),
    'MuroGris': ('painted_plaster_wall', 3, 'b4b1a9', .9, .7, .9, .35), 'Zocalo': ('concrete_wall_006', 2.4, '8d6a5c', .9, .8, .9, .4),
    'Teja': ('clay_roof_tiles_02', 2.4, '87584a', .9, .45, 1, .7), 'Hormigon': ('concrete_wall_006', 3, 'a5a096', .9, .7, .9, .45),
    'Marmol': ('white_stucco', 1.4, 'e9e5dc', .42, .4, .35, .3), 'Piedra': ('concrete_wall_006', 1.8, 'a89c8d', .88, .5, 1, .4),
    'FaroBlanco': ('white_stucco', 2.4, 'f0ece2', .86, .6, 1, .2), 'FaroCrema': ('white_stucco', 2.4, 'ece1c6', .88, .6, 1, .25),
    'FaroPiedra': ('painted_plaster_wall', 2.4, 'e6decd', .88, .7, 1, .3), 'FaroRojo': ('painted_plaster_wall', 2.4, '9b3528', .82, .9, .8, .25),
    'PiedraCatedral': ('sandstone_blocks_08', 3.4, 'b7a68d', .92, .55, 1.2, .45), 'PiedraIglesia': ('white_sandstone_blocks_02', 2.8, 'b0a48f', .93, .35, 1, .45),
    'PiedraRosa': ('sandstone_blocks_08', 2.8, 'ab8b76', .92, .4, 1, .4), 'MarcoPiedra': ('white_stucco', 2, 'c9c2b2', .9, .5, 1, .45),
    'BaldosaRoja': ('square_tiles_03', 1.5, '936b60', .5, .55, 1, .4), 'MaderaBarniz': ('oak_wood_planks', 1.4, '8a5426', .5, .2, .6, .4),
    'Almagre': ('painted_plaster_wall', 2.4, '96392a', .8, .9, .6, .25), 'AmarilloOdeon': ('white_stucco', 2.2, 'd8cb94', .85, .7, .7, .3),
    'MuroMenta': ('white_stucco', 2.4, 'c3cbae', .9, .7, 1, .3), 'MuroAmarillo': ('white_stucco', 2.4, 'd0b469', .9, .7, 1, .32),
    'MuroRosado': ('white_stucco', 2.4, 'd9c9c3', .9, .7, 1, .3), 'HormigonPileta': ('brushed_concrete', 2.6, '9b978d', .92, .7, 1, .5),
    'PiedraGranito': ('brushed_concrete', 2.2, '8e8b86', .75, .9, .8, .4),
    'MuroIntendencia': ('white_stucco', 2.6, 'cbb591', .9, .6, 1, .35), 'MuroTeja': ('painted_plaster_wall', 3, '9e6a5c', .9, .8, .9, .35),
    'Corteza': ('bark_brown_02', 1.1, '7d6a58', .95, .4, 1.2, .3), 'CortezaPalma': ('palm_tree_bark', 1.6, '94836d', .95, .4, 1.2, .3),
}
medias = json.loads((PH / 'medias.json').read_text())
for n, (tex, tam, c, rug, des, rel, var) in FOTO.items():
    mi = instancia(n, base)
    for p, q in (('Textura', '_D'), ('Normal', '_N'), ('TexRugosidad', '_R')):
        mel.set_material_instance_texture_parameter_value(mi, p, T(tex + q))
    k, m = hexa(c), medias[tex + '_D']
    lum = .3 * m[0] + .59 * m[1] + .11 * m[2]
    m = [x + (lum - x) * des for x in m]
    mel.set_material_instance_vector_parameter_value(mi, 'Tinte', u.LinearColor(k.r / m[0], k.g / m[1], k.b / m[2], 1))
    for a, b in dict(Tamano=tam, Rugosidad=rug, Desaturar=des, Relieve=rel, Variacion=var, UsoTexRugosidad=1.0,
                     MediaRugosidad=medias[tex + '_R'][0], Metal=.55 if n.startswith('Zinc') and n != 'ZincRojo' else 0,
                     Chorreo=.42 if n.startswith(('Muro', 'MarcoB', 'Hormigon', 'Zocalo')) else 0).items():
        mel.set_material_instance_scalar_parameter_value(mi, a, float(b))
    mel.update_material_instance(mi)
    lib.save_loaded_asset(mi, False)

# ------------------------------------------------ pintura de auto con barniz
m = nuevo('M_AF_Auto')
m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_CLEAR_COAT)
g = G(m)
g.fin(g.vec('Color', (.8, .8, .8, 1)), MP.MP_BASE_COLOR)
g.fin(g.esc('Metal', .25), MP.MP_METALLIC)
g.fin(g.esc('Rugosidad', .38), MP.MP_ROUGHNESS)
g.fin(g.n('Constant', -300, r=1.0), MP.MP_CUSTOM_DATA0)
g.fin(g.n('Constant', -300, r=.035), MP.MP_CUSTOM_DATA1)
for k in (u.MaterialUsage.MATUSAGE_NANITE, u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES):
    mel.set_base_material_usage(m, k)
mel.recompile_material(m)
lib.save_loaded_asset(m, False)
for n, (c, me) in {'Pintura': ('dfe0de', .05), 'Auto_Blanco': ('e4e4e0', 0), 'Auto_Plata': ('a4a8ab', .7), 'Auto_Grafito': ('3a3d41', .6),
                   'Auto_Negro': ('0c0d0f', .2), 'Auto_Rojo': ('8f1512', .15), 'Auto_Azul': ('16305c', .4), 'Auto_Beige': ('a79b86', .5),
                   'Auto_Verde': ('24402f', .3)}.items():
    mi = instancia(n, m)
    mel.set_material_instance_vector_parameter_value(mi, 'Color', hexa(c))
    mel.set_material_instance_scalar_parameter_value(mi, 'Metal', float(me))
    mel.update_material_instance(mi)
    lib.save_loaded_asset(mi, False)

# ------------------------------------------------ ventanas: cada paño con su propio interior (oscuro o con cortina)
m = nuevo('M_AF_Vidrio')
g = G(m)
fl = g.n('Floor', -1000)
g.c(g.op('Divide', g.n('WorldPosition', -1500), g.n('Constant3Vector', -1400, constant=u.LinearColor(147, 153, 290))), fl)
dp = g.op('DotProduct', fl, g.n('Constant3Vector', -1000, constant=u.LinearColor(12.99, 78.23, 37.72)))
se = g.n('Sine', -700, period=6.2832)
g.c(dp, se)
fr = g.n('Frac', -500)
g.c(g.op('Multiply', se, g.n('Constant', -900, r=437.58)), fr)
po = g.n('Power', -400, const_exponent=3.0)
g.c(fr, po, 'Base')
co = g.n('LinearInterpolate', -200)
g.c(g.n('Constant3Vector', -900, constant=u.LinearColor(.006, .009, .012)), co, 'A')
g.c(g.n('Constant3Vector', -900, constant=u.LinearColor(.3, .26, .2)), co, 'B')
g.c(po, co, 'Alpha')
g.fin(co, MP.MP_BASE_COLOR)
g.fin(g.n('Constant', -300, r=.05), MP.MP_ROUGHNESS)
g.fin(g.n('Constant', -300, r=1.0), MP.MP_SPECULAR)
mel.set_base_material_usage(m, u.MaterialUsage.MATUSAGE_NANITE)
mel.recompile_material(m)
lib.save_loaded_asset(m, False)
mel.set_material_instance_parent(lib.load_asset(BASE + '/Materiales/MI_Vidrio'), m)
lib.save_asset(BASE + '/Materiales/MI_Vidrio', False)

# ------------------------------------------------ sitios eriazos: tierra y maleza mezcladas con ruido de mundo
m = nuevo('M_AF_Suelo')
g = G(m)
tc = g.n('TextureCoordinate', -1300)
wp = g.n('WorldPosition', -1500)
xy = g.n('ComponentMask', -1350, r=True, g=True, b=False, a=False)
g.c(wp, xy)
ma = None
for t, k in (('Stone', 2900.0), ('GroundBase', 11300.0)):
    x = g.n('TextureSample', -900, texture=T(t))
    g.c(g.op('Divide', xy, g.n('Constant', -1200, r=k)), x, 'UVs')
    ma = g.op('Multiply', ma, x, '', 'G') if ma else x
ma = g.op('Multiply', ma, g.n('Constant', -900, r=4.4))
pe = g.n('Power', -500, const_exponent=3.5)
g.c(ma, pe, 'Base')
ma = g.n('Saturate', -400)
g.c(pe, ma)
capas = {}
for t, k, c in (('dirt_aerial_03', 11.0, '786e5e'), ('aerial_grass_rock', 9.0, '5c5539')):
    v = g.op('Divide', tc, g.n('Constant', -1200, r=k))
    d = g.n('TextureSample', -800, texture=T(t + '_D'))
    nn = g.n('TextureSample', -800, texture=T(t + '_N'), sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    g.c(v, d, 'UVs')
    g.c(v, nn, 'UVs')
    h, z = hexa(c), medias[t + '_D']
    # segunda muestra girada y cuatro veces mayor: rompe la cuadrícula al mirar desde lejos
    gi = g.n('ComponentMask', -1250, r=False, g=True, b=False, a=False)
    gu = g.n('ComponentMask', -1250, r=True, g=False, b=False, a=False)
    g.c(tc, gi)
    g.c(tc, gu)
    d2 = g.n('TextureSample', -800, texture=T(t + '_D'))
    g.c(g.op('Divide', g.op('AppendVector', gi, gu), g.n('Constant', -1200, r=k * 4.37)), d2, 'UVs')
    lu = g.op('Multiply', d2, g.n('Constant', -900, r=1 / z[1]), 'G')
    d = g.op('Multiply', d, lu, 'RGB')
    capas[t] = (g.op('Multiply', d, g.n('Constant3Vector', -900, constant=u.LinearColor(h.r / z[0], h.g / z[1], h.b / z[2]))), nn)
A, B = capas.values()
for i, prop in ((0, MP.MP_BASE_COLOR), (1, MP.MP_NORMAL)):
    l = g.n('LinearInterpolate', -200)
    g.c(A[i], l, 'A', 'RGB' if i else '')
    g.c(B[i], l, 'B', 'RGB' if i else '')
    g.c(ma, l, 'Alpha')
    if not i:       # manchas de 40 a 170 m que esconden la repetición de la textura
        f = None
        for t, k in (('GroundBase', 4100.0), ('Stone', 17300.0)):
            x = g.n('TextureSample', -900, texture=T(t))
            g.c(g.op('Divide', xy, g.n('Constant', -1200, r=k)), x, 'UVs')
            f = g.op('Add', f, x, '', 'G') if f else x
        l = g.op('Multiply', l, g.op('Add', g.op('Multiply', f, g.n('Constant', -900, r=.75)), g.n('Constant', -900, r=.42)))
    g.fin(l, prop)
g.fin(g.n('Constant', -300, r=.96), MP.MP_ROUGHNESS)
g.fin(g.n('Constant', -300, r=.2), MP.MP_SPECULAR)
mel.set_base_material_usage(m, u.MaterialUsage.MATUSAGE_NANITE)
mel.recompile_material(m)
lib.save_loaded_asset(m, False)
instancia('Tierra', m)
lib.save_asset(BASE + '/Materiales/MI_Tierra', False)
errores = {n: [str(e) for e in mel.get_material_error_expressions(lib.load_asset(BASE + '/Materiales/' + n))]
           for n in ('M_AF_Base', 'M_AF_Hojas', 'M_AF_Mar', 'M_AF_Espuma', 'M_AF_Auto', 'M_AF_Vidrio', 'M_AF_Suelo')}
[len(lib.list_assets(BASE, True, False)), errores]
