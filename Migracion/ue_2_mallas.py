"""Ejecutar en el Python de Unreal. Importa SourceArt/Faro/*.glb en /Game/LaSerena/Faro/Mallas.

FILTRO limita la importación a los nombres que empiecen por esos prefijos (vacío = todos).
Las mallas existentes se reimportan sobre el mismo recurso y conservan sus referencias.
"""
import asyncio
import json
import pathlib
import unreal as u

FILTRO = ()
lib = u.EditorAssetLibrary
BASE = '/Game/LaSerena/Faro'
src = pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'SourceArt/Faro'
SIN_COLISION = ('Cables', 'Obj_MataPasto', 'Pintura', 'Mar', 'Espuma', 'Horizonte', 'Obj_Arbusto', 'Obj_Agapanto', 'Obj_Matorral', 'Senales', 'Letreros')


def tuberia():
    p = u.InterchangeGenericAssetsPipeline()
    p.material_pipeline.import_materials = False
    p.material_pipeline.texture_pipeline.import_textures = False
    p.asset_type_sub_folders = False
    p.scene_name_sub_folder = False
    p.use_source_name_for_asset = True
    p.mesh_pipeline.generate_lightmap_u_vs = False
    p.mesh_pipeline.build_nanite = True
    o = u.InterchangePipelineStackOverride()
    o.add_pipeline(p)
    return o


hechas, faltan = 0, set()
vigentes = set(json.loads((src / 'colocacion.json').read_text(encoding='utf8'))['mallas'])
archivos = [f for f in sorted(src.glob('*.glb')) if (f.stem[6:] in vigentes or f.stem[6:].startswith('Obj_')) and (not FILTRO or f.stem[6:].startswith(tuple(FILTRO)))]
for i in range(0, len(archivos), 12):
    tareas = []
    for f in archivos[i:i + 12]:
        t = u.AssetImportTask()
        t.filename, t.destination_path, t.destination_name = str(f), BASE + '/Mallas', f.stem
        t.automated, t.save, t.replace_existing, t.options = True, False, True, tuberia()
        tareas.append(t)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tareas)
    for f in archivos[i:i + 12]:
        m = lib.load_asset(BASE + '/Mallas/' + f.stem)
        k = f.stem[6:]
        for j, s in enumerate(m.get_editor_property('static_materials')):
            n = str(s.get_editor_property('material_slot_name'))
            q = BASE + '/Materiales/' + ('M_AF_' if n in ('Mar', 'Espuma') else 'MI_') + n
            if lib.does_asset_exist(q):
                m.set_material(j, lib.load_asset(q))
            else:
                faltan.add(n)
        if not k.startswith(SIN_COLISION):
            m.get_editor_property('body_setup').set_editor_property(
                'collision_trace_flag', u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        if k.startswith(('Obj_Arbol', 'Obj_Arauc', 'Obj_Palma', 'Obj_Arbusto', 'Obj_Agap')):     # sin esto las copas ralean a la distancia
            ns = m.get_editor_property('nanite_settings')
            ns.set_editor_property('shape_preservation', u.NaniteShapePreservation.PRESERVE_AREA)
            m.set_editor_property('nanite_settings', ns)
        if k.startswith('Espuma'):
            ns = m.get_editor_property('nanite_settings')
            ns.set_editor_property('enabled', False)
            m.set_editor_property('nanite_settings', ns)
        lib.save_loaded_asset(m, False)
        hechas += 1
    await asyncio.sleep(0)
[hechas, sorted(faltan), len(lib.list_assets(BASE + '/Mallas', True, False))]
