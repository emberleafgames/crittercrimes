"""Explore Walk - website clip for the Explore step (Brian, 12/14 comment on the deco draft).
v5 (Brian 12/15): Tommy walks instead of Lucy (--walker tommy, the default; Lucy is hidden for the shot).
Lucy walks the path from North Meadow down to East Hill; a Bark token rises out of the ground there,
pops up off the board and hovers, glowing (glow added in post from walk_proj.json).
Harvest variant (same walk, same camera, so the two clips run in step side by side): as Lucy passes North Meadow a
yellow (dandelion) die pops off the map, flies toward the viewer and lands on the dandelion square of Wildflower Salad,
which is superimposed on the right of the frame (parented to the camera, like the FB ad heist shot).
Builds the How To Play v4 scene (read-only, never saved) and overrides Lucy, two North Meadow dice and the
camera inside a 7.5 s window of line 06c.

blender -b --factory-startup --python-exit-code 1 -P "Explore Walk.py" -- --root "<Asset Spread>" --out <dir> [--stills] [--render]
"""
import sys, os, math, json
argv = sys.argv[sys.argv.index('--') + 1:]
import argparse
ap = argparse.ArgumentParser(); ap.add_argument('--root', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--stills', action='store_true'); ap.add_argument('--render', action='store_true')
ap.add_argument('--samples', type=int, default=24)
ap.add_argument('--only', default='')          # e.g. explore
ap.add_argument('--frames', default='frames3')  # output folder name
ap.add_argument('--reuse', default='')          # copy frames before the token rises from this folder
ap.add_argument('--walker', default='tommy')    # v5 (Brian 12/15): Tommy walks the park instead of Lucy
W = ap.parse_args(argv)
R = W.root
HTP = os.path.join(R, 'Assemblies', 'How To Play')
sys.path.insert(0, os.path.join(R, 'Scripts')); sys.path.insert(0, HTP)
import ccblend
ccblend.save = lambda *a, **k: print('walk: (save skipped)')       # never touch How To Play v4.blend
sys.argv = [sys.argv[0], '--', '--root', R, '--samples', str(W.samples)]
g = {'__name__': '__htp__', '__file__': os.path.join(HTP, 'How To Play v4.py')}
exec(compile(open(g['__file__'], encoding='utf-8').read(), g['__file__'], 'exec'), g)

import bpy
from mathutils import Vector, Euler
F, FPS, MM, rad, fcurves_of = g['F'], g['FPS'], g['MM'], g['rad'], g['fcurves_of']
sc = g['sc']; cam_obj = g['cam_obj']; CAM = g['CAM']; LOC = g['LOC']; MEEP = g['MEEP']; MAP_T = g['MAP_T']
lucy = g['lucy']; dice = g['dice']; piece = g['piece']; TOK_T = g['TOK_T']
walker = g[W.walker]

T0 = g['at']('06c', 0.05)
DUR = 7.5
f0, f1 = F(T0) - 1, F(T0 + DUR) + 1
def clear(ob):
    for fc in fcurves_of(ob):
        for k in reversed([k for k in fc.keyframe_points if f0 <= k.co.x <= f1]):
            fc.keyframe_points.remove(k)
        fc.update()
def key(ob, t, loc=None, rot=None):
    if loc is not None: ob.location = loc
    if rot is not None: ob.rotation_euler = rot
    ob.keyframe_insert('location', frame=F(t)); ob.keyframe_insert('rotation_euler', frame=F(t))

NM, EH = LOC['North Meadow'], LOC['East Hill']
def nm(dx, dy, z=MAP_T): return Vector((NM.x + dx * MM, NM.y + dy * MM, z))

# -- North Meadow dice: nudged out to the sides so Lucy walks between them (shot only)
for i in (0, 1):
    d = dice[('North Meadow', i)].ob
    sc.frame_set(F(T0)); L0 = d.matrix_world.translation.copy(); r0 = d.rotation_euler.copy()
    clear(d)
    Ln = Vector((NM.x + (-1 if i == 0 else 1) * 21 * MM, L0.y - 3 * MM, L0.z))
    key(d, T0 - 0.5, Ln, r0); key(d, T0 + DUR + 0.5, Ln, r0)
    if i == 1:          # this one becomes a yellow (dandelion) die showing 5
        d.scale = (1e-5,) * 3; d.keyframe_insert('scale', frame=F(T0) - 1); d.keyframe_insert('scale', frame=F(T0 + DUR) + 1)
        YD_HOME, YD_ROT = Ln, Euler(g['die_euler'](5, 12), 'XYZ')
def link_die(name):
    o = ccblend.link_component(os.path.join(R, 'Dice', 'Yellow Die.blend'), 'DIE_Yellow Die', name=name)
    o.location = YD_HOME; o.rotation_euler = YD_ROT; return o
yd_static = link_die('Walk Yellow static')      # explore variant: stays on the map
yd_fly = link_die('Walk Yellow fly')            # harvest variant: pops onto the card

# -- Lucy: walks the dashed path, then the yellow trail, to East Hill (waypoints in mm from the North Meadow circle,
#    measured on the map art)
sc.frame_set(F(T0)); lr = lucy.ob.rotation_euler.copy(); clear(lucy.ob)
if walker is not lucy:
    # Lucy steps out of the shot; the walker (Tommy) takes her place, upright at full size, facing the same way
    lucy.ob.hide_render = True; lucy.ob.keyframe_insert('hide_render', frame=F(T0) - 1)
    lucy.ob.hide_render = False; lucy.ob.keyframe_insert('hide_render', frame=F(T0 + DUR) + 2)
    lucy.ob.hide_render = True; lucy.ob.keyframe_insert('hide_render', frame=F(T0 + DUR) + 1)
    clear(walker.ob)
    walker.ob.scale = (walker.base_s,) * 3
    for t_ in (T0 - 0.2, T0 + DUR):
        walker.ob.keyframe_insert('scale', frame=F(t_))
PATH = [(0, 11.2), (1.5, 2), (2.5, -7), (3.5, -15), (6, -22.7), (7.3, -32), (6, -38.7), (4.9, -46.7), (4, -53.4),
        (4.7, -59.4), ((EH.x - NM.x) / MM, (EH.y - NM.y) / MM + 11.2)]
pts = [nm(x, y) for x, y in PATH]
# resample to even ~6.5 mm steps
seg = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
tot = sum((b - a).length for a, b in seg); n = max(1, round(tot / (6.5 * MM)))
def along(s):
    for a, b in seg:
        L = (b - a).length
        if s <= L: return a + (b - a) * (s / L)
        s -= L
    return pts[-1]
steps = [along(tot * k / n) for k in range(n + 1)]
TW0, STEP = T0 + 0.7, 0.24
key(walker.ob, T0 - 0.2, steps[0], lr); key(walker.ob, TW0, steps[0], lr)
t = TW0
for k in range(1, n + 1):
    a, b = steps[k - 1], steps[k]; mid = (a + b) / 2 + Vector((0, 0, 3.2 * MM))
    w = rad(7 if k % 2 else -7)
    key(walker.ob, t + STEP * 0.5, mid, Euler((lr.x, lr.y + w * 0.6, lr.z + w), 'XYZ'))
    key(walker.ob, t + STEP, b, lr); t += STEP
TARRIVE = t
key(walker.ob, T0 + DUR, steps[-1], lr)        # hold inside the cleared window: How To Play's later hop keys
                                                # (Great Hill > North Woods) sit just past it and pulled her north (v2 bug)
print('walk: steps', n, 'path mm', round(tot / MM, 1), 'arrive', round(TARRIVE - T0, 2), flush=True)

# -- the Bark token: out of the ground at the East Hill circle, pops up off the board, hovers tilted to the camera
tok = piece('Tokens', 'TOKEN', 'Bark 3', (EH.x, EH.y, MAP_T), (0, 0, 0), hidden=False, name='Walk Bark', thick=TOK_T).ob
for fc in fcurves_of(tok):
    fc.keyframe_points.clear()
# v4 (Brian): it comes up out of the printed Bark symbol beside the EAST HILL label (map px 6408, 1540;
# East Hill circle is 6291, 1660), not out of nowhere
PXM = g['PXM']
C = Vector((EH.x + (6408 - 6291) * PXM, EH.y + (1660 - 1540) * PXM, MAP_T))
tok.rotation_mode = 'YXZ'      # flip to the art side first (Y), then tilt to the camera (X)
TE = TARRIVE + 0.25
key(tok, T0 - 0.5, C + Vector((0, 0, -6 * MM)), (0, math.pi, 0))
key(tok, TE, C + Vector((0, 0, -6 * MM)), (0, math.pi, 0))
key(tok, TE + 0.45, C + Vector((0, 0, 26 * MM)), (rad(20), math.pi, rad(300)))
key(tok, TE + 0.85, C + Vector((0, -3 * MM, 15 * MM)), (rad(32), math.pi, rad(360)))
for j, tt in enumerate([TE + 1.4, TE + 2.0, TE + 2.6, TE + 3.2]):
    key(tok, tt, C + Vector((0, -3 * MM, (17 if j % 2 == 0 else 15) * MM)), (rad(32), math.pi, rad(360)))
key(tok, T0 + DUR + 0.5, C + Vector((0, -3 * MM, 16 * MM)), (rad(32), math.pi, rad(360)))

# -- camera: closer than the video, follows her down the path
clear(cam_obj)
def shot(dy_mm, w): return (NM.x + 14 * MM, NM.y + dy_mm * MM, w)    # path sits left of centre, card on the right
CAM.cur = None
CAM._key(T0 - 0.2, shot(-24, 0.125)); CAM._key(T0 + 2.6, shot(-24, 0.125))
CAM._key(TARRIVE + 0.1, shot(-50, 0.125)); CAM._key(T0 + DUR, shot(-52, 0.122))

for ob in [walker.ob, tok, cam_obj] + [dice[('North Meadow', i)].ob for i in (0, 1)]:
    for fc in fcurves_of(ob):
        for k in fc.keyframe_points:
            k.interpolation = 'BEZIER'; k.handle_left_type = 'AUTO_CLAMPED'; k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()

sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1440, 960, 100

# -- harvest: Wildflower Salad superimposed on the right, parented to the camera (faces it, upright)
CS, CD = 0.405, 0.10                     # card scale, distance in front of the camera (m)
CLOC = Vector((0.0225, -0.001, -CD))
card = ccblend.link_component(os.path.join(R, 'Cards', 'Wildflower Salad.blend'), 'CARD_Wildflower Salad', name='Walk Card')
card.parent = cam_obj; card.matrix_parent_inverse.identity(); card.location = CLOC; card.rotation_euler = (0, 0, 0)
TC = T0 + 1.05
for t_, s_ in ((T0 - 0.5, 1e-4), (TC, 1e-4), (TC + 0.22, CS * 1.08), (TC + 0.34, CS), (T0 + DUR + 0.5, CS)):
    card.scale = (s_,) * 3; card.keyframe_insert('scale', frame=F(t_))
IMG_W, IMG_H, CARD_T = 0.0696, 0.0946, 0.32 * MM
SLOT = Vector(((0.17 - 0.5) * IMG_W, (0.5 - 0.765) * IMG_H, CARD_T + 0.006))     # dandelion square, die centre
def slot_world():
    return cam_obj.matrix_world @ (CLOC + SLOT * CS)
q_home = YD_ROT.to_quaternion()
TP = T0 + 1.75                            # Lucy has just walked past
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
from mathutils import Quaternion
yd_fly.rotation_mode = 'QUATERNION'
for f in range(F(T0) - 1, F(T0 + DUR) + 2):
    sc.frame_set(f); t_ = (f - 1) / FPS
    cr = cam_obj.matrix_world.to_quaternion(); q_card = cr @ Euler(g['die_euler'](5, 0), 'XYZ').to_quaternion()
    sw = slot_world(); cpos = cam_obj.matrix_world.translation
    up = YD_HOME + Vector((0, 0, 16 * MM))
    mid = cpos + (sw - cpos) * 0.55
    if t_ < TP:
        loc, q, sca = YD_HOME, q_home, 1.0
    elif t_ < TP + 0.25:
        u = ease((t_ - TP) / 0.25); loc = YD_HOME.lerp(up, u)
        q = q_home @ Quaternion((0, 0, 1), u * 1.2); sca = 1.0 + 0.1 * u
    elif t_ < TP + 0.6:
        u = ease((t_ - TP - 0.25) / 0.35); loc = up.lerp(mid, u)
        q = (q_home @ Quaternion((0, 0, 1), 1.2)).slerp(q_card, u * 0.5) @ Quaternion((1, 0, 0), u * 3.0)
        sca = 1.1 + (0.62 - 1.1) * u
    elif t_ < TP + 0.92:
        u = ease((t_ - TP - 0.6) / 0.32); loc = mid.lerp(sw + (cpos - sw).normalized() * 0.004 * (1 - u), u)
        q = (q_home @ Quaternion((0, 0, 1), 1.2)).slerp(q_card, 0.5 + 0.5 * u) @ Quaternion((1, 0, 0), 3.0 * (1 - u) + 2 * math.pi * u)
        sca = 0.62 + (CS * 1.1 - 0.62) * u
    else:
        u = ease((t_ - TP - 0.92) / 0.15); loc = sw; q = q_card; sca = CS * 1.1 + (CS - CS * 1.1) * u
    yd_fly.location = loc; yd_fly.rotation_quaternion = q; yd_fly.scale = (sca,) * 3
    for p_ in ('location', 'rotation_quaternion', 'scale'):
        yd_fly.keyframe_insert(p_, frame=f)
for fc in fcurves_of(yd_fly):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
TLAND = TP + 0.92

def variant(v):
    h = v == 'harvest'
    tok.hide_render = h; yd_static.hide_render = h; yd_fly.hide_render = not h; card.hide_render = not h
sc.cycles.samples = W.samples
os.makedirs(W.out, exist_ok=True)

# glow anchors per frame for post
from bpy_extras.object_utils import world_to_camera_view
def project(ob, r_m):
    out = {}
    for f in range(F(T0), F(T0 + DUR) + 1):
        sc.frame_set(f)
        cen = ob.matrix_world.translation.copy()
        q = world_to_camera_view(sc, cam_obj, cen)
        rv = cam_obj.matrix_world.to_3x3() @ Vector((1, 0, 0))
        q1 = world_to_camera_view(sc, cam_obj, cen + rv * r_m)
        out[f - F(T0)] = [round(q.x * 1440, 1), round((1 - q.y) * 960, 1), round((q1.x - q.x) * 1440, 1)]
    return out
for v, ob, r_m, ta in (('explore', tok, 0.011, TE), ('harvest', yd_fly, 0.006 * CS, TLAND)):
    od = os.path.join(W.out, v); os.makedirs(od, exist_ok=True)
    json.dump(dict(fps=FPS, t_glow=round(ta - T0, 3), t_arrive=round(TARRIVE - T0, 3), frames=project(ob, r_m)),
              open(os.path.join(od, 'walk_proj.json'), 'w'))

if W.stills:
    sc.render.resolution_percentage = 50; sc.cycles.samples = 12
    for v, times in (('explore', (0.3, TARRIVE - T0 + 0.2, TE - T0 + 0.45, TE - T0 + 1.6)),
                     ('harvest', (TC - T0 + 0.5, TP - T0 + 0.15, TP - T0 + 0.5, TP - T0 + 0.75, TLAND - T0 + 0.4, TARRIVE - T0 + 0.5))):
        variant(v)
        for s_ in times:
            sc.frame_set(F(T0 + s_)); sc.render.filepath = os.path.join(W.out, f'check_{v}_{s_:05.2f}.png')
            bpy.ops.render.render(write_still=True); print('walk: still', v, s_, flush=True)
    sc.render.resolution_percentage = 100; sc.cycles.samples = W.samples
if W.render:
    import shutil
    for v in ('explore', 'harvest'):
        if W.only and v != W.only: continue
        variant(v)
        fd = os.path.join(W.out, v, W.frames); os.makedirs(fd, exist_ok=True)
        for f in range(F(T0), F(T0 + DUR) + 1):
            p = os.path.join(fd, f'f_{f - F(T0):04d}.png')
            if os.path.exists(p): continue
            src = os.path.join(W.out, v, W.reuse, f'f_{f - F(T0):04d}.png') if W.reuse else ''
            if src and v == 'explore' and f < F(TE) and os.path.exists(src):   # token still under the board: frame unchanged
                shutil.copyfile(src, p); continue
            sc.frame_set(f); sc.render.filepath = p
            bpy.ops.render.render(write_still=True); print('walk: frame', v, f - F(T0), flush=True)
    print('walk: done', flush=True)
