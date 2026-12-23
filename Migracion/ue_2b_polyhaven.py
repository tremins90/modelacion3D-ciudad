"""Ejecutar en el Python de Unreal. Importa el busto de mármol de Poly Haven (CC0) con sus texturas."""
import pathlib
import unreal as u

lib = u.EditorAssetLibrary
D = '/Game/LaSerena/Faro/PolyHaven'
f = pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'SourceArt/PolyHaven/marble_bust_01/marble_bust_01.gltf'
p = u.InterchangeGenericAssetsPipeline()
p.asset_type_sub_folders = False
p.scene_name_sub_folder = False
p.mesh_pipeline.build_nanite = True
o = u.InterchangePipelineStackOverride()
o.add_pipeline(p)
t = u.AssetImportTask()
t.filename, t.destination_path = str(f), D
t.automated, t.save, t.replace_existing, t.options = True, True, True, o
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
L = lib.list_assets(D)
m = next(x for x in (lib.load_asset(k) for k in L) if isinstance(x, u.StaticMesh))
if m.get_name() != 'SM_PH_Busto':
    lib.rename_asset(m.get_path_name(), D + '/SM_PH_Busto')
m = lib.load_asset(D + '/SM_PH_Busto')
lib.save_loaded_asset(m, False)
b = m.get_bounding_box()
[lib.list_assets(D), str(b.min), str(b.max)]
