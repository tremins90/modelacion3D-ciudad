"""Ejecutar en el Python de Unreal. Importa los personajes sobre SK_Mannequin y crea sus materiales."""
import asyncio
import pathlib
import unreal as u

lib = u.EditorAssetLibrary
mel = u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
MP = u.MaterialProperty
BASE = '/Game/LaSerena/Personajes'
src = pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'SourceArt/Personajes'
FILTRO = ()  # p. ej. ('SK_LS_Cazador',) para importar solo ese personaje
T = lambda n: lib.load_asset('/Game/LaSerena/Faro/Texturas/T_AF_' + n)

# ------------------------------------------------ material maestro
q = BASE + '/Materiales/M_LS_Personaje'
if lib.does_asset_exist(q):
    M = lib.load_asset(q)
    mel.delete_all_material_expressions(M)
else:
    M = tools.create_asset('M_LS_Personaje', BASE + '/Materiales', u.Material, u.MaterialFactoryNew())
M.set_editor_property('two_sided', True)
Y = [0]


def n(cls, **k):
    e = mel.create_material_expression(M, getattr(u, 'MaterialExpression' + cls), -900, Y[0])
    Y[0] += 140
    for a, v in k.items():
        e.set_editor_property(a, v)
    return e


def c(a, b, pin='', sal=''):
    assert mel.connect_material_expressions(a, sal, b, pin), (a.get_name(), b.get_name(), pin)
    return b


def op(cls, a, b, sa='', sb=''):
    e = n(cls)
    c(a, e, 'A', sa)
    c(b, e, 'B', sb)
    return e


S = lambda p, v: n('ScalarParameter', parameter_name=p, default_value=v)
Vv = lambda p, v: n('VectorParameter', parameter_name=p, default_value=u.LinearColor(*v))
uv = op('Multiply', n('TextureCoordinate'), S('Repeticion', 6.0))
tx = n('TextureSampleParameter2D', parameter_name='Textura', texture=T('Stone'))
c(uv, tx, 'UVs')
gr = n('Desaturation')
c(tx, gr, '', 'RGB')
c(n('Constant', r=1.0), gr, 'Fraction')
mz = n('LinearInterpolate', const_a=1.0)
c(op('Multiply', gr, n('Constant', r=1.9)), mz, 'B')
c(S('Mancha', .4), mz, 'Alpha')
col = op('Multiply', Vv('Tinte', (1, 1, 1, 1)), mz)
assert mel.connect_material_property(col, '', MP.MP_BASE_COLOR)
assert mel.connect_material_property(S('Rugosidad', .85), '', MP.MP_ROUGHNESS)
assert mel.connect_material_property(S('Metal', 0.0), '', MP.MP_METALLIC)
assert mel.connect_material_property(op('Multiply', col, S('Emisivo', 0.0)), '', MP.MP_EMISSIVE_COLOR)
nm = n('TextureSampleParameter2D', parameter_name='Normal', texture=T('WallWhite_N'), sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
c(uv, nm, 'UVs')
fl = n('LinearInterpolate')
c(n('Constant3Vector', constant=u.LinearColor(0, 0, 1)), fl, 'A')
c(nm, fl, 'B', 'RGB')
c(S('Relieve', .4), fl, 'Alpha')
assert mel.connect_material_property(fl, '', MP.MP_NORMAL)
for k in ('MATUSAGE_SKELETAL_MESH', 'MATUSAGE_NANITE'):
    mel.set_base_material_usage(M, getattr(u.MaterialUsage, k))
mel.recompile_material(M)
lib.save_loaded_asset(M, False)
await asyncio.sleep(0)


def hexa(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return u.LinearColor(*[k / 12.92 if k <= .04045 else ((k + .055) / 1.055) ** 2.4 for k in v], 1)


# color, rugosidad, mancha, relieve, metal, emisivo
TABLA = dict(
    PielHeroe=('b98262', .55, .12, .12), PielZombi=('8b9080', .6, .8, .5), Sangre=('4a0b09', .28, .6, .6),
    TelaSangre=('56201a', .6, .8, .5), Boca=('1c0505', .3, .3, .3), Diente=('b9a878', .4, .5, .1),
    OjoBlanco=('e8e4dc', .15, 0, 0), OjoZombi=('dfe0b4', .2, .1, 0, 0, .35), Pupila=('14100e', .1, 0, 0),
    PeloOscuro=('241a14', .6, .5, 1), PeloCano=('6d675f', .65, .5, 1), Jockey=('2d3b34', .9, .3, .5),
    Lente=('0c0e10', .06, 0, 0), Metal=('8b8d8e', .35, .3, .2, .9), Bota=('3a2a1f', .65, .5, .5), Zapato=('1d1a18', .5, .5, .4),
    Goma=('1b1c1d', .8, .3, .4), Guante=('26231f', .75, .4, .5), Jean=('38506e', .9, .4, .6), JeanViejo=('4e5f6e', .92, .8, .7),
    Chaqueta=('7a3b32', .9, .45, .5), Polera=('8a8a86', .92, .3, .5), Chaleco=('39422f', .88, .4, .6), Cuero=('2f2017', .55, .4, .5),
    Mochila=('56603f', .9, .4, .6), MochilaOscura=('343a28', .9, .4, .6), Manta=('8d3b30', .95, .5, 1),
    TelaCamisa=('b8b3a2', .92, .8, .5), TelaOscura=('2c2d33', .9, .7, .5), Corbata=('5c1f2a', .7, .4, .3),
    RopaA=('dcd8cc', .92, .2, .5), RopaB=('27406b', .92, .2, .5), RopaC=('7d2f35', .92, .2, .5), RopaD=('4c5a41', .92, .2, .5), RopaE=('c69a45', .92, .2, .5),
    RopaF=('33343a', .92, .2, .5), RopaG=('a08e6d', .92, .2, .5), PeloCastano=('4a2f1d', .6, .4, 1), PielClara=('d0a083', .55, .1, .12), PielMorena=('8a5a3f', .55, .1, .12),
    TelaVerde=('b98a3a', .92, .8, .5), TelaRoja=('8c3f45', .92, .8, .5))
for k, v in TABLA.items():
    p = BASE + '/Materiales/MI_P_' + k
    mi = lib.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset(
        'MI_P_' + k, BASE + '/Materiales', u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, M)
    mel.set_material_instance_vector_parameter_value(mi, 'Tinte', hexa(v[0]))
    v = v + (0,) * (6 - len(v))
    for a, b in zip(('Rugosidad', 'Mancha', 'Relieve', 'Metal', 'Emisivo'), v[1:]):
        mel.set_material_instance_scalar_parameter_value(mi, a, float(b))
    mel.update_material_instance(mi)
    lib.save_loaded_asset(mi, False)
await asyncio.sleep(0)

# ------------------------------------------------ mallas esqueléticas
tareas = []
for f in sorted(src.glob('SK_LS_*.glb')):
    if FILTRO and f.stem not in FILTRO:
        continue
    p = u.InterchangeGenericAssetsPipeline()
    p.material_pipeline.import_materials = False
    p.material_pipeline.texture_pipeline.import_textures = False
    p.animation_pipeline.import_animations = False
    p.asset_type_sub_folders = False
    p.scene_name_sub_folder = False
    p.use_source_name_for_asset = True
    p.common_skeletal_meshes_and_animations_properties.skeleton = lib.load_asset('/Game/Characters/Mannequins/Meshes/SK_Mannequin')
    p.mesh_pipeline.import_static_meshes = False
    p.mesh_pipeline.create_physics_asset = False
    p.mesh_pipeline.physics_asset = lib.load_asset('/Game/Characters/Mannequins/Rigs/PA_Mannequin')
    p.mesh_pipeline.update_skeleton_reference_pose = False
    o = u.InterchangePipelineStackOverride()
    o.add_pipeline(p)
    t = u.AssetImportTask()
    t.filename, t.destination_path, t.destination_name = str(f), BASE + '/Mallas', f.stem
    t.automated, t.save, t.replace_existing, t.options = True, False, True, o
    tareas.append(t)
tools.import_asset_tasks(tareas)
res = []
for t in tareas:
    m = lib.load_asset(BASE + '/Mallas/' + t.destination_name)
    if not m:
        res.append((t.destination_name, 'NO IMPORTADA', [str(k) for k in t.imported_object_paths]))
        continue
    L, falta = [], []
    for s in m.materials:
        k = str(s.material_slot_name)
        p = BASE + '/Materiales/MI_P_' + k
        if lib.does_asset_exist(p):
            s.set_editor_property('material_interface', lib.load_asset(p))
        else:
            falta.append(k)
        L.append(s)
    m.set_editor_property('materials', L)
    # Versiones livianas para la distancia: con muchos zombis marcan la diferencia
    u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem).regenerate_lod(m, 4, False, False)
    lib.save_loaded_asset(m, False)
    b = m.get_bounds()
    res.append((t.destination_name, m.skeleton.get_name(), m.physics_asset.get_name() if m.physics_asset else None, falta, str(b.origin), str(b.box_extent)))
[res, lib.list_assets(BASE + '/Mallas'), [str(p) for p in u.EditorLoadingAndSavingUtils.get_dirty_content_packages()]]
