"""Fence Tick - website clip for the Fence step (Brian, 12/14 comment on the deco draft).
Angled 3D view of two cards on the table: Vixcent Mangano (left; his Fence value 2 next to the Fence Capo glows,
glow drawn in post from fence_proj.json) and the heist Persistence of Meowmory (right) with a brown (acorn) die on its
food square. The die ticks down 5 -> 4 -> 3, a gold +1 rising off it each tick: Fence 2 drains 2 points.

blender -b --factory-startup --python-exit-code 1 -P "Fence Tick.py" -- --root "<Asset Spread>" --out <dir> [--stills] [--render]
"""
import sys, os, math, json, argparse
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('--root', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--stills', action='store_true'); ap.add_argument('--render', action='store_true')
ap.add_argument('--samples', type=int, default=24)
A = ap.parse_args(argv); R = A.root
sys.path.insert(0, os.path.join(R, 'Scripts'))
import bpy
from mathutils import Vector, Euler
import ccblend as cc
FPS, MM = 24, 0.001
rad = math.radians
def F(t): return int(round(t * FPS)) + 1
DUR = 6.5
cc.new_file(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(DUR)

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

# camera: angled 3D view from the front left, slow drift in
def campose(t, elev, azim, dist, aim):
    e, z = rad(elev), rad(azim); T = Vector(aim)
    cam.location = T + Vector((-dist * math.cos(e) * math.sin(z), -dist * math.cos(e) * math.cos(z), dist * math.sin(e)))
    d = (T - cam.location).normalized()
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t))
AIM = Vector((0.0, -0.002, 0.0))
campose(0.0, 46, -18, 0.275, AIM); campose(DUR, 48, -13, 0.258, AIM + Vector((0.002, 0.002, 0)))

# die on the heist's food square (acorn -> brown die), ticking 5 -> 4 -> 3
SLOT = card_pt(HEIST, 0.17, 0.765, DIE_Z)
die = link('Dice', 'DIE', 'Brown Die', SLOT, name='Fence die')
spin = -2
kf(die, 0.0, SLOT, die_euler(5, spin)); 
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

for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'BEZIER'; k.handle_left_type = 'AUTO_CLAMPED'; k.handle_right_type = 'AUTO_CLAMPED'
            fc.update()

cc.render_settings(1440, 960, A.samples, gpu=True, exposure=-0.5)
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
os.makedirs(A.out, exist_ok=True)

# glow anchors for post: Vixcent's Fence icon + value 2, and the die
from bpy_extras.object_utils import world_to_camera_view
def P(v):
    q = world_to_camera_view(sc, cam, v); return [round(q.x * 1440, 1), round((1 - q.y) * 960, 1)]
proj = {}
for f in range(1, F(DUR) + 1):
    sc.frame_set(f)
    # Vixcent card rotated 2 deg: corners of the icon+2 box (u 0.74..0.95, v 0.205..0.31)
    import mathutils
    M = mathutils.Matrix.Translation(VIX) @ mathutils.Matrix.Rotation(rad(2), 4, 'Z')
    box = [P(M @ Vector(((u - 0.5) * IMG_W, (0.5 - v) * IMG_H, CARD_T + 0.0002))) for u, v in ((0.74, 0.205), (0.955, 0.205), (0.955, 0.31), (0.74, 0.31))]
    proj[f - 1] = dict(box=box, die=P(die.matrix_world.translation))
json.dump(dict(fps=FPS, ticks=[t for t, _ in TICKS], frames=proj), open(os.path.join(A.out, 'fence_proj.json'), 'w'))

if A.stills:
    sc.render.resolution_percentage = 50; sc.cycles.samples = 12
    for s_ in (0.2, 2.1, 2.5, 3.7, 6.0):
        sc.frame_set(F(s_)); sc.render.filepath = os.path.join(A.out, f'check_fence_{s_:05.2f}.png')
        bpy.ops.render.render(write_still=True); print('fence: still', s_, flush=True)
    sc.render.resolution_percentage = 100; sc.cycles.samples = A.samples
if A.render:
    fd = os.path.join(A.out, 'frames2'); os.makedirs(fd, exist_ok=True)
    for f in range(1, F(DUR) + 1):
        p = os.path.join(fd, f'f_{f - 1:04d}.png')
        if os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); print('fence: frame', f - 1, flush=True)
    print('fence: done', flush=True)
