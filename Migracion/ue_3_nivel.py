"""Ejecutar en el Python de Unreal. Crea LS_Aguirre_Faro a partir de LS_Balmaceda_Plazas y coloca el tramo nuevo.

Se puede repetir: solo borra y rehace los actores de la carpeta LaSerena/Faro.
"""
import asyncio
import json
import pathlib
import unreal as u

lib = u.EditorAssetLibrary
le = u.get_editor_subsystem(u.LevelEditorSubsystem)
ac = u.get_editor_subsystem(u.EditorActorSubsystem)
ed = u.get_editor_subsystem(u.UnrealEditorSubsystem)
V, R = u.Vector, u.Rotator
BASE, MAPA = '/Game/LaSerena/Faro', '/Game/LaSerena/Mapas/LS_Aguirre_Faro'
src = pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'SourceArt/Faro/colocacion.json'
datos = json.loads(src.read_text(encoding='utf8'))

if ed.get_editor_world().get_path_name().split('.')[0] != MAPA:
    if u.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError('Hay un mapa con cambios sin guardar.')
    if not lib.does_asset_exist(MAPA):
        assert lib.duplicate_asset('/Game/LaSerena/Mapas/LS_Balmaceda_Plazas', MAPA)
        lib.save_asset(MAPA, False)
    assert le.load_level(MAPA)
assert ed.get_editor_world().get_path_name().startswith(MAPA + '.')
viejos = [a for a in ac.get_all_level_actors() if str(a.get_folder_path()).startswith('LaSerena/Faro')]
if viejos:
    ac.destroy_actors(viejos)
# El tramo de bloques del modelo base se reemplaza por la ciudad con plantas reales. Solo en este mapa.
base = [a for a in ac.get_all_level_actors() if str(a.get_folder_path()) in ('LaSerena/TerraPrinter', 'LaSerena/Avenida')]
if base:
    ac.destroy_actors(base)
await asyncio.sleep(0)
FARO = datos['cota_faro']


def actor(cls, nombre, carpeta, loc=V(0, 0, 0), rot=R()):
    a = ac.spawn_actor_from_class(cls, loc, rot)
    a.set_actor_label(nombre)
    a.set_folder_path('LaSerena/Faro/' + carpeta)
    return a


def malla(nombre, carpeta, m, loc=V(0, 0, 0), rot=R(), esc=1.0, col=True):
    a = actor(u.StaticMeshActor, nombre, carpeta, loc, rot)
    c = a.static_mesh_component
    c.set_static_mesh(m)
    c.set_collision_profile_name('BlockAll' if col else 'NoCollision')
    if esc != 1:
        a.set_actor_scale3d(V(esc, esc, esc))
    return a


SIN_COL = ('Cables', 'Letreros', 'Pintura', 'Mar', 'Espuma', 'Horizonte', 'Senales')
SIN_SOMBRA = ('Centro_Plazoletas', 'Balasto', 'Pintura', 'Mar', 'Espuma', 'Horizonte', 'Suelo', 'Areas', 'Playa', 'Avenida', 'Vial')
n = 0
for k in datos['mallas']:
    p = BASE + '/Mallas/SM_AF_' + k
    a = malla('AF_' + k, 'Ciudad/' + k.split('_')[0], lib.load_asset(p), col=not k.startswith(SIN_COL))
    if k.startswith(SIN_SOMBRA):
        a.static_mesh_component.set_cast_shadow(False)
    n += 1
await asyncio.sleep(0)

# ------------------------------------------------ vegetación como follaje instanciado
mundo = ed.get_editor_world()
# Árboles del modelo base: quedan solo los del cruce
for f in [a for a in ac.get_all_level_actors() if isinstance(a, u.InstancedFoliageActor)]:
    for c in f.get_components_by_class(u.FoliageInstancedStaticMeshComponent):
        sm = c.get_editor_property('static_mesh')
        if not sm or '/Faro/' in sm.get_path_name():
            continue
        fuera = [i for i in range(c.get_instance_count()) for t in [c.get_instance_transform(i, True).translation]
                 if not (-4500 < t.x < 3900 and -5000 < t.y < 4300)]
        if fuera:
            c.remove_instances(fuera)
plantas = {'Obj_ArbolA': (18, 420), 'Obj_ArbolB': (18, 340), 'Obj_PalmaA': (30, 740), 'Obj_PalmaB': (30, 470),
           'Obj_ArbolC': (16, 650), 'Obj_Arbusto': None, 'Obj_Matorral': None,
          'Obj_ArbolG': (42, 300), 'Obj_Araucaria': (30, 600), 'Obj_PalmaAlta': (30, 1250), 'Obj_Agapanto': None,
          'Obj_Bolardo': (16, 66), 'Obj_Domo': (21, 18), 'Obj_Farol': (8, 440)}
for k, tronco in plantas.items():
    m = lib.load_asset(BASE + '/Mallas/SM_AF_' + k)
    bs = m.get_editor_property('body_setup')
    if tronco:
        # Solo choca el tronco, no la copa.
        bs.set_editor_property('collision_trace_flag', u.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
        e = u.KSphylElem()
        e.set_editor_property('center', V(0, 0, tronco[1] / 2))
        e.set_editor_property('radius', float(tronco[0]))
        e.set_editor_property('length', float(tronco[1] - 2 * tronco[0]))
        ag = u.KAggregateGeom()
        ag.set_editor_property('sphyl_elems', [e])
        bs.set_editor_property('agg_geom', ag)
        lib.save_loaded_asset(m, False)
    q = BASE + '/Vegetacion/FT_AF_' + k[4:]
    ft = lib.load_asset(q) if lib.does_asset_exist(q) else u.AssetToolsHelpers.get_asset_tools().create_asset(
        'FT_AF_' + k[4:], BASE + '/Vegetacion', u.FoliageType_InstancedStaticMesh, u.FoliageType_InstancedStaticMeshFactory())
    ft.set_editor_property('mesh', m)
    b = ft.get_editor_property('body_instance')
    b.set_editor_property('collision_profile_name', 'BlockAll' if tronco else 'NoCollision')
    ft.set_editor_property('body_instance', b)
    lib.save_loaded_asset(ft, False)
    u.InstancedFoliageActor.remove_all_instances(mundo, ft)
    u.InstancedFoliageActor.add_instances(mundo, ft, [
        u.Transform(location=[x * 100, y * 100, h * 100], rotation=R(yaw=w), scale=[s, s, s])
        for x, y, h, w, s in datos['instancias'].get(k, [])])
await asyncio.sleep(0)

# ------------------------------------------------ pasto: solo se dibuja cerca, sin sombra propia
import array
import random
d = array.array('f')
d.frombytes((src.parent / 'pasto.bin').read_bytes())
q = BASE + '/Vegetacion/FT_AF_MataPasto'
ft = lib.load_asset(q) if lib.does_asset_exist(q) else u.AssetToolsHelpers.get_asset_tools().create_asset(
    'FT_AF_MataPasto', BASE + '/Vegetacion', u.FoliageType_InstancedStaticMesh, u.FoliageType_InstancedStaticMeshFactory())
m = lib.load_asset(BASE + '/Mallas/SM_AF_Obj_MataPasto')
ns = m.get_editor_property('nanite_settings')
if ns.get_editor_property('enabled'):
    ns.set_editor_property('enabled', False)
    m.set_editor_property('nanite_settings', ns)
    lib.save_loaded_asset(m, False)
ft.set_editor_property('mesh', m)
ft.set_editor_property('cast_shadow', False)
ft.set_editor_property('cull_distance', u.Int32Interval(min=2600, max=4200))
b = ft.get_editor_property('body_instance')
b.set_editor_property('collision_profile_name', 'NoCollision')
ft.set_editor_property('body_instance', b)
lib.save_loaded_asset(ft, False)
u.InstancedFoliageActor.remove_all_instances(mundo, ft)
for i in range(0, len(d), 60000):
    u.InstancedFoliageActor.add_instances(mundo, ft, [
        u.Transform(location=[d[j] * 100, d[j + 1] * 100, d[j + 2] * 100], rotation=R(yaw=d[j + 3]), scale=[d[j + 4]] * 3)
        for j in range(i, min(len(d), i + 60000), 5)])
    await asyncio.sleep(0)

# ------------------------------------------------ autos estacionados: un tipo de instancia por modelo y color
usados = set()
for k, L in datos['instancias'].items():
    if '@' not in k:
        continue
    mod, col = k[4:].split('@')
    n_ = 'FT_AF_%s_%s' % (mod, col)
    q = BASE + '/Vegetacion/' + n_
    ft = lib.load_asset(q) if lib.does_asset_exist(q) else u.AssetToolsHelpers.get_asset_tools().create_asset(
        n_, BASE + '/Vegetacion', u.FoliageType_InstancedStaticMesh, u.FoliageType_InstancedStaticMeshFactory())
    m = lib.load_asset(BASE + '/Mallas/SM_AF_Obj_' + mod)
    ft.set_editor_property('mesh', m)
    mats = [x.get_editor_property('material_interface') for x in m.get_editor_property('static_materials')]
    mats[m.get_material_index('Pintura')] = lib.load_asset(BASE + '/Materiales/MI_Auto_' + col)
    ft.set_editor_property('override_materials', mats)
    ft.set_editor_property('cull_distance', u.Int32Interval(min=45000, max=60000))
    b = ft.get_editor_property('body_instance')
    b.set_editor_property('collision_profile_name', 'BlockAll')
    ft.set_editor_property('body_instance', b)
    lib.save_loaded_asset(ft, False)
    u.InstancedFoliageActor.remove_all_instances(mundo, ft)
    u.InstancedFoliageActor.add_instances(mundo, ft, [u.Transform(location=[x * 100, y * 100, h * 100], rotation=R(yaw=w)) for x, y, h, w, _ in L])
await asyncio.sleep(0)

# ------------------------------------------------ mobiliario y esculturas
for k, L in datos['instancias'].items():
    if k in plantas or '@' in k:
        continue
    q = BASE + '/PolyHaven/SM_PH_Busto' if k == 'BustoMarmol' else BASE + '/Mallas/SM_AF_' + k
    if not lib.does_asset_exist(q):
        continue
    m = lib.load_asset(q)
    for i, (x, y, h, w, s) in enumerate(L):
        malla('%s_%03d' % (k.replace('Obj_', ''), i), 'Mobiliario/' + k.replace('Obj_', ''), m,
              V(x * 100, y * 100, h * 100), R(yaw=w), s, True)
await asyncio.sleep(0)
for t, x, y, h, yaw, tam, *osc in datos['rotulos']:
    a = actor(u.TextRenderActor, 'Rotulo_' + t[:28], 'Rotulos', V(x * 100, y * 100, h * 100), R(yaw=yaw))
    c = a.text_render
    c.set_text(t.replace(' ', '\n', 1) if tam == 7 else t)
    c.set_world_size(tam)
    c.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
    c.set_vertical_alignment(u.VerticalTextAligment.EVRTA_TEXT_CENTER)
    c.set_text_render_color(u.Color(r=30, g=34, b=48, a=255) if osc and osc[0] else u.Color(r=245, g=240, b=225, a=255))
    c.set_cast_shadow(False)

# ------------------------------------------------ límites invisibles del recorrido
cubo = lib.load_asset('/Engine/BasicShapes/Cube')
for nombre, x, y, ax, ay in (('Mar', 2376, 0, 4, 2300), ('Norte', 900, 1090, 3000, 4), ('Sur', 900, -1090, 3000, 4),
                             ('Oriente', -535, 0, 4, 2300)):
    a = malla('Limite_' + nombre, 'Limites', cubo, V(x * 100, y * 100, 0))
    a.set_actor_scale3d(V(ax, ay, 120))
    a.set_actor_hidden_in_game(True)
    a.static_mesh_component.set_visibility(False)
    a.static_mesh_component.set_editor_property('can_character_step_up_on', u.CanBeCharacterBase.ECB_NO)

# ------------------------------------------------ inicio, cámaras, luz de tarde y color (solo en este mapa)
for a in ac.get_all_level_actors():
    if isinstance(a, u.DirectionalLight):
        a.set_actor_rotation(R(pitch=-37, yaw=-122), False)
        c = a.light_component
        c.set_editor_property('intensity', 8.5)
        c.set_editor_property('temperature', 5050.0)
        c.set_editor_property('light_source_angle', .6)
    elif isinstance(a, u.SkyLight):
        a.light_component.set_editor_property('intensity', 1.75)
    elif isinstance(a, u.ExponentialHeightFog):
        a.set_actor_location(V(0, 0, FARO * 100), False, False)
        c = a.component
        c.set_editor_property('fog_density', .011)
        c.set_editor_property('fog_height_falloff', .12)
        c.set_editor_property('enable_volumetric_fog', False)
    elif isinstance(a, u.PlayerStart):
        a.set_actor_location_and_rotation(V(2600, 30, 130), R(yaw=2), False, True)
pp = actor(u.PostProcessVolume, 'Color de cine', 'Luz')
pp.set_editor_property('unbound', True)
f = pp.get_editor_property('settings')
for k, v in dict(auto_exposure_min_brightness=.55, auto_exposure_max_brightness=2.4, auto_exposure_bias=.35, auto_exposure_speed_up=2.2,
                 auto_exposure_speed_down=1.6, bloom_intensity=.45, vignette_intensity=.24, film_grain_intensity=.12, film_slope=.93, film_toe=.5,
                 film_shoulder=.28, scene_fringe_intensity=.12, lens_flare_intensity=.25, white_temp=6250.0, ambient_occlusion_intensity=.7,
                 color_saturation=u.Vector4(.9, .9, .9, 1), color_contrast=u.Vector4(1.05, 1.05, 1.05, 1),
                 color_gain_highlights=u.Vector4(1.04, 1.0, .95, 1), color_gain_shadows=u.Vector4(.95, 1.0, 1.05, 1),
                 local_exposure_highlight_contrast_scale=.8, local_exposure_shadow_contrast_scale=.7, motion_blur_amount=.35).items():
    f.set_editor_property('override_' + k, True)
    f.set_editor_property(k, v)
pp.set_editor_property('settings', f)
for nombre, loc, rot in (('Faro frente', V(226800, 3250, 250), R(pitch=11, yaw=0)),
                         ('Faro playa', V(236300, -1500, 150), R(pitch=12, yaw=128)),
                         ('Avenida de los Poetas', V(70500, 950, 230), R(pitch=0, yaw=1.6)),
                         ('Aerea Faro', V(213000, -9000, 6500), R(pitch=-18, yaw=32))):
    actor(u.CameraActor, nombre, 'Camaras', loc + V(0, 0, (FARO if loc.x > 100000 else -14) * 100), rot)

# ------------------------------------------------ modo de juego, luz del Faro y sonido del mar
J = '/Game/LaSerena/Juego/'
if lib.does_asset_exist(J + 'BP_LS_Modo'):
    mundo.get_world_settings().set_editor_property('default_game_mode', lib.load_blueprint_class(J + 'BP_LS_Modo'))
    actor(lib.load_blueprint_class(J + 'BP_LS_LuzFaro'), 'Luz del Faro', 'Faro', V(232780, 3250, 2380 + FARO * 100))
    for y in (-450, 32, 450):
        a = actor(u.AmbientSound, 'Oleaje_%d' % y, 'Sonido', V(238500, y * 100, 100 + FARO * 100))
        a.audio_component.set_sound(lib.load_asset(J + 'Sonidos/S_LS_Mar'))
        a.audio_component.set_editor_property('attenuation_settings', lib.load_asset(J + 'Sonidos/SA_LS_Mar'))
    # Moto junto al inicio y tránsito por ambas calzadas
    actor(lib.load_blueprint_class(J + 'BP_LS_Moto'), 'Moto', 'Transito', V(2950, 230, 2), R(yaw=4))
    clase = lib.load_blueprint_class(J + 'BP_LS_Auto')
    mod = ['Sedan', 'Hatch', 'SUV', 'Micro', 'Pickup', 'Sedan', 'SUV', 'Hatch', 'Pickup']
    col = ['Blanco', 'Plata', 'Grafito', 'Rojo', 'Negro', 'Azul', 'Blanco', 'Beige', 'Plata', 'Grafito', 'Verde']
    CADA = 11
    pasos = {0: (4, 11), 1: (12, 11), 2: (6, 34)}      # dos circuitos de la avenida y el del centro
    for k, r_ in enumerate(datos['ruta']):
        pts = [V(x * 100, y * 100, h * 100) for x, y, h in r_]
        ini, CADA = pasos[k]
        for i in range(ini, len(pts) - 2, CADA):
            j = i // CADA + k * 5
            a = actor(clase, 'Auto_%d_%d' % (k, i), 'Transito', pts[i], u.MathLibrary.find_look_at_rotation(pts[i], pts[i + 1]))
            a.set_editor_property('Ruta', pts)
            a.set_editor_property('Indice', i + 1)
            a.set_editor_property('Crucero', (1180.0, 1310.0, 720.0)[k])
            c = a.get_component_by_class(u.StaticMeshComponent)
            m = lib.load_asset(BASE + '/Mallas/SM_AF_Obj_' + mod[j % len(mod)])
            c.set_static_mesh(m)
            c.set_material(m.get_material_index('Pintura'), lib.load_asset(BASE + '/Materiales/MI_Auto_' + col[j * 3 % len(col)]))
# ------------------------------------------------ peatones del casco histórico
if lib.does_asset_exist(J + 'BP_LS_Peaton'):
    clase = lib.load_blueprint_class(J + 'BP_LS_Peaton')
    P = '/Game/LaSerena/Personajes/'
    gente = [lib.load_asset(P + 'Mallas/SK_LS_Civil_' + k) for k in ('Hombre', 'Mujer', 'Joven')]
    azar = random.Random(26)
    n_ = 0
    for k, r_ in enumerate(datos['paseo']):
        pts = [V(x * 100, y * 100, h * 100) for x, y, h in r_]
        paso = azar.uniform(120, 150)       # misma velocidad en cada circuito: nadie atropella al de adelante
        for q in range((5, 7, 7, 5, 4, 4, 3, 2)[k]):
            i = int((q + azar.uniform(.1, .8)) * (len(pts) - 2) / (5, 7, 7, 5, 4, 4, 3, 2)[k])
            a = actor(clase, 'Peaton_%02d' % n_, 'Peatones', pts[i], u.MathLibrary.find_look_at_rotation(pts[i], pts[i + 1]))
            a.set_editor_property('Ruta', pts)
            a.set_editor_property('Indice', i + 1)
            a.set_editor_property('Crucero', paso)
            a.set_actor_scale3d(V(*[azar.uniform(.93, 1.03)] * 3))
            c = a.get_component_by_class(u.SkeletalMeshComponent)
            m = gente[n_ % 3]
            c.set_skinned_asset_and_update(m)
            for j, s in enumerate(m.materials):
                s = str(s.material_slot_name)
                if s in ('TelaCamisa', 'Jean', 'PeloOscuro', 'PielHeroe'):
                    c.set_material(j, lib.load_asset(P + 'Materiales/MI_P_' + azar.choice(dict(
                        TelaCamisa=('RopaA', 'RopaB', 'RopaC', 'RopaD', 'RopaE', 'RopaF'), Jean=('Jean', 'JeanViejo', 'TelaOscura', 'RopaG'),
                        PeloOscuro=('PeloOscuro', 'PeloCastano', 'PeloCano', 'PeloOscuro'), PielHeroe=('PielHeroe', 'PielClara', 'PielMorena'))[s])))
            n_ += 1
for a in ac.get_all_level_actors():
    if a.get_actor_label().startswith('TMP_'):
        ac.destroy_actor(a)
le.save_current_level()
[n, len(ac.get_all_level_actors())]
