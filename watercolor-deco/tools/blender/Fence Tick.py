"""Fence Tick v3 - website clip for the Fence step (Brian, 12/14 comments on the deco draft).
Angled 3D view of two cards on the table: Vixcent Mangano (left; her Fence value 2 next to the Fence Capo glows
orange, box drawn in post from fence_proj.json) and the heist Persistence of Meowmory (right) with a brown (acorn) die
on its food square. The die ticks down 5 -> 4 -> 3, a gold +1 rising off it each tick: Fence 2 drains 2 points.
v3 (Brian's comment on v2):
  - a strip of the map's street (E 22nd .. E 26th, cut from Central Park Map.png) runs along the bottom edge,
    under the cards; Vixcent's score car hops E 23rd -> E 24th -> E 25th, one hop per tick / +1
  - each tick a Flame Capo, as the new 3D metallic bottlecap (Tokens/Capo Flame 3D.blend), pops up out of the
    Fence icon on her card; the second one bumps the first up and they settle into a floating stack of 2

blender -b --factory-startup --python-exit-code 1 -P "Fence Tick.py" -- --root "<Asset Spread>" --out <dir> [--stills] [--render]
"""
import sys, os, math, json, argparse
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('--root', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--stills', action='store_true'); ap.add_argument('--render', action='store_true')
ap.add_argument('--samples', type=int, default=24); ap.add_argument('--frames', default='frames3')
ap.add_argument("--only-still", type=float, nargs="*"); ap.add_argument('--still-samples', type=int, default=12); ap.add_argument('--still-pct', type=int, default=50)
A = ap.parse_args(argv); R = A.root
sys.path.insert(0, os.path.join(R, 'Scripts'))
import bpy, mathutils
from mathutils import Vector, Euler, Matrix
import ccblend as cc
FPS, MM = 24, 0.001
rad = math.radians
def F(t): return int(round(t * FPS)) + 1
DUR = 6.5
NF = F(DUR)
cc.new_file(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF

IMG_W, IMG_H, CARD_T = 0.0696, 0.0946, 0.32 * MM
DIE_Z = CARD_T + 0.006
def link(d, p, n, loc, rot=(0, 0, 0), name=None):
    return cc.link_component(os.path.join(R, d, n + '.blend'), f'{p}_{n}', location=tuple(loc), rotation=tuple(rot), name=name)
def card_pt(c, u, v, z=0.0):
    return Vector((c.x + (u - 0.5) * IMG_W, c.y + (0.5 - v) * IMG_H, c.z + z))
def die_euler(value, spin=0.0):
    base = {1: (0, 0), 2: (-90, 0), 3: (0, -90), 4: (0, 90), 5: (90, 0), 6: (180, 0)}[value]
    return Euler((rad(base[0]), rad(base[1]), rad(spin)), 'XYZ')
def kf(o, t, loc=None, rot=None, scl=None):
    f = F(t)
    if loc is not None: o.location = Vector(loc); o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scl is not None: o.scale = (scl,) * 3; o.keyframe_insert('scale', frame=f)
def fcurves_of(ob):
    act = ob.animation_data.action
    try:
        return act.fcurves
    except AttributeError:                       # Blender 5 layered actions
        return act.layers[0].strips[0].channelbags[0].fcurves
PERFRAME = set()                                 # objects keyed every frame (keep LINEAR)

cam, tgt = cc.studio(target=(0, 0, 0), cam_loc=(0, -1, 1.5), lens=50,
                     floor_rgba=cc.srgb('#1B1418'), world_rgba=cc.srgb('#C69C5B'), world_strength=0.06,
                     sweep_y=1.6, key=140, fill=30, rim=75)
for n, loc, size in (('Key', (-1.3, -1.0, 2.0), 2.2), ('Fill', (1.5, -0.7, 1.2), 1.6), ('Rim', (0.9, 0.7, 1.9), 1.8)):
    o = bpy.data.objects[n]; o.location = loc; o.data.size = size
cam.constraints.clear(); cam.data.lens = 50; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'
cam.data.clip_start = 0.004

VIX = Vector((-0.0385, 0.0, 0.0002)); HEIST = Vector((0.0385, 0.0, 0.0002))
link('Cards', 'CARD', 'Vixcent Mangano', VIX, (0, 0, rad(2)), name='Vixcent')
link('Cards', 'CARD', 'Persistence of Meowmory', HEIST, (0, 0, rad(-2)), name='Heist')
MV = Matrix.Translation(VIX) @ Matrix.Rotation(rad(2), 4, 'Z')          # Vixcent card frame
def vix_pt(u, v, z):
    return MV @ Vector(((u - 0.5) * IMG_W, (0.5 - v) * IMG_H, z))

# ------------------------------------------------------------------ street strip (bottom of the Central Park Map)
MAP_PNG = os.path.join(R, 'Textures', 'Boards', 'Central Park Map.png')
MAP_PXW, MAP_PXH = 7803, 2003
PX = 990.6 / MAP_PXW * MM                       # metres per map pixel
BOARD_T = 2.0 * MM
def street_px(k): return 115.5 + (k - 1) * 154.5     # same as How To Play v4 street(k)
LANE_PY = 1883
SX0 = street_px(24)                              # E 24th sits at world x = 0
X0, X1 = SX0 - 1100, SX0 + 1100                  # 280 mm of street (E 16th .. E 31st)
Y0, Y1 = 1745, MAP_PXH                           # park railing down to the board edge
STRIP_TOP = -0.0525                              # world y of the strip's north edge (just below the cards)
strip_w, strip_h = (X1 - X0) * PX, (Y1 - Y0) * PX
strip_c = Vector((((X0 + X1) / 2 - SX0) * PX, STRIP_TOP - strip_h / 2, 0))
street = cc.flat_piece('Street', strip_w / MM, strip_h / MM, BOARD_T / MM, MAP_PNG, radius_mm=0,
                       edge_rgba=(0.30, 0.27, 0.22, 1))
street.data.materials[0] = cc.mat_image('Street_top', MAP_PNG, sat=1.05, rough=0.6,
                                        crop=(X0 / MAP_PXW, 1 - Y1 / MAP_PXH, X1 / MAP_PXW, 1 - Y0 / MAP_PXH))
street.location = strip_c
LANE_Y = STRIP_TOP - (LANE_PY - Y0) * PX
def street_xy(k): return Vector(((street_px(k) - SX0) * PX, LANE_Y, BOARD_T + 0.05 * MM))

# ------------------------------------------------------------------ camera: angled 3D view, street along the bottom
def campose(t, elev, azim, dist, aim):
    e, z = rad(elev), rad(azim); T = Vector(aim)
    cam.location = T + Vector((-dist * math.cos(e) * math.sin(z), -dist * math.cos(e) * math.cos(z), dist * math.sin(e)))
    d = (T - cam.location).normalized()
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t))
AIM = Vector((0.0, -0.015, 0.004))
campose(0.0, 50, -10, 0.338, AIM); campose(DUR, 52, -6, 0.322, AIM + Vector((0.002, 0.001, 0)))

# ------------------------------------------------------------------ die on the heist's food square, ticking 5 -> 4 -> 3
SLOT = card_pt(HEIST, 0.17, 0.765, DIE_Z)
die = link('Dice', 'DIE', 'Brown Die', SLOT, name='Fence die')
spin = -2
kf(die, 0.0, SLOT, die_euler(5, spin))
TICKS = [(1.9, 4), (3.1, 3)]
cur = 5
for tt, v in TICKS:
    kf(die, tt, SLOT, die_euler(cur, spin))
    kf(die, tt + 0.16, SLOT + Vector((0, 0, 0.011)), None)
    kf(die, tt + 0.34, SLOT + Vector((0, 0, 0.004)), die_euler(v, spin))
    kf(die, tt + 0.44, SLOT, die_euler(v, spin)); cur = v
kf(die, DUR, SLOT, die_euler(cur, spin))

# gold +1 rising off the die each tick
fnt = bpy.data.fonts.load(os.path.join(R, '04 Branding Kit', 'Fonts', 'limelight-latin-400-normal.ttf'), check_existing=True)
gm = bpy.data.materials.new('Gold Glow'); gm.use_nodes = True; nt = gm.node_tree
nt.nodes.remove(nt.nodes['Principled BSDF']); em = nt.nodes.new('ShaderNodeEmission')
em.inputs['Color'].default_value = cc.srgb('#F4C66A'); em.inputs['Strength'].default_value = 7.0
nt.links.new(em.outputs['Emission'], nt.nodes['Material Output'].inputs['Surface'])
for i, (tt, v) in enumerate(TICKS):
    cu = bpy.data.curves.new(f'Plus{i}', 'FONT'); cu.body = '+1'; cu.font = fnt; cu.size = 0.016
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0012; cu.materials.append(gm)
    o = bpy.data.objects.new(f'Plus{i}', cu); sc.collection.objects.link(o); o.visible_shadow = False
    c_ = o.constraints.new('TRACK_TO'); c_.target = cam; c_.track_axis = 'TRACK_Z'; c_.up_axis = 'UP_Y'
    p0 = SLOT + Vector((0.020, 0.004, 0.016))
    kf(o, 0.0, p0, scl=1e-4); kf(o, tt + 0.2, p0, scl=1e-4)
    kf(o, tt + 0.42, p0 + Vector((0, 0, 0.006)), scl=1.15); kf(o, tt + 0.55, scl=1.0)
    kf(o, tt + 1.05, p0 + Vector((0, 0, 0.016)), scl=1.0); kf(o, tt + 1.25, p0 + Vector((0, 0, 0.019)), scl=1e-4)

# ------------------------------------------------------------------ Vixcent's score car: E 23rd -> 24th -> 25th
car = link('Tokens', 'TOKEN', 'Vixcent Car', street_xy(23), name='Vixcent Car')
PERFRAME.add(car.name)
smooth = lambda t: t * t * (3 - 2 * t)
HOP = 0.46
def car_at(t):
    k, pitch, lift = 23.0, 0.0, 0.0
    for i, (tt, _) in enumerate(TICKS):
        if t >= tt + HOP:
            k = 24.0 + i
        elif t > tt:
            s = (t - tt) / HOP
            k = 23.0 + i + smooth(s); lift = 4 * 0.007 * s * (1 - s)
            pitch = -rad(18) * (1 - 2 * s) * 4 * s * (1 - s)      # nose up going up, down coming down
    p = street_xy(23).lerp(street_xy(24), k - 23.0); p.z += lift
    return p, pitch

# ------------------------------------------------------------------ two Flame Capos pop out of Vixcent's Fence icon
ICON = vix_pt(0.775, 0.207, CARD_T)              # centre of the purple Fence Capo icon on her card
CAP_H = 2.51 * MM                                # height of the 3D cap (Capo <Name> 3D.blend)
STACK = 2.55 * MM                                 # the upper cap sits right on top of the one below
HOVER = 0.011                                    # the stack floats this far above the card
YAW = rad(-14)                                   # art upright to the camera
TILT = rad(22)                                   # tops tipped toward the camera
caps = [link('Tokens', 'TOKEN', 'Capo Flame 3D', ICON - Vector((0, 0, 0.02)), name=f'Flame Cap {i + 1}') for i in range(2)]
for c in caps: PERFRAME.add(c.name)
G = 0.42                                         # toy gravity, m/s^2: an 8 mm hop lasts ~0.4 s
SUB = 8
def b_rise(t, t0):
    """Cap B (second): shoots up out of the icon to the hover height, small overshoot, settles."""
    if t <= t0: return -CAP_H - 0.002
    s = t - t0
    if s < 0.26:
        e = 1 - (1 - s / 0.26) ** 3
        return -CAP_H - 0.002 + (HOVER + 0.0025 + CAP_H + 0.002) * e
    s -= 0.26
    return HOVER + 0.0025 * math.exp(-s * 9) * math.cos(s * 18)
def a_pop(t, t0):
    """Cap A (first) on its own: pops up past the hover height, falls back, a little bounce, then floats."""
    if t <= t0: return -CAP_H - 0.002
    s = t - t0
    if s < 0.30:
        e = 1 - (1 - s / 0.30) ** 2.4
        return -CAP_H - 0.002 + (HOVER + 0.005 + CAP_H + 0.002) * e
    s -= 0.30
    return HOVER + 0.005 * math.exp(-s * 7) * math.cos(s * 11)
T1, T2 = TICKS[0][0] + 0.05, TICKS[1][0] + 0.05
bob = lambda t: 0.0006 * math.sin(2 * math.pi * max(0.0, t - (T1 + 0.9)) / 1.7)
traj = []                                        # (zA, spinA, zB, spinB) per frame, relative to the card
zA, vA, kicked = 0.0, 0.0, False
dt = 1.0 / FPS / SUB
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    if t <= T2:
        zA = a_pop(t, T1)
    else:
        # cap B arriving from below knocks cap A up; A then falls back and lands on B's top (rims nest)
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
    traj.append((zA, spinA, zB, spinB))
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    zA, spinA, zB, spinB = traj[f - 1]
    for c, z, sp, t0 in ((caps[0], zA, spinA, T1), (caps[1], zB, spinB, T2)):
        lift = max(0.0, min(1.0, (z + CAP_H) / (HOVER + CAP_H)))          # tip toward camera as it rises
        z_world = ICON.z + z + (bob(t) if t > T1 + 0.9 else 0.0)
        c.location = (ICON.x, ICON.y, z_world)
        c.rotation_euler = Euler((TILT * lift, 0, YAW + sp), 'ZXY')
        c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
    p, pitch = car_at(t)
    car.location = p; car.rotation_euler = (0, pitch, 0)
    car.keyframe_insert('location', frame=f); car.keyframe_insert('rotation_euler', frame=f)

for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        for fc in fcurves_of(ob):
            for k in fc.keyframe_points:
                if ob.name in PERFRAME:
                    k.interpolation = 'LINEAR'
                else:
                    k.interpolation = 'BEZIER'; k.handle_left_type = 'AUTO_CLAMPED'; k.handle_right_type = 'AUTO_CLAMPED'
            fc.update()

cc.render_settings(1440, 960, A.samples, gpu=True, exposure=-0.5)
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
os.makedirs(A.out, exist_ok=True)

# glow anchors for post: Vixcent's Fence icon + value 2, the die, the caps and the car
from bpy_extras.object_utils import world_to_camera_view
def P(v):
    q = world_to_camera_view(sc, cam, v); return [round(q.x * 1440, 1), round((1 - q.y) * 960, 1)]
proj = {}
for f in range(1, NF + 1):
    sc.frame_set(f)
    box = [P(vix_pt(u, v, CARD_T + 0.0002)) for u, v in ((0.701, 0.157), (0.924, 0.157), (0.924, 0.273), (0.701, 0.273))]   # true icon + 2 box (no post shift needed)
    proj[f - 1] = dict(box=box, die=P(die.matrix_world.translation),
                       caps=[P(c.matrix_world.translation + Vector((0, 0, CAP_H / 2))) for c in caps],
                       car=P(car.matrix_world.translation))
json.dump(dict(fps=FPS, box_shift=0, ticks=[t for t, _ in TICKS], frames=proj), open(os.path.join(A.out, 'fence_proj.json'), 'w'))

if A.stills:
    sc.render.resolution_percentage = A.still_pct; sc.cycles.samples = A.still_samples
    for s_ in (A.only_still or (0.2, 2.15, 2.45, 3.25, 3.45, 3.8, 6.0)):
        sc.frame_set(F(s_)); sc.render.filepath = os.path.join(A.out, f'check3_fence_{s_:05.2f}.png')
        bpy.ops.render.render(write_still=True); print('fence: still', s_, flush=True)
    sc.render.resolution_percentage = 100; sc.cycles.samples = A.samples
if A.render:
    fd = os.path.join(A.out, A.frames); os.makedirs(fd, exist_ok=True)
    for f in range(1, NF + 1):
        p = os.path.join(fd, f'f_{f - 1:04d}.png')
        if os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); print('fence: frame', f - 1, flush=True)
    print('fence: done', flush=True)
