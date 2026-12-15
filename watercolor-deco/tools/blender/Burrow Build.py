"""Burrow Build v1 - website clip for the 'Build Burrows at the Scenes of your Crimes' section (Brian, 12/15 comment).
Close-up of Lucy's player mat with the park map behind it. Her cache holds one of each material (Leaves 3 leftmost,
then Grass 2, Bark 4, Sticks 1, Mud 5, number sides up). The Leaves token lifts out of the cache and drops toward her
first burrow slot; the yellow burrow disc it displaces pops up, coin-flips through the air and lands on The MET (her
scene of the crime) on the map. The token settles into the slot, flips from its 3 to its leaf side, a gold +3 rises,
and Lucy's car hops 3 streets (E 24th -> E 27th). The rest of the cache slides left to close the gap.

blender -b --factory-startup --python-exit-code 1 -P "Burrow Build.py" -- --root "<Asset Spread>" --out <dir> [--stills] [--render]
"""
import sys, os, math, json, argparse
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('--root', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--stills', action='store_true'); ap.add_argument('--render', action='store_true')
ap.add_argument('--samples', type=int, default=24); ap.add_argument('--frames', default='frames')
ap.add_argument('--only-still', type=float, nargs='*'); ap.add_argument('--still-samples', type=int, default=12)
ap.add_argument('--still-pct', type=int, default=50); ap.add_argument('--cpu', action='store_true')
A = ap.parse_args(argv); R = A.root
sys.path.insert(0, os.path.join(R, 'Scripts'))
import bpy, mathutils
from mathutils import Vector, Euler, Matrix
import ccblend as cc
FPS, MM = 24, 0.001
rad = math.radians
def F(t): return int(round(t * FPS)) + 1
DUR = 5.4
NF = F(DUR)
cc.new_file(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF

def link(d, p, n, loc, rot=(0, 0, 0), name=None):
    return cc.link_component(os.path.join(R, d, n + '.blend'), f'{p}_{n}', location=tuple(loc), rotation=tuple(rot), name=name)
def fcurves_of(ob):
    act = ob.animation_data.action
    try:
        return act.fcurves
    except AttributeError:
        return act.layers[0].strips[0].channelbags[0].fcurves
smooth = lambda s: s * s * (3 - 2 * s)
clamp = lambda x: max(0.0, min(1.0, x))
def phase(t, t0, t1): return clamp((t - t0) / (t1 - t0))

# ------------------------------------------------------------------ geometry (same numbers as How To Play v4)
TOK_T, DISC_T, CAR_T = 2.5 * MM, 4.0 * MM, 2.5 * MM
MAP = Vector((0.0, 0.12)); MAP_W, MAP_H = 0.9906, 0.254; MAP_T = 0.002
def mpx(px, py): return Vector(((px / 7803 - 0.5) * MAP_W + MAP.x, (0.5 - py / 2003) * MAP_H + MAP.y))
def street(k):
    p = mpx(115.5 + (k - 1) * 154.5, 1883); return Vector((p.x, p.y, MAP_T + 0.05 * MM))
MET = mpx(3300, 1354); MET = Vector((MET.x, MET.y, MAP_T))
MAT_X, MAT_Y = 0.0, -0.062; MAT_Z = 0.0014; MAT_TOP = MAT_Z + 2.5 * MM
def matpx(px, py, z=MAT_TOP):
    return Vector((MAT_X + (px / 3244 - 0.5) * 0.27466, MAT_Y + (0.5 - py / 893) * 0.07561, z))
SLOT_PX = [(974, 672), (1207, 672), (1440, 672), (1776, 672), (2010, 672), (2244, 672), (2586, 672), (2820, 672), (3054, 672)]
TOK_CACHE_PX = [(1626 + 245 * i, 140) for i in range(7)]
slot = lambda i: matpx(*SLOT_PX[i])
cache = lambda i: matpx(*TOK_CACHE_PX[i])

# ------------------------------------------------------------------ studio + camera
cam, tgt = cc.studio(target=(0, 0, 0), cam_loc=(0, -1, 1.5), lens=50,
                     floor_rgba=cc.srgb('#1B1418'), world_rgba=cc.srgb('#C69C5B'), world_strength=0.06,
                     sweep_y=1.6, key=140, fill=30, rim=75)
for n, loc, size in (('Key', (-1.3, -1.0, 2.0), 2.2), ('Fill', (1.5, -0.7, 1.2), 1.6), ('Rim', (0.9, 0.7, 1.9), 1.8)):
    o = bpy.data.objects[n]; o.location = loc; o.data.size = size
cam.constraints.clear(); cam.data.lens = 50; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'
cam.data.clip_start = 0.004
def campose(t, elev, azim, dist, aim):
    e, z = rad(elev), rad(azim); T = Vector(aim)
    cam.location = T + Vector((-dist * math.cos(e) * math.sin(z), -dist * math.cos(e) * math.cos(z), dist * math.sin(e)))
    d = (T - cam.location).normalized()
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t))
AIM = Vector((0.0, -0.008, 0.0))
campose(0.0, 60, -4, 0.395, AIM); campose(DUR, 62, -2, 0.380, AIM + Vector((0.002, 0.002, 0)))

# ------------------------------------------------------------------ the board pieces
link('Boards', 'BOARD', 'Central Park Map', (MAP.x, MAP.y, 0), name='Map')
link('Mats', 'MAT', 'Player Mat', (MAT_X, MAT_Y, MAT_Z), name='Lucy Mat')
PERFRAME = set()
import random
rng = random.Random(7)
discs = [link('Tokens', 'TOKEN', 'Burrow Yellow', slot(i), (0, 0, rad(rng.uniform(0, 360))), name=f'Disc {i}') for i in range(9)]
CACHE = [('Leaves', 3), ('Grass', 2), ('Bark', 4), ('Sticks', 1), ('Mud', 5)]
toks = [link('Tokens', 'TOKEN', f'{m} {v}', cache(i), (0, 0, rad(rng.uniform(-3, 3))), name=f'Cache {m}') for i, (m, v) in enumerate(CACHE)]
car = link('Tokens', 'TOKEN', 'Lucy Car', street(24), name='Lucy Car')
leaf, disc = toks[0], discs[0]
for o in (leaf, disc, car, *toks[1:]): PERFRAME.add(o.name)

# ------------------------------------------------------------------ timing
T_LIFT, T_OVER = 0.55, 1.25          # leaf leaves the cache, arrives hovering over slot 0
T_POP, T_LAND = 1.05, 2.35           # disc pushed out, lands on The MET
T_DOWN0, T_DOWN1 = 1.30, 1.55        # leaf sets into the slot (number side up)
T_FLIP0, T_FLIP1 = 1.80, 2.25        # leaf flips to its leaf side
T_CAR = 2.35; HOP = 0.36; GAP = 0.06 # car hops 3 streets
T_SLIDE = 0.95                       # the rest of the cache slides left

HOVER = 0.009
leaf_rot0 = leaf.rotation_euler.z
def leaf_at(t):
    a, b = cache(0), slot(0)
    rot_y, z_extra = 0.0, 0.0
    if t <= T_LIFT: p = a.copy()
    elif t <= T_OVER:
        s = smooth(phase(t, T_LIFT, T_OVER))
        p = a.lerp(b, s); p.z = a.z + HOVER * s + 0.030 * math.sin(math.pi * s)
    elif t <= T_DOWN0: p = b + Vector((0, 0, HOVER))
    elif t <= T_DOWN1:
        s = smooth(phase(t, T_DOWN0, T_DOWN1)); p = b + Vector((0, 0, HOVER * (1 - s)))
    else: p = b.copy()
    if t > T_FLIP0:
        s = smooth(phase(t, T_FLIP0, T_FLIP1))
        rot_y = math.pi * s
        z_extra = 0.011 * math.sin(math.pi * s) + TOK_T * s      # lift clear while on edge; origin ends on top
    p = p + Vector((0, 0, z_extra))
    return p, Euler((0, rot_y, leaf_rot0), 'XYZ')

disc_rot0 = disc.rotation_euler.z
D_C = DISC_T / 2
def disc_at(t):
    a, b = slot(0), MET + Vector((0.0, 0.0, 0))
    if t <= T_POP: return a.copy(), Euler((0, 0, disc_rot0), 'XYZ')
    if t <= T_LAND:
        s = phase(t, T_POP, T_LAND); e = smooth(s)
        c = a.lerp(b, e) + Vector((0, 0, D_C + 0.070 * math.sin(math.pi * s) + 0.004 * math.sin(math.pi * min(1, s * 4))))
        flip = 4 * math.pi * (1 - (1 - s) ** 1.6)                 # two full coin turns, emblem lands up
        R = Euler((flip, 0, disc_rot0 + rad(80) * s), 'ZXY')
    else:
        s = t - T_LAND
        bump = 0.004 * math.exp(-s * 9) * abs(math.sin(s * 20))
        c = b + Vector((0, 0, D_C + bump)); R = Euler((0, 0, disc_rot0 + rad(80)), 'ZXY')
    off = R.to_matrix() @ Vector((0, 0, -D_C))                    # origin is the disc's bottom centre
    return c + off, R

def car_at(t):
    k, pitch, lift = 24.0, 0.0, 0.0
    for i in range(3):
        t0 = T_CAR + i * (HOP + GAP)
        if t >= t0 + HOP: k = 25.0 + i
        elif t > t0:
            s = (t - t0) / HOP; k = 24.0 + i + smooth(s); lift = 4 * 0.008 * s * (1 - s)
            pitch = -rad(18) * (1 - 2 * s) * 4 * s * (1 - s)
    p = street(24).lerp(street(25), k - 24.0); p.z += lift
    return p, Euler((0, pitch, 0), 'XYZ')

tok_rot = [o.rotation_euler.z for o in toks]
def tok_at(j, t):
    a, b = cache(j), cache(j - 1)
    s = smooth(phase(t, T_SLIDE + 0.12 * (j - 1), T_SLIDE + 0.12 * (j - 1) + 0.45))
    p = a.lerp(b, s); p.z += 0.004 * math.sin(math.pi * s)
    return p, Euler((0, 0, tok_rot[j]), 'XYZ')

for f in range(1, NF + 1):
    t = (f - 1) / FPS
    for ob, (p, r) in ((leaf, leaf_at(t)), (disc, disc_at(t)), (car, car_at(t)), *[(toks[j], tok_at(j, t)) for j in range(1, 5)]):
        ob.location = p; ob.rotation_mode = r.order; ob.rotation_euler = r
        ob.keyframe_insert('location', frame=f); ob.keyframe_insert('rotation_euler', frame=f)

# gold +3: drawn in post (render-me: highlights in post) from burrow_proj.json
for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        for fc in fcurves_of(ob):
            for k in fc.keyframe_points:
                if ob.name in PERFRAME: k.interpolation = 'LINEAR'
                else: k.interpolation = 'BEZIER'; k.handle_left_type = 'AUTO_CLAMPED'; k.handle_right_type = 'AUTO_CLAMPED'
            fc.update()

cc.render_settings(1440, 960, A.samples, gpu=not A.cpu, exposure=-0.5)
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
os.makedirs(A.out, exist_ok=True)

# screen anchors for post: the slot the leaf drops into, the disc and the car
from bpy_extras.object_utils import world_to_camera_view
def P(v):
    q = world_to_camera_view(sc, cam, v); return [round(q.x * 1440, 1), round((1 - q.y) * 960, 1)]
proj = {}
for f in range(1, NF + 1):
    sc.frame_set(f)
    proj[f - 1] = dict(slot=P(slot(0) + Vector((0, 0, TOK_T))), above=P(slot(0) + Vector((0, 0.040, 0.016))),
                       disc=P(disc.matrix_world.translation), car=P(car.matrix_world.translation))
json.dump(dict(fps=FPS, t_flip=T_FLIP1, frames=proj), open(os.path.join(A.out, 'burrow_proj.json'), 'w'))
if A.stills:
    sc.render.resolution_percentage = A.still_pct; sc.cycles.samples = A.still_samples
    for s_ in (A.only_still or (0.0, 0.9, 1.4, 1.7, 2.05, 2.6, 3.4, 5.3)):
        sc.frame_set(F(s_)); sc.render.filepath = os.path.join(A.out, f'check_burrow_{s_:05.2f}.png')
        bpy.ops.render.render(write_still=True); print('burrow: still', s_, flush=True)
    sc.render.resolution_percentage = 100; sc.cycles.samples = A.samples
if A.render:
    fd = os.path.join(A.out, A.frames); os.makedirs(fd, exist_ok=True)
    for f in range(1, NF + 1):
        p = os.path.join(fd, f'f_{f - 1:04d}.png')
        if os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); print('burrow: frame', f - 1, flush=True)
    print('burrow: done', flush=True)
