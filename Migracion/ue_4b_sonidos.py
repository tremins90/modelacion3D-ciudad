"""Ejecutar en el Python de Unreal. Importa SourceArt/Sonidos/*.wav en /Game/LaSerena/Juego/Sonidos."""
import pathlib
import unreal as u

lib = u.EditorAssetLibrary
D = pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'SourceArt/Sonidos'
tareas = []
for f in sorted(D.glob('*.wav')):
    t = u.AssetImportTask()
    t.filename, t.destination_path, t.destination_name = str(f), '/Game/LaSerena/Juego/Sonidos', f.stem
    t.automated = t.save = t.replace_existing = True
    tareas.append(t)
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tareas)
for n in ('S_LS_Mar', 'S_LS_Motor'):
    s = lib.load_asset('/Game/LaSerena/Juego/Sonidos/' + n)
    s.set_editor_property('looping', True)
    lib.save_loaded_asset(s, False)
len(tareas)
