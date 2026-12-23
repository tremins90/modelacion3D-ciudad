"""Ejecutar en el Python de Unreal. Crea los Blueprints de /Game/LaSerena/Juego con componentes, variables y valores.

La lógica está en juego/*.dsl y se escribe después con aplicar_blueprints.py.
"""
import unreal as u

lib = u.EditorAssetLibrary
bel = u.BlueprintEditorLibrary
mel = u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
sds = u.get_engine_subsystem(u.SubobjectDataSubsystem)
SDL = u.SubobjectDataBlueprintFunctionLibrary
J, P = '/Game/LaSerena/Juego', '/Game/LaSerena/Personajes'
V, R, C = u.Vector, u.Rotator, u.LinearColor


def bp(nombre, padre):
    p = J + '/' + nombre
    if lib.does_asset_exist(p):
        return lib.load_asset(p)
    f = u.BlueprintFactory()
    f.set_editor_property('parent_class', padre)
    return tools.create_asset(nombre, J, u.Blueprint, f)


def piezas(b):
    r = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(b):
        o = SDL.get_object_for_blueprint(SDL.get_data(h), b)
        if o:
            r[str(SDL.get_variable_name(SDL.get_data(h)))] = (h, o)
    return r


def comp(b, cls, nombre, padre=None, **k):
    d = piezas(b)
    if nombre not in d:
        raiz = d[padre][0] if padre else sds.k2_gather_subobject_data_for_blueprint(b)[0]
        h, err = sds.add_new_subobject(u.AddNewSubobjectParams(parent_handle=raiz, new_class=cls, blueprint_context=b))
        assert str(err) == '', err
        sds.rename_subobject(h, nombre)
        d = piezas(b)
    o = d[nombre][1]
    for a, v in k.items():
        o.set_editor_property(a, v)
    return o


def tipo(n):
    return bel.get_basic_type_by_name(n)


def variables(b, **k):
    hay = {str(n) for n in bel.list_member_variable_names(b)} if hasattr(bel, 'list_member_variable_names') else set()
    for n, t in k.items():
        if n not in hay:
            bel.add_member_variable(b, n, t if isinstance(t, u.EdGraphPinType) else tipo(t))
    bel.compile_blueprint(b)


def valores(b, **k):
    d = u.get_default_object(b.generated_class())
    for a, v in k.items():
        d.set_editor_property(a, v)


def material(nombre, color, emisivo, aditivo=False, opac=1.0):
    p = J + '/Materiales/' + nombre
    if lib.does_asset_exist(p):
        m = lib.load_asset(p)
        o = mel.get_material_property_input_node(m, u.MaterialProperty.MP_OPACITY) if aditivo else None
        if o and abs(o.get_editor_property('r') - opac) > 1e-4:
            o.set_editor_property('r', opac)
            mel.recompile_material(m)
            lib.save_loaded_asset(m, False)
        return m
    m = tools.create_asset(nombre, J + '/Materiales', u.Material, u.MaterialFactoryNew())
    m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_UNLIT)
    if aditivo:
        m.set_editor_property('blend_mode', u.BlendMode.BLEND_ADDITIVE)
        m.set_editor_property('two_sided', True)
        o = mel.create_material_expression(m, u.MaterialExpressionConstant, -300, 200)
        o.set_editor_property('r', opac)
        mel.connect_material_property(o, '', u.MaterialProperty.MP_OPACITY)
    e = mel.create_material_expression(m, u.MaterialExpressionConstant3Vector, -300, 0)
    e.set_editor_property('constant', C(*[k * emisivo for k in color], 1))
    mel.connect_material_property(e, '', u.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    lib.save_loaded_asset(m, False)
    return m


fuego = material('M_LS_Fogonazo', (1, .55, .15), 60)
haz = material('M_LS_Haz', (1, .9, .65), 1.4, True, .018)
haz2 = material('M_LS_Traza', (1, .75, .35), 6, True, .6)
sangre = lib.load_asset(P + '/Materiales/MI_P_Sangre')
polvo = lib.load_asset('/Game/LaSerena/Faro/Materiales/MI_Tierra')
B = '/Engine/BasicShapes/'

# ------------------------------------------------ guardas: funciones vacías que luego rellena el DSL
FUN = dict(BP_LS_Cazador='Congelar Avisar Revivir Armar Colocar Camara Recargar FinRecarga Alternar Subir Bajar Tecla Conducir Cerca Disparar',
           BP_LS_Zombi='Caer Atacar Golpear Revisar Pensar', BP_LS_Oleadas='Alternar Detener Contar Aparecer', BP_LS_HUD='Texto', BP_LS_Modo='Calidad', BP_LS_Auto='Avanzar', BP_LS_Peaton='Avanzar')

# ------------------------------------------------ animaciones propias (copias)
for n, o in (('ABP_LS_Cazador', '/Game/Variant_Shooter/Anims/ABP_TP_Rifle'),
             ('ABP_LS_Zombi', '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed')):
    if not lib.does_asset_exist(J + '/' + n):
        lib.duplicate_asset(o, J + '/' + n)

# ------------------------------------------------ moto y autos de tránsito
F = '/Game/LaSerena/Faro/'
mt = bp('BP_LS_Moto', u.Actor)
comp(mt, u.SceneComponent, 'Eje')
pint = lib.load_asset(F + 'Mallas/SM_AF_Obj_Moto')
mats = [x.get_editor_property('material_interface') for x in pint.get_editor_property('static_materials')]
mats[pint.get_material_index('Pintura')] = lib.load_asset(F + 'Materiales/MI_Auto_Rojo')
comp(mt, u.StaticMeshComponent, 'Cuerpo', 'Eje', static_mesh=pint, override_materials=mats)
for n, x in (('RuedaD', 69), ('RuedaT', -68)):
    comp(mt, u.StaticMeshComponent, n, 'Eje', static_mesh=lib.load_asset(F + 'Mallas/SM_AF_Obj_MotoRueda'), relative_location=V(x, 0, 31))
    piezas(mt)[n][1].set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
comp(mt, u.SpotLightComponent, 'Faro', 'Eje', relative_location=V(70, 0, 95), relative_rotation=R(pitch=-7), intensity=2600.0, outer_cone_angle=34.0,
     inner_cone_angle=12.0, attenuation_radius=3500.0, light_color=u.Color(r=255, g=236, b=205), visible=False, cast_shadows=False)
comp(mt, u.AudioComponent, 'Motor', 'Eje', sound=lib.load_asset(J + '/Sonidos/S_LS_Motor'), auto_activate=False, volume_multiplier=.55)
c = piezas(mt)['Cuerpo'][1]
c.set_collision_profile_name('BlockAllDynamic')
c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA, u.CollisionResponseType.ECR_IGNORE)
c.set_editor_property('can_character_step_up_on', u.CanBeCharacterBase.ECB_NO)
bel.compile_blueprint(mt)
au = bp('BP_LS_Auto', u.Actor)
comp(au, u.StaticMeshComponent, 'Cuerpo', static_mesh=lib.load_asset(F + 'Mallas/SM_AF_Obj_Sedan'))
c = piezas(au)['Cuerpo'][1]
c.set_collision_profile_name('BlockAllDynamic')
c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA, u.CollisionResponseType.ECR_IGNORE)
c.set_collision_object_type(u.CollisionChannel.ECC_VEHICLE)
c.set_editor_property('can_character_step_up_on', u.CanBeCharacterBase.ECB_NO)
variables(au, Ruta=bel.get_array_type(bel.get_struct_type(u.Vector.static_struct())), Indice='int', Rapidez='real', Crucero='real')
for n in ('Ruta', 'Indice', 'Crucero'):
    bel.set_blueprint_variable_instance_editable(au, n, True)
bel.compile_blueprint(au)
valores(au, Crucero=1250.0)

# ------------------------------------------------ peatones del centro: caminan en circuito y ceden el paso
pe = bp('BP_LS_Peaton', u.Actor)
comp(pe, u.CapsuleComponent, 'Cuerpo', capsule_half_height=88.0, capsule_radius=26.0, relative_location=V(0, 0, 90))
comp(pe, u.SkeletalMeshComponent, 'Figura', 'Cuerpo', skeletal_mesh_asset=lib.load_asset(P + '/Mallas/SK_LS_Civil_Hombre'), relative_location=V(0, 0, -90), relative_rotation=R(yaw=-90),
     visibility_based_anim_tick_option=u.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED, animation_mode=u.AnimationMode.ANIMATION_SINGLE_NODE,
     animation_data=u.SingleAnimationPlayData(anim_to_play=lib.load_asset('/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd'), saved_looping=True, saved_playing=True))
piezas(pe)['Cuerpo'][1].set_collision_profile_name('BlockAllDynamic')
piezas(pe)['Cuerpo'][1].set_collision_object_type(u.CollisionChannel.ECC_WORLD_STATIC)   # así no se bloquean entre ellos al cruzarse
piezas(pe)['Cuerpo'][1].set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA, u.CollisionResponseType.ECR_IGNORE)
piezas(pe)['Figura'][1].set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
variables(pe, Ruta=bel.get_array_type(bel.get_struct_type(u.Vector.static_struct())), Indice='int', Rapidez='real', Crucero='real')
for n in ('Ruta', 'Indice', 'Crucero'):
    bel.set_blueprint_variable_instance_editable(pe, n, True)
bel.compile_blueprint(pe)
valores(pe, Crucero=135.0)

# ------------------------------------------------ protagonista
cz = bp('BP_LS_Cazador', lib.load_blueprint_class('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'))
comp(cz, u.SkeletalMeshComponent, 'Rifle', 'CharacterMesh0' if 'CharacterMesh0' in piezas(cz) else 'Mesh',
     skeletal_mesh_asset=lib.load_asset('/Game/Weapons/Rifle/Meshes/SKM_Rifle'))
piezas(cz)['Rifle'][1].set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
piezas(cz)['Mesh'][1].set_skinned_asset_and_update(lib.load_asset(P + '/Mallas/SK_LS_Cazador'))
comp(cz, u.PointLightComponent, 'LuzDisparo', 'Rifle', relative_location=V(0, 60, 9), intensity=9000.0,
     attenuation_radius=700.0, light_color=u.Color(r=255, g=170, b=80), visible=False, cast_shadows=False)
comp(cz, u.StaticMeshComponent, 'Destello', 'Rifle', relative_location=V(0, 60, 9), relative_rotation=R(roll=-90),
     relative_scale3d=V(.09, .09, .22), static_mesh=lib.load_asset(B + 'Cone'), override_materials=[fuego], visible=False,
     cast_shadow=False)
piezas(cz)['Destello'][1].set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
comp(cz, u.StaticMeshComponent, 'Traza', 'Rifle', static_mesh=lib.load_asset(B + 'Cylinder'), override_materials=[haz2], visible=False,
     cast_shadow=False)
piezas(cz)['Traza'][1].set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
variables(cz, Vida='real', Balas='int', Bajas='int', Armado='bool', Apuntando='bool', Disparando='bool', Recargando='bool',
          Muerto='bool', ModoZombi='bool', ZombisVivos='int', Oleada='int', Mensaje='string', MensajeHasta='real',
          UltimoDisparo='real', UltimoAcierto='real', UltimoDano='real', Cabezazos='int',
          Montado='bool', Rapidez='real', Giro='real', Inclina='real', Moto=bel.get_object_reference_type(mt.generated_class()))
valores(cz, Vida=100.0, Balas=30, UltimoDisparo=-10.0, UltimoAcierto=-10.0, UltimoDano=-100.0)

# ------------------------------------------------ zombi
zb = bp('BP_LS_Zombi', u.Character)
variables(zb, Vida='real', Muerto='bool', Velocidad='real', Lado='real', UltimoAtaque='real', Direccion=bel.get_struct_type(u.Vector.static_struct()),
          UltimaPos=bel.get_struct_type(u.Vector.static_struct()), Atascos='int', ProximoGemido='real')
bel.set_blueprint_variable_instance_editable(zb, 'Velocidad', True)
bel.set_blueprint_variable_expose_on_spawn(zb, 'Velocidad', True)
bel.compile_blueprint(zb)
valores(zb, Vida=100.0, Lado=1.0, Velocidad=160.0, tags=['Zombi'])
d = piezas(zb)
me = d['Mesh'][1]
me.set_skinned_asset_and_update(lib.load_asset(P + '/Mallas/SK_LS_Zombi_Oficina'))
me.set_editor_property('relative_location', V(0, 0, -89))
me.set_editor_property('relative_rotation', R(yaw=-90))
me.set_editor_property('anim_class', lib.load_blueprint_class(J + '/ABP_LS_Zombi'))
me.set_collision_profile_name('Custom')
me.set_collision_enabled(u.CollisionEnabled.QUERY_ONLY)
me.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
me.set_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY, u.CollisionResponseType.ECR_BLOCK)
ca = d['CapsuleComponent'][1]
ca.set_capsule_size(34, 90)
ca.set_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY, u.CollisionResponseType.ECR_IGNORE)
ca.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA, u.CollisionResponseType.ECR_IGNORE)
mv = d['CharacterMovement'][1]
for a, v in dict(run_physics_with_no_controller=True, orient_rotation_to_movement=True, rotation_rate=R(yaw=240), use_rvo_avoidance=True,
                 avoidance_consideration_radius=140.0, max_acceleration=700.0, jump_z_velocity=420.0).items():
    mv.set_editor_property(a, v)
valores(zb, use_controller_rotation_yaw=False)

# Atenuaciones de sonido
for n, r0, r1 in (('SA_LS_Zombi', 250.0, 4500.0), ('SA_LS_Mar', 2500.0, 26000.0)):
    if not lib.does_asset_exist(J + '/Sonidos/' + n):
        a = tools.create_asset(n, J + '/Sonidos', u.SoundAttenuation, u.SoundAttenuationFactory())
        k = a.get_editor_property('attenuation')
        k.set_editor_property('attenuation_shape_extents', V(r0, 0, 0))
        k.set_editor_property('falloff_distance', r1)
        a.set_editor_property('attenuation', k)
        lib.save_loaded_asset(a, False)

# Salpicaduras: doce trozos con gravedad
pa = bp('BP_LS_Particulas', u.Actor)
comp(pa, u.InstancedStaticMeshComponent, 'Trozos', static_mesh=lib.load_asset(B + 'Sphere'), cast_shadow=False)
piezas(pa)['Trozos'][1].set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
variables(pa, Velocidades=bel.get_array_type(bel.get_struct_type(u.Vector.static_struct())),
          Mat=bel.get_object_reference_type(u.MaterialInterface.static_class()))
hijos = []
for n, k in (('BP_LS_Sangre', sangre), ('BP_LS_Polvo', polvo)):
    h = bp(n, pa.generated_class())
    bel.compile_blueprint(h)
    valores(h, Mat=k)
    hijos.append(h)

# ------------------------------------------------ oleadas, HUD, modo de juego y luz del Faro
ol = bp('BP_LS_Oleadas', u.Actor)
pp = comp(ol, u.PostProcessComponent, 'Ambiente', unbound=True, blend_weight=0.0)
s = pp.get_editor_property('settings')
for a, v in dict(color_saturation=u.Vector4(.62, .72, .62, 1), color_gain=u.Vector4(.82, .9, .74, 1), vignette_intensity=.85,
                 film_grain_intensity=.25, auto_exposure_bias=-.25, scene_fringe_intensity=.6).items():
    s.set_editor_property('override_' + a, True)
    s.set_editor_property(a, v)
pp.set_editor_property('settings', s)
variables(ol, Activo='bool', Aparecidos='int', ReviveEn='real')
valores(ol, auto_receive_input=u.AutoReceiveInput.PLAYER0)
hud = bp('BP_LS_HUD', u.HUD)
mo = bp('BP_LS_Modo', lib.load_blueprint_class('/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode'))
bel.compile_blueprint(hud)
bel.compile_blueprint(mo)
valores(mo, default_pawn_class=cz.generated_class(), hud_class=hud.generated_class())
lz = bp('BP_LS_LuzFaro', u.Actor)
comp(lz, u.RotatingMovementComponent, 'Giro', rotation_rate=R(yaw=36))
for i in (0, 1):
    comp(lz, u.SpotLightComponent, 'Foco%d' % i, relative_rotation=R(yaw=180 * i, pitch=-2), intensity=900000.0, outer_cone_angle=7.0,
         inner_cone_angle=3.0, attenuation_radius=40000.0, light_color=u.Color(r=255, g=232, b=180), cast_shadows=False)
    comp(lz, u.StaticMeshComponent, 'Haz%d' % i, relative_location=V(3000 * (1 - 2 * i), 0, -60), relative_rotation=R(pitch=90 * (1 - 2 * i)),
         relative_scale3d=V(5, 5, 60), static_mesh=lib.load_asset(B + 'Cone'), override_materials=[haz], cast_shadow=False)
    piezas(lz)['Haz%d' % i][1].set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
bel.compile_blueprint(lz)
for b in (cz, zb, ol, hud, mo, lz, pa, mt, au, pe, *hijos):
    lib.save_loaded_asset(b, False)
for n, L in FUN.items():
    b = lib.load_asset(J + '/' + n)
    hay = {str(g.get_name()) for g in bel.list_graphs(b)} if hasattr(bel, 'list_graphs') else set()
    for f in L.split():
        if f not in hay and not bel.find_graph(b, f):
            bel.add_function_graph(b, f)
    bel.compile_blueprint(b)
    lib.save_loaded_asset(b, False)
[[b.get_name(), list(piezas(b))] for b in (cz, zb, ol, lz)]
