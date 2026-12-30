import bpy,numpy as np,sys
bpy.ops.wm.open_mainfile(filepath='/tmp/arene.blend');S=bpy.context.scene;A=bpy.data.objects['arene'];N=2048
B=bpy.data.objects['marques'];OO=[A,B];me=A.data
for o in OO:o.select_set(True);u=o.data.uv_layers.new(name='lm');o.data.uv_layers.active=u
bpy.context.view_layer.objects.active=A;B.visible_shadow=B.visible_diffuse=B.visible_glossy=False
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0009,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,margin=.0011,margin_method='FRACTION');bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('lm',N,N,float_buffer=True)
for m in {m for o in OO for m in o.data.materials}:
    n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;m.node_tree.nodes.active=n
S.render.engine='CYCLES';S.cycles.samples=int(sys.argv[1]);S.cycles.use_denoising=False;S.cycles.max_bounces=5;S.cycles.sample_clamp_indirect=4;b=S.render.bake;b.use_pass_direct=True;b.use_pass_indirect=True;b.use_pass_color=False;b.margin=6;b.margin_type='EXTEND'
bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,use_clear=True)
a=np.array(im.pixels[:],np.float32).reshape(N,N,4)[::-1,:,:3];np.save('/tmp/lm.npy',a);print('lumière moyenne',a[a.sum(2)>0].mean(),'max',np.percentile(a,99.5))
bpy.ops.wm.save_as_mainfile(filepath='/tmp/arene_lm.blend')
[m.node_tree.nodes.remove(n) for m in {m for o in OO for m in o.data.materials} for n in list(m.node_tree.nodes) if n.type=='TEX_IMAGE']
bpy.ops.export_scene.gltf(filepath='/tmp/arene.glb',use_selection=True,export_materials='EXPORT',export_normals=True,export_image_format='NONE',export_apply=True)
