"""Ejecutar en la consola Python de Unreal solo en un proyecto de destino vacío.
Genera LS_Centro a partir de los GLB preparados con terraprinter.py y arbolado.py.
"""
import unreal
u=unreal
le=u.get_editor_subsystem(u.LevelEditorSubsystem)
ac=u.get_editor_subsystem(u.EditorActorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.EditorAssetLibrary

p='/Game/LaSerena/Mapas/LS_Centro'
if lib.does_asset_exist(p) or u.EditorLoadingAndSavingUtils.get_dirty_map_packages():
    raise RuntimeError('Se requiere un destino sin LS_Centro y sin cambios de mapa pendientes.')
import pathlib
src=pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'SourceArt/TerraPrinter'
if len(list(src.glob('*.glb'))) != 29 or not (src/'arbolado.json').exists():
    raise RuntimeError('Comprueba SourceArt/TerraPrinter.')
if not le.new_level(p):
    raise RuntimeError('No se pudo crear el nivel.')
import pathlib
assert ed.get_editor_world().get_path_name().startswith('/Game/LaSerena/Mapas/LS_Centro.')
folder=pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'SourceArt/TerraPrinter'
tasks=[]
for f in sorted(folder.glob('*.glb')):
    k=f.stem[6:]
    dest='/Game/LaSerena/Capas/'+k
    if lib.does_directory_exist(dest) and lib.list_assets(dest,True,False):continue
    task=u.AssetImportTask()
    task.filename=str(f)
    task.destination_path=dest
    task.automated=True
    task.save=True
    tasks.append(task)
if tasks:u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
assert ed.get_editor_world().get_path_name().startswith('/Game/LaSerena/Mapas/LS_Centro.')
V=u.Vector
R=u.Rotator
actors={a.get_actor_label():a for a in ac.get_all_level_actors()}
def spawn(cls,label,folder,loc=V(0,0,0),rot=R()):
    a=actors.get(label)
    if not a:
        a=ac.spawn_actor_from_class(cls,loc,rot)
        a.set_actor_label(label)
        a.set_folder_path('LaSerena/'+folder)
    return a
meshes=[p for p in lib.list_assets('/Game/LaSerena/Capas',True,False) if '/StaticMeshes/' in p]
assert len(meshes)==29,len(meshes)
for path in meshes:
    k=path.split('/')[4]
    if k in ('Corteza','Follaje','Brotes'):continue
    m=lib.load_asset(path)
    body=m.get_editor_property('body_setup')
    body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    lib.save_loaded_asset(m,False)
    a=spawn(u.StaticMeshActor,'LS_'+k,'TerraPrinter' if k not in ('Madera','Acero','Pintura','Baldosa','Luminaria','Pasto','Solera') else 'Avenida')
    c=a.static_mesh_component
    c.set_static_mesh(m)
    c.set_collision_profile_name('BlockAll' if k in ('Buildings','Suelo','Roads','Trails','Baldosa','Solera','Pasto','Acero','Madera','Fences_and_walls','Monuments') else 'NoCollision')
    if k in ('Roads','Suelo','Pintura','Baldosa','Pasto'):c.set_cast_shadow(False)

if not le.save_current_level():raise RuntimeError('Error guardando el nivel')
len(ac.get_all_level_actors())
assert ed.get_editor_world().get_path_name().startswith('/Game/LaSerena/Mapas/LS_Centro.')
V=u.Vector
R=u.Rotator
actors={a.get_actor_label():a for a in ac.get_all_level_actors()}
def spawn(cls,label,folder,loc=V(0,0,0),rot=R()):
    a=actors.get(label)
    if not a:
        a=ac.spawn_actor_from_class(cls,loc,rot)
        a.set_actor_label(label)
        a.set_folder_path('LaSerena/'+folder)
    return a
sun=spawn(u.DirectionalLight,'Sol costero','Atmosfera',V(0,0,5000),R(pitch=-32,yaw=-54))
lc=sun.get_component_by_class(u.DirectionalLightComponent)
lc.set_mobility(u.ComponentMobility.MOVABLE)
lc.set_editor_property('atmosphere_sun_light',True)
lc.set_editor_property('light_source_angle',1.6)
lc.set_editor_property('use_temperature',True)
lc.set_editor_property('temperature',5050.0)
lc.set_intensity(7.5)
spawn(u.SkyAtmosphere,'Cielo','Atmosfera')
sky=spawn(u.SkyLight,'Luz del Pacifico','Atmosfera',V(0,0,3000))
sc=sky.get_component_by_class(u.SkyLightComponent)
sc.set_mobility(u.ComponentMobility.MOVABLE)
sc.set_editor_property('real_time_capture',True)
sc.set_intensity(1.25)
fog=spawn(u.ExponentialHeightFog,'Bruma marina','Atmosfera',V(0,0,200))
fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
fc.set_fog_density(.016)
fc.set_start_distance(1800)
spawn(u.VolumetricCloud,'Nubes','Atmosfera',V(0,0,6000))
spawn(u.PlayerStart,'Inicio Aguirre','Recorrido',V(4700,30,125))
spawn(u.CameraActor,'Vista peatonal','Recorrido',V(4700,30,181),R(pitch=-1,yaw=1))
spawn(u.CameraActor,'Vista centro','Recorrido',V(-5600,-4600,8000),R(pitch=-33,yaw=21))
ed.set_level_viewport_camera_info(V(-5600,-4600,8000),R(pitch=-33,yaw=21))
ac.set_selected_level_actors([])
[le.save_current_level(),len(ac.get_all_level_actors())]
import pathlib,json
world=ed.get_editor_world()
assert world.get_path_name().startswith('/Game/LaSerena/Mapas/LS_Centro.')
src=pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'SourceArt/TerraPrinter/arbolado.json'
trans=[u.Transform(location=[x,y,0],rotation=u.Rotator(yaw=a),scale=[s,s,s]) for x,y,a,s in json.loads(src.read_text())]
ats=u.AssetToolsHelpers.get_asset_tools()
dest='/Game/LaSerena/Vegetacion'
for k in ['Corteza','Follaje','Brotes']:
    path=dest+'/FT_'+k
    ft=lib.load_asset(path) if lib.does_asset_exist(path) else ats.create_asset('FT_'+k,dest,u.FoliageType_InstancedStaticMesh,u.FoliageType_InstancedStaticMeshFactory())
    m=lib.load_asset('/Game/LaSerena/Capas/'+k+'/SM_LS_'+k+'/StaticMeshes/SM_LS_'+k)
    assert m and ft
    ft.set_editor_property('mesh',m)
    lib.save_loaded_asset(ft,False)
    u.InstancedFoliageActor.remove_all_instances(world,ft)
    u.InstancedFoliageActor.add_instances(world,ft,trans)

counts=[c.get_instance_count() for a in ac.get_all_level_actors() for c in a.get_components_by_class(u.InstancedStaticMeshComponent)]
assert counts.count(393)==3,counts
old=next((a for a in ac.get_all_level_actors() if a.get_actor_label()=='LS_Hedges_Trees'),None)
if old:ac.destroy_actor(old)
[le.save_current_level(),counts]
