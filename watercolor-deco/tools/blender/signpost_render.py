import bpy, math, sys, mathutils
spp=int(sys.argv[-2]); out=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/tmp/sign/park-dec.glb')
keep=lambda n: n.startswith(('web_the ','web_zoo','web_turtle','web_traveren','web_conservatory','web_Cube.004'))
for o in list(bpy.data.objects):
    if o.type=='MESH' and not keep(o.name): bpy.data.objects.remove(o)
    elif o.type in ('LIGHT','CAMERA'): bpy.data.objects.remove(o)
objs=[o for o in bpy.data.objects if o.type=='MESH']
pts=[o.matrix_world@mathutils.Vector(c) for o in objs for c in o.bound_box]
mn=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); mx=mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
c=(mn+mx)/2; print('bbox',mn,mx)
sc=bpy.context.scene
done=set()
for o in objs:
    for m in o.data.materials:
        if not m or m.name in done: continue
        done.add(m.name); nt=m.node_tree; N=nt.nodes; Lk=nt.links
        P=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None)
        if not P: continue
        tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.0,14.0,14.0)
        Lk.new(tc.outputs['Object'],mp.inputs['Vector'])
        wv=N.new('ShaderNodeTexWave'); wv.wave_type='BANDS'; wv.bands_direction='Y' if 'Old wood' not in m.name else 'X'
        wv.inputs['Scale'].default_value=3.0; wv.inputs['Distortion'].default_value=7.0; wv.inputs['Detail'].default_value=4; wv.inputs['Detail Scale'].default_value=1.5
        Lk.new(mp.outputs['Vector'],wv.inputs['Vector'])
        nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=40; Lk.new(mp.outputs['Vector'],nz.inputs['Vector'])
        mx_=N.new('ShaderNodeMix'); mx_.data_type='RGBA'; mx_.blend_type='MULTIPLY'; mx_.inputs['Factor'].default_value=0.28
        ramp=N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(0.55,0.45,0.38,1); ramp.color_ramp.elements[1].color=(1,0.97,0.93,1)
        Lk.new(wv.outputs['Fac'],ramp.inputs['Fac'])
        bc=P.inputs['Base Color']
        if bc.is_linked:
            src=bc.links[0].from_socket; Lk.new(src,mx_.inputs['A'])
        else:
            mx_.inputs['A'].default_value=bc.default_value
        Lk.new(ramp.outputs['Color'],mx_.inputs['B']); Lk.new(mx_.outputs['Result'],bc)
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.25; bp.inputs['Distance'].default_value=0.004
        Lk.new(wv.outputs['Fac'],bp.inputs['Height'])
        if not P.inputs['Normal'].is_linked: Lk.new(bp.outputs['Normal'],P.inputs['Normal'])
        rr=N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value=0.55; rr.inputs['To Max'].default_value=0.85
        Lk.new(nz.outputs['Fac'],rr.inputs['Value'])
        if not P.inputs['Roughness'].is_linked: Lk.new(rr.outputs['Result'],P.inputs['Roughness'])
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=(mx.z-mn.z)*1.08
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
az=math.radians(float(__import__('os').environ.get('AZ','-25'))); el=math.radians(8)
d=10; co.location=c+mathutils.Vector((math.sin(az)*math.cos(el)*d,-math.cos(az)*math.cos(el)*d,math.sin(el)*d))
co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler()
L=bpy.data.lights.new('k','SUN'); L.energy=4.0; L.angle=math.radians(3); L.color=(1,.93,.82)
lo=bpy.data.objects.new('k',L); sc.collection.objects.link(lo); lo.rotation_euler=(math.radians(55),0,math.radians(-35))
L2=bpy.data.lights.new('f','SUN'); L2.energy=1.2; L2.color=(.8,.88,1)
lo2=bpy.data.objects.new('f',L2); sc.collection.objects.link(lo2); lo2.rotation_euler=(math.radians(70),0,math.radians(140))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0.6
sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.film_transparent=True; sc.render.resolution_x=1000; sc.render.resolution_y=1560
sc.view_settings.view_transform='Standard'
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
