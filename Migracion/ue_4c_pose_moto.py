"""Ejecutar en el Python de Unreal. Crea AN_LS_Moto: postura de conducción calculada sobre el esqueleto del maniquí.

Parte de la animación de reposo y resuelve piernas y brazos para que pies y manos lleguen a pisaderas y manubrio de Obj_Moto.
"""
import unreal as u

lib, M, A = u.EditorAssetLibrary, u.MathLibrary, u.AnimationLibrary
D = '/Game/LaSerena/Juego/AN_LS_Moto'
base = lib.load_asset('/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle')
rifle = lib.load_asset('/Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS')
seq = lib.load_asset(D) if lib.does_asset_exist(D) else lib.duplicate_asset(base.get_path_name().split('.')[0], D)
V = u.Vector
PADRE = {'pelvis': 'root'}
for c in (['pelvis', 'spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05', 'neck_01', 'neck_02', 'head'],
          *[['spine_05', 'clavicle_' + l, 'upperarm_' + l, 'lowerarm_' + l, 'hand_' + l] for l in 'lr'],
          *[['pelvis', 'thigh_' + l, 'calf_' + l, 'foot_' + l, 'ball_' + l] for l in 'lr'],
          *[['hand_' + l] + (['%s_metacarpal_%s' % (d, l)] if d != 'thumb' else []) + ['%s_0%d_%s' % (d, i, l) for i in (1, 2, 3)]
            for l in 'lr' for d in ('thumb', 'index', 'middle', 'ring', 'pinky')]):
    for a, b in zip(c, c[1:]):
        PADRE[b] = a
loc = {b: A.get_bone_pose_for_time(base, b, 0.0, False) for b in ['root'] + list(PADRE)}
for b in PADRE:
    if any(d in b for d in ('thumb', 'index', 'middle', 'ring', 'pinky')):
        loc[b] = A.get_bone_pose_for_time(rifle, b, 0.0, False)


def mundo(b):
    return loc[b] if b == 'root' else M.compose_transforms(loc[b], mundo(PADRE[b]))


def girar(b, q):
    """Gira el hueso en el espacio del personaje sin mover su origen."""
    p, t = mundo(PADRE[b]).rotation, mundo(b).rotation
    n = M.multiply_quat_quat(M.quat_inversed(p), M.multiply_quat_quat(q, t))
    loc[b] = u.Transform(loc[b].translation, n.rotator(), loc[b].scale3d)


def eje(v, g):
    return M.quat_make_from_euler(V(0, 0, 0)) if g == 0 else M.conv_rotator_to_quaternion(M.rotator_from_axis_and_angle(v, g))


def apuntar(b, hijo, meta):
    girar(b, M.quat_find_between_vectors(mundo(hijo).translation - mundo(b).translation, meta - mundo(b).translation))


def pierna(a, b, c, meta, polo):
    o = mundo(a).translation
    l1, l2 = (mundo(b).translation - o).length(), (mundo(c).translation - mundo(b).translation).length()
    d = meta - o
    L = min(d.length(), (l1 + l2) * .995)
    n = d.normal()
    k = (l1 * l1 + L * L - l2 * l2) / (2 * L)
    h = max(0, l1 * l1 - k * k) ** .5
    p = (polo - n * polo.dot(n)).normal()
    apuntar(a, b, o + n * k + p * h)
    apuntar(b, c, o + n * L)


def marco(f, g):
    f = f.normal()
    return M.make_rot_from_xy(f, g).quaternion()


# Espacio del personaje: +Y adelante, +X izquierda, Z arriba (cm). Medidas de Obj_Moto
X = V(1, 0, 0)
piso = {l: mundo('foot_' + l).rotation for l in 'lr'}
loc['pelvis'] = u.Transform(V(0, -27, 97), loc['pelvis'].rotation.rotator(), loc['pelvis'].scale3d)
signo = -1 if M.quat_rotate_vector(eje(X, 20), V(0, 0, 1)).y > 0 else 1    # sentido que inclina hacia adelante
ade = lambda g: eje(X, -signo * g)
girar('pelvis', ade(12))
for b, g in (('spine_01', 5), ('spine_02', 5), ('spine_03', 4), ('spine_04', 3), ('neck_01', -10), ('head', -13)):
    girar(b, ade(g))
for l, s in (('l', 1), ('r', -1)):
    pierna('thigh_' + l, 'calf_' + l, 'foot_' + l, V(s * 19, -3, 43), V(s * .28, 1, .35))
    q = M.multiply_quat_quat(piso[l], M.quat_inversed(mundo('foot_' + l).rotation))
    girar('foot_' + l, q)
    pierna('upperarm_' + l, 'lowerarm_' + l, 'hand_' + l, V(s * 35, 27, 111), V(s * .8, -.35, -.6))
    m = mundo('hand_' + l).translation
    dedos = mundo('middle_01_' + l).translation - m
    ancho = mundo('index_01_' + l).translation - mundo('pinky_01_' + l).translation
    girar('hand_' + l, M.multiply_quat_quat(marco(V(-s * .1, .93, -.36), V(-s, 0, 0)), M.quat_inversed(marco(dedos, ancho))))
c = seq.controller
n = A.get_num_keys(seq) if hasattr(A, 'get_num_keys') else A.get_num_frames(seq) + 1
c.open_bracket('Postura de moto', False)
ok = []
for b in ['root'] + list(PADRE):
    t = loc[b]
    q = t.rotation
    if not c.set_bone_track_keys(b, [t.translation] * n, [q] * n, [t.scale3d] * n, False):
        c.add_bone_curve(b, False)
        ok.append([b, c.set_bone_track_keys(b, [t.translation] * n, [q] * n, [t.scale3d] * n, False)])
c.close_bracket(False)
lib.save_loaded_asset(seq, False)
[n, ok[:5], {b: [round(k, 1) for k in mundo(b).translation.to_tuple()] for b in ('pelvis', 'head', 'hand_l', 'hand_r', 'foot_l', 'calf_l')}]
