import bpy,numpy as np,sys,gzip,json,math
bpy.ops.wm.open_mainfile(filepath='/tmp/mar/marina.blend');S=bpy.context.scene;N=2048;SP,SV=int(sys.argv[1]),int(sys.argv[2])
O={o.name:o for o in S.objects if o.type=='MESH' and 'm' in o};L=[o for o in O.values() if o['lm']];V=[o for n,o in O.items() if not o['lm'] and o['m'] in('peint','lisse','feuille','pave')]
O['loin'].hide_render=True;O['verre'].hide_render=True
for o in O.values():o.select_set(False)
for o in L:o.select_set(True);u=o.data.uv_layers.new(name='lm');o.data.uv_layers.active=u
bpy.context.view_layer.objects.active=L[0]
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0004);bpy.ops.uv.smart_project(angle_limit=1.0,island_margin=.001,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,margin=.0014,margin_method='FRACTION');bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('lm',N,N,float_buffer=True)
for m in {m for o in L for m in o.data.materials}:
    n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;m.node_tree.nodes.active=n;n.select=True
S.render.engine='CYCLES';S.cycles.use_denoising=False;S.cycles.max_bounces=4;S.cycles.sample_clamp_indirect=4;b=S.render.bake;b.use_pass_color=False;sun=S.objects['s'];bg=S.world.node_tree.nodes['Background']
def passe(cible,sp):
    S.cycles.samples=sp;R=[]
    for so,f in((False,{'INDIRECT'}),(True,{'DIRECT'})):
        sun.hide_render=so;bpy.ops.object.bake(type='DIFFUSE',pass_filter=f,margin=8,use_clear=True,target=cible);yield
g=passe('IMAGE_TEXTURES',SP);next(g);a=np.array(im.pixels[:],np.float32).reshape(N,N,4)[::-1,:,:3].copy();next(g);a+=np.array(im.pixels[:],np.float32).reshape(N,N,4)[::-1,:,:3];np.save('lm.npy',a)
for o in L:o.select_set(False)
for o in V:
    o.select_set(True);q=o.data.color_attributes.new('Lum','FLOAT_COLOR','CORNER');o.data.color_attributes.active_color=q
bpy.context.view_layer.objects.active=V[0]
ac={}
for k,_ in enumerate(passe('VERTEX_COLORS',SV)):
    for o in V:
        q=o.data.color_attributes['Lum'];x=np.empty(len(q.data)*4,np.float32);q.data.foreach_get('color',x);ac[o.name]=ac.get(o.name,0)+x.reshape(-1,4)[:,:3]
np.savez('lum.npz',**ac);bpy.ops.wm.save_as_mainfile(filepath='/tmp/mar/marina_lm.blend')
