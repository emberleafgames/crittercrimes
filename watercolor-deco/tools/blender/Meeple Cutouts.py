"""Meeple Cutouts - transparent 3/4 (isometric-style) renders of each gang meeple for the suspect cards on the
website draft (Brian, 12/14). Orthographic camera, soft studio light, shadow catcher floor so each PNG keeps a contact
shadow on a transparent background.

blender -b --factory-startup --python-exit-code 1 -P "Meeple Cutouts.py" -- --root "<Asset Spread>" --out <dir>
"""
import sys, os, math, argparse
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('--root', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--samples', type=int, default=64)
A = ap.parse_args(argv); R = A.root
sys.path.insert(0, os.path.join(R, 'Scripts'))
import bpy
from mathutils import Vector
import ccblend as cc
rad = math.radians
os.makedirs(A.out, exist_ok=True)
for name in ['Owl Capone', 'Tommy', 'Tony', 'Vixcent', 'Lucy', 'Bark Ranger']:
    cc.new_file(); sc = bpy.context.scene
    before = set(bpy.data.objects)
    cam, tgt = cc.studio(target=(0, 0, 0.015), cam_loc=(0, -1, 1.0), lens=50,
                         floor_rgba=cc.srgb('#1B1418'), world_rgba=cc.srgb('#C69C5B'), world_strength=0.25,
                         sweep_y=1.6, key=140, fill=40, rim=90)
    for n, loc, size in (('Key', (-1.3, -1.0, 2.0), 2.2), ('Fill', (1.5, -0.7, 1.2), 1.6), ('Rim', (0.9, 0.7, 1.9), 1.8)):
        o = bpy.data.objects.get(n)
        if o: o.location = loc; o.data.size = size
    for o in bpy.data.objects:
        if o.type == 'MESH':
            try:
                o.is_shadow_catcher = True
            except AttributeError:
                pass
    m = cc.link_component(os.path.join(R, 'Meeples', name + '.blend'), 'MEEPLE_' + name, name='M')
    pts = []
    for ob in m.instance_collection.all_objects:
        if ob.type == 'MESH':
            pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2; h = hi.z - lo.z; size = max(hi.x - lo.x, hi.y - lo.y, h)
    cam.constraints.clear()
    cd = cam.data; cd.type = 'ORTHO'; cd.sensor_fit = 'VERTICAL'; cd.ortho_scale = size * 1.45
    e, az, d = rad(28), rad(-32), 1.0
    cam.location = ctr + Vector((-d * math.cos(e) * math.sin(az), -d * math.cos(e) * math.cos(az), d * math.sin(e)))
    cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cc.render_settings(600, 750, A.samples, gpu=True, exposure=-0.35)
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = os.path.join(A.out, f'meeple-{name.split()[0].lower()}.png')
    bpy.ops.render.render(write_still=True); print('meeple:', name, flush=True)
