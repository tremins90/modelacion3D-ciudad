"""Ejecutar en el Python de Unreal con LS_Aguirre_Faro abierto. Devuelve a su sitio la ciudad y el mobiliario desplazados por accidente.

Compara cada actor con SourceArt/Faro/colocacion.json. No borra, no crea y no guarda: después usa Guardar en el editor.
"""
import json
import math
import pathlib
import unreal as u

ac = u.get_editor_subsystem(u.EditorActorSubsystem)
f = pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'SourceArt/Faro/colocacion.json'
datos = json.loads(f.read_text(encoding='utf8'))
movidos, faltan = [], []
actores = {}
for a in ac.get_all_level_actors():
    if str(a.get_folder_path()).startswith(('LaSerena/Faro/Ciudad', 'LaSerena/Faro/Mobiliario')):
        actores[a.get_actor_label()] = a


def revisar(nombre, x, y, z, yaw, esc):
    a = actores.get(nombre)
    if not a:
        faltan.append(nombre)
        return
    p, r, s = a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d()
    giro = max(abs((r.yaw - yaw + 180) % 360 - 180), abs(r.pitch), abs(r.roll))
    if math.dist((p.x, p.y, p.z), (x, y, z)) > .5 or giro > .1 or max(abs(k - esc) for k in (s.x, s.y, s.z)) > .002:
        movidos.append([nombre, [round(k) for k in (p.x, p.y, p.z)]])
        a.modify()
        a.set_actor_location_and_rotation(u.Vector(x, y, z), u.Rotator(yaw=yaw), False, True)
        a.set_actor_scale3d(u.Vector(esc, esc, esc))


with u.ScopedEditorTransaction('Reparar La Serena'):
    for k in datos['mallas']:
        revisar('AF_' + k, 0, 0, 0, 0, 1)
    for k, L in datos['instancias'].items():
        n = k.replace('Obj_', '')
        if n + '_000' in actores:
            for i, (x, y, h, w, e) in enumerate(L):
                revisar('%s_%03d' % (n, i), x * 100, y * 100, h * 100, w, e)
dict(reparados=movidos, faltan=faltan, revisados=len(actores))
