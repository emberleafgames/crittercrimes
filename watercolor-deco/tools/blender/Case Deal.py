"""Case Deal - website clip for the Case step (Brian, 12/14 comment on the deco draft), same close-up style as Fence.
Owl Capone's card lies on the right with his Case value (Feather Capo, 2) boxed in orange in post (case_proj.json).
Each beat a Feather Capo, as the 3D metallic bottlecap (Tokens/Capo Feather 3D.blend), pops up out of the Case icon
on his card, and the top card of the Crime Deck (far left) is dealt face down into his hand (middle).
Case 2 = two caps, two cards; the second cap bumps the first up into a floating stack of 2, like the Fence clip.
No map, no other players: only the deck, his hand and his card.

blender -b --factory-startup --python-exit-code 1 -P "Case Deal.py" -- --root "<Asset Spread>" --out <dir> [--stills] [--render]
"""
import sys, os, math, json, argparse
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('--root', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--stills', action='store_true'); ap.add_argument('--render', action='store_true')
ap.add_argument('--samples', type=int, default=24); ap.add_argument('--frames', default='frames')
ap.add_argument('--only-still', type=float, nargs='*')
ap.add_argument('--still-samples', type=int, default=12); ap.add_argument('--still-pct', type=int, default=50)
A = ap.parse_args(argv); R = A.root
sys.path.insert(0, os.path.join(R, 'Scripts'))
import bpy
from mathutils import Vector, Euler, Matrix
import ccblend as cc
FPS, MM = 24, 0.001
rad = math.radians
def F(t): return int(round(t * FPS)) + 1
DUR = 6.0
NF = F(DUR)
cc.new_file(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF

IMG_W, IMG_H, CARD_T = 0.0696, 0.0946, 0.32 * MM
def link(d, p, n, loc, rot=(0, 0, 0), name=None):
    return cc.link_component(os.path.join(R, d, n + '.blend'), f'{p}_{n}', location=tuple(loc), rotation=tuple(rot), name=name)
def fcurves_of(ob):
    act = ob.animation_data.action
    try:
        return act.fcurves
    except AttributeError:                       # Blender 5 layered actions
        return act.layers[0].strips[0].channelbags[0].fcurves

cam, tgt = cc.studio(target=(0, 0, 0), cam_loc=(0, -1, 1.5), lens=50,
                     floor_rgba=cc.srgb('#1B1418'), world_rgba=cc.srgb('#C69C5B'), world_strength=0.06,
                     sweep_y=1.6, key=140, fill=30, rim=75)
for n, loc, size in (('Key', (-1.3, -1.0, 2.0), 2.2), ('Fill', (1.5, -0.7, 1.2), 1.6), ('Rim', (0.9, 0.7, 1.9), 1.8)):
    o = bpy.data.objects[n]; o.location = loc; o.data.size = size
cam.constraints.clear(); cam.data.lens = 50; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'
cam.data.clip_start = 0.004

# ------------------------------------------------------------------ layout: deck (left), his hand (middle), Owl Capone (right)
OWL = Vector((0.063, 0.004, 0.0002)); OWL_YAW = rad(-2)
link('Cards', 'CARD', 'Owl Capone', OWL, (0, 0, OWL_YAW), name='Owl Capone')
MO = Matrix.Translation(OWL) @ Matrix.Rotation(OWL_YAW, 4, 'Z')
def owl_pt(u, v, z):
    return MO @ Vector(((u - 0.5) * IMG_W, (0.5 - v) * IMG_H, z))
DECK = Vector((-0.126, 0.010, 0.0)); DECK_TOP = 0.0195                    # same deck as How To Play (top at 19.5 mm)
link('Cards', 'DECK', 'Crime Deck', DECK, (0, 0, rad(3)), name='Crime Deck')
FD = math.pi                                                             # rot.y: face down (sideways flip)
HAND_C = Vector((-0.034, -0.004, 0.0)); STEP = 0.0105; FAN = rad(4.5)
def slot(i, n=5):                                                        # i-th card of a 5-card fan
    k = i - (n - 1) / 2
    return Vector((HAND_C.x + k * STEP, HAND_C.y - abs(k) * 0.0015, CARD_T * (i + 1) + 0.0001)), -k * FAN
CRIMES = ['Berry Pie', 'Acorn Ale', 'Water Gate', 'Turf War', 'The Great Catsby']
cards = []
for i, n in enumerate(CRIMES):
    p, yaw = slot(i)
    c = link('Cards', 'CARD', n, p if i < 3 else DECK + Vector((0, 0, DECK_TOP + 0.0002)),
             (0, FD, yaw if i < 3 else rad(3)), name=f'Hand {i}')
    c.location.z += CARD_T                                               # flipped about its bottom: lift by its thickness
    cards.append(c)

# ------------------------------------------------------------------ camera: angled close-up, slow drift in
def campose(t, elev, azim, dist, aim):
    e, z = rad(elev), rad(azim); T = Vector(aim)
    cam.location = T + Vector((-dist * math.cos(e) * math.sin(z), -dist * math.cos(e) * math.cos(z), dist * math.sin(e)))
    d = (T - cam.location).normalized()
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t))
AIM = Vector((-0.031, 0.006, 0.004))
campose(0.0, 50, -10, 0.405, AIM); campose(DUR, 52, -6, 0.388, AIM + Vector((0.002, 0.001, 0)))

# ------------------------------------------------------------------ the beats: cap pops, card dealt
TICKS = [1.5, 2.9]
SUB = 8
smooth = lambda t: t * t * (3 - 2 * t)
for j, tt in enumerate(TICKS):                                           # deal: deck top -> his hand, face down
    c = cards[3 + j]; p1, yaw1 = slot(3 + j); p1 = p1 + Vector((0, 0, CARD_T))
    p0 = DECK + Vector((0, 0, DECK_TOP + 0.0002 + CARD_T))
    t0, t1 = tt + 0.15, tt + 0.85
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        s = min(1.0, max(0.0, (t - t0) / (t1 - t0))); e = smooth(s)
        p = p0.lerp(p1, e); p.z += 0.035 * 4 * s * (1 - s)                # arc over the gap
        c.location = p
        c.rotation_euler = (rad(-8) * 4 * s * (1 - s), FD, rad(3) + (yaw1 - rad(3)) * e)
        c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)

# second dealt card sits just under the first on the deck until its turn (first card is on top)
for fc in fcurves_of(cards[4]):
    if fc.data_path == 'location' and fc.array_index == 2:
        for k in fc.keyframe_points:
            if k.co.x < F(TICKS[1] + 0.15):
                k.co.y -= CARD_T

# ------------------------------------------------------------------ two Feather Capos pop out of his Case icon
ICON = owl_pt(0.566, 0.207, CARD_T)
CAP_H = 2.51 * MM; STACK = 2.55 * MM; HOVER = 0.011
YAW = rad(-8); TILT = rad(22); G = 0.42
caps = [link('Tokens', 'TOKEN', 'Capo Feather 3D', ICON - Vector((0, 0, 0.02)), name=f'Feather Cap {i + 1}') for i in range(2)]
def b_rise(t, t0):
    if t <= t0: return -CAP_H - 0.002
    s = t - t0
    if s < 0.26:
        e = 1 - (1 - s / 0.26) ** 3
        return -CAP_H - 0.002 + (HOVER + 0.0025 + CAP_H + 0.002) * e
    s -= 0.26
    return HOVER + 0.0025 * math.exp(-s * 9) * math.cos(s * 18)
def a_pop(t, t0):
    if t <= t0: return -CAP_H - 0.002
    s = t - t0
    if s < 0.30:
        e = 1 - (1 - s / 0.30) ** 2.4
        return -CAP_H - 0.002 + (HOVER + 0.005 + CAP_H + 0.002) * e
    s -= 0.30
    return HOVER + 0.005 * math.exp(-s * 7) * math.cos(s * 11)
T1, T2 = TICKS[0] + 0.05, TICKS[1] + 0.05
bob = lambda t: 0.0006 * math.sin(2 * math.pi * max(0.0, t - (T1 + 0.9)) / 1.7)
zA, vA, kicked = 0.0, 0.0, False
dt = 1.0 / FPS / SUB
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    if t <= T2:
        zA = a_pop(t, T1)
    else:
        for j in range(SUB):
            tj = t - (SUB - 1 - j) * dt
            zb = b_rise(tj, T2)
            if kicked:
                vA -= G * dt; zA += vA * dt
            if zA < zb + STACK:
                if not kicked:
                    vb = (b_rise(tj + 1e-3, T2) - zb) / 1e-3
                    vA = max(vb * 1.35, 0.05); kicked = True
                elif vA < 0:
                    vA = -vA * 0.25 if -vA > 0.012 else 0.0
                zA = zb + STACK
    zB = b_rise(t, T2)
    spinA = 2 * math.pi * (1 - (1 - min(1.0, max(0.0, (t - T1) / 0.5))) ** 2)
    spinA += 2 * math.pi * (1 - (1 - min(1.0, max(0.0, (t - T2 - 0.15) / 0.6))) ** 2)   # full turn: art ends upright
    spinB = 2 * math.pi * (1 - (1 - min(1.0, max(0.0, (t - T2) / 0.5))) ** 2)
    for c, z, sp in ((caps[0], zA, spinA), (caps[1], zB, spinB)):
        lift = max(0.0, min(1.0, (z + CAP_H) / (HOVER + CAP_H)))
        c.location = (ICON.x, ICON.y, ICON.z + z + (bob(t) if t > T1 + 0.9 else 0.0))
        c.rotation_euler = Euler((TILT * lift, 0, YAW + sp), 'ZXY')
        c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)

for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        for fc in fcurves_of(ob):
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
            fc.update()

cc.render_settings(1440, 960, A.samples, gpu=True, exposure=-0.5)
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
os.makedirs(A.out, exist_ok=True)

# glow anchors for post (fglow.py): Owl Capone's Case icon + value 2
from bpy_extras.object_utils import world_to_camera_view
def P(v):
    q = world_to_camera_view(sc, cam, v); return [round(q.x * 1440, 1), round((1 - q.y) * 960, 1)]
proj = {}
for f in range(1, NF + 1):
    sc.frame_set(f)
    box = [P(owl_pt(u, v, CARD_T + 0.0002)) for u, v in ((0.490, 0.157), (0.717, 0.157), (0.717, 0.273), (0.490, 0.273))]
    proj[f - 1] = dict(box=box, caps=[P(c.matrix_world.translation + Vector((0, 0, CAP_H / 2))) for c in caps])
json.dump(dict(fps=FPS, box_shift=0, ticks=TICKS, frames=proj), open(os.path.join(A.out, 'case_proj.json'), 'w'))

if A.stills:
    sc.render.resolution_percentage = A.still_pct; sc.cycles.samples = A.still_samples
    for s_ in (A.only_still or (0.2, 1.8, 2.2, 3.2, 3.6, 5.5)):
        sc.frame_set(F(s_)); sc.render.filepath = os.path.join(A.out, f'check_case_{s_:05.2f}.png')
        bpy.ops.render.render(write_still=True); print('case: still', s_, flush=True)
    sc.render.resolution_percentage = 100; sc.cycles.samples = A.samples
if A.render:
    fd = os.path.join(A.out, A.frames); os.makedirs(fd, exist_ok=True)
    for f in range(1, NF + 1):
        p = os.path.join(fd, f'f_{f - 1:04d}.png')
        if os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); print('case: frame', f - 1, flush=True)
    print('case: done', flush=True)
