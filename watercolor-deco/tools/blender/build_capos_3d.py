"""Build the four Capos as 3D metallic crown bottlecaps (Brian, 12/14 comment on the Fence clip).

The flat Capo tokens (build_capos_v3.py) stay as they are. This adds a second, sculpted version of each:
a real crown cap at game size (16.6 mm crimp-to-crimp, the Capo silhouettes on the player mat):
  - flat printed top: the Artboard 6-9 art inside the drawn crimp, on lacquered metal
  - rounded shoulder and a 21-flute crimped skirt in shiny metal of the cap's own colour, 0.22 mm sheet
  - 2.5 mm tall (a real crown cap's profile flattened 35%, Brian 12/14)
Each one is saved as  Tokens/Capo <Name> 3D.blend  with one collection  TOKEN_Capo <Name> 3D
(link it like any other component) and the object and collection are marked as Blender assets,
so the Tokens folder can be added as an Asset Library (Preferences > File Paths) to drag them in.
Origin = centre of the bottom rim, so a cap placed at z = surface sits on it. Art faces +Y (upright
to a camera looking north).

blender -b --factory-startup --python-exit-code 1 -P build_capos_3d.py -- --root "<Asset Spread>" [--still <png>]
Nothing is overwritten: an existing 'Capo <Name> 3D.blend' is copied to Tokens/Archive/<date> first.
"""
import sys, os, math, shutil, argparse, datetime
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument('--root', required=True)
ap.add_argument('--still', default=''); ap.add_argument('--textures', default='')
a = ap.parse_args(argv)
sys.path.insert(0, os.path.join(a.root, 'Scripts'))
import bpy, bmesh
import ccblend as cc
MM = 0.001
T = a.textures or os.path.join(a.root, 'Textures', 'Tokens')

CAP_R = 8.3              # mm, crimp peak radius (16.6 mm across, matches the flat Capos)
KEEP = 0.70              # the drawn crimp spans 70% of the art width -> art width = 16.6 / 0.70 mm
ART_W = 2 * CAP_R / KEEP
ART_R = 6.75             # printed top radius: the art's coloured disc + its dark rim line
FLUTES = 21              # a real crown cap has 21 flutes
SEG = FLUTES * 12
SHEET = 0.22             # metal thickness
# lathe profile (r mm, z mm, flute depth mm) from the centre of the top down to the bottom rim
PROFILE = [(0.0, 3.86, 0), (2.0, 3.85, 0), (4.0, 3.83, 0), (5.6, 3.80, 0), (6.3, 3.78, 0), (ART_R, 3.76, 0),
           (7.10, 3.66, 0.02), (7.42, 3.48, 0.08), (7.64, 3.22, 0.18), (7.78, 2.90, 0.32), (7.88, 2.50, 0.46),
           (7.98, 2.00, 0.55), (8.08, 1.45, 0.58), (8.17, 0.90, 0.58), (8.24, 0.45, 0.56), (8.30, 0.15, 0.52),
           (8.28, 0.02, 0.50), (8.18, 0.0, 0.46)]
N_ART = 6                # rings 0..5 are the printed top
ZS = 0.65                # v2 (Brian 12/14): 35% flatter than a real crown cap -> 2.5 mm tall, like the flat Capos


def cap_mesh(name):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    rings = []
    for i, (r, z, depth) in enumerate(PROFILE):
        if r == 0:
            rings.append([bm.verts.new((0, 0, z * ZS * MM))]); continue
        ring = []
        for k in range(SEG):
            th = 2 * math.pi * k / SEG
            # crimp: peaks at r, rounded valleys 'depth' in (cos^2 gives broad lobes, narrow folds)
            c = 0.5 + 0.5 * math.cos(FLUTES * th)
            rr = r - depth * (1 - c ** 0.6)
            ring.append(bm.verts.new((rr * math.cos(th) * MM, rr * math.sin(th) * MM, z * ZS * MM)))
        rings.append(ring)
    faces = []
    for k in range(SEG):                                   # top fan
        f = bm.faces.new((rings[0][0], rings[1][k], rings[1][(k + 1) % SEG])); f.material_index = 0; faces.append(f)
    for i in range(1, len(rings) - 1):
        for k in range(SEG):
            k1 = (k + 1) % SEG
            f = bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][k1], rings[i][k1]))
            f.material_index = 0 if i < N_ART - 1 else 1
            faces.append(f)
    for f in bm.faces:                                     # planar top-down UVs: art upright toward -Y
        f.smooth = True
        for l in f.loops:
            x, y = l.vert.co.x / MM, l.vert.co.y / MM
            l[uv].uv = (0.5 + x / ART_W, 0.5 + y / ART_W)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    if hasattr(me, 'use_auto_smooth'):                    # Blender 3.x/4.0
        me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(60)
    so = ob.modifiers.new('Sheet', 'SOLIDIFY'); so.thickness = SHEET * MM; so.offset = -1
    so.use_even_offset = True; so.material_offset = 1          # inside + rim edge use the metal
    return ob


def metal_mat(name, rgba, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = rgba
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough
    # faint stamping marks / wear so the metal isn't mirror-perfect
    nt = m.node_tree
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900.0
    n.inputs['Detail'].default_value = 6.0
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.08
    bump.inputs['Distance'].default_value = 0.0002
    nt.links.new(n.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = rough * 0.8; mr.inputs['To Max'].default_value = rough * 1.35
    nt.links.new(n.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m


def art_mat(name, img_path):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(img_path, check_existing=True)
    tx.extension = 'EXTEND'; tx.interpolation = 'Cubic'
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 0.55            # printed lacquer over tin: colour with a metal sheen
    b.inputs['Roughness'].default_value = 0.30
    for nm in ('Coat Weight', 'Clearcoat'):
        if nm in b.inputs:
            b.inputs[nm].default_value = 0.6; break
    # white icon reads as paint, not chrome
    sep = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(tx.outputs['Color'], sep.inputs['Color'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.6; mr.inputs['From Max'].default_value = 0.85
    mr.inputs['To Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 0.0
    nt.links.new(sep.outputs['Val'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Metallic'])
    return m


# v2 (Brian 12/14): the sides are shiny metal in each cap's own colour (sampled from the art's coloured disc), not brass
CAPS = (('Artboard6', 'Owl', '#4A70A8'), ('Artboard7', 'Turtle', '#8FAA45'), ('Artboard8', 'Flame', '#8445A6'), ('Artboard9', 'Feather', '#E08A2E'))
stamp = datetime.date.today().isoformat()
built = []
for art, nm, col in CAPS:
    dst = os.path.join(a.root, 'Tokens', f'Capo {nm} 3D.blend')
    if os.path.exists(dst) and not a.still:
        arch = os.path.join(a.root, 'Tokens', 'Archive', f'before 3D caps {stamp}')
        os.makedirs(arch, exist_ok=True)
        if not os.path.exists(os.path.join(arch, os.path.basename(dst))):
            shutil.copy2(dst, os.path.join(arch, os.path.basename(dst)))
    cc.new_file()
    coll = cc.collection(f'TOKEN_Capo {nm} 3D')
    ob = cap_mesh(f'Capo {nm} 3D')
    coll.objects.link(ob)
    ob.data.materials.append(art_mat(f'Capo {nm} print', os.path.join(T, art + '.png')))
    ob.data.materials.append(metal_mat(f'Capo {nm} metal', cc.srgb(col), 0.2))
    for thing in (ob, coll):
        try:
            thing.asset_mark()
            thing.asset_data.description = f'Critter Crimes {nm} Capo as a 3D crown bottlecap, 16.6 mm (game size)'
            for tag in ('Critter Crimes', 'Capo', 'bottlecap', nm):
                thing.asset_data.tags.new(tag)
        except Exception as ex:
            print('capo3d: asset mark skipped:', ex)
    if not a.still:
        cc.save(dst)
        print('capo3d: saved', dst, flush=True)
    built.append(nm)

if a.still:                                              # cloud check: all four caps in one still
    cc.new_file(); sc = bpy.context.scene
    obs = []
    for i, (art, nm, col) in enumerate(CAPS):
        ob = cap_mesh(f'Capo {nm} 3D'); sc.collection.objects.link(ob)
        ob.data.materials.append(art_mat(f'p{nm}', os.path.join(T, art + '.png')))
        ob.data.materials.append(metal_mat(f'm{nm}', cc.srgb(col), 0.2))
        ob.location = ((i - 1.5) * 0.021, 0, 0)
        if i == 3:
            ob.location = ((i - 1.5) * 0.021, 0.004, 0.0105); ob.rotation_euler = (math.radians(55), 0, math.radians(-15))
        obs.append(ob)
    cam, tgt = cc.studio(target=(0, 0, 0.002), cam_loc=(0, -0.16, 0.115), lens=85,
                         floor_rgba=cc.srgb('#1B1418'), world_rgba=cc.srgb('#C69C5B'), world_strength=0.4,
                         sweep_y=0.3, key=12, fill=3, rim=8)
    cam.data.clip_start = 0.002
    cc.render_settings(1200, 600, 48, gpu=False, exposure=-0.3)
    sc.render.filepath = a.still
    bpy.ops.render.render(write_still=True)
if not a.still:                                          # keep a copy of this builder with the other asset scripts
    keep = os.path.join(a.root, 'Scripts', 'build_capos_3d.py')
    me_ = globals().get('__file__')
    if me_ and os.path.abspath(me_) != os.path.abspath(keep) and not os.path.exists(keep):
        shutil.copy2(me_, keep)
print('capo3d: built', built, flush=True)
