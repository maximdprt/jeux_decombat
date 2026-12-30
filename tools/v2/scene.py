"""Assemble le héros dans Blender : maillages, os, matériaux, lumière ; enregistre le .blend et les rendus."""
import bpy,pickle,sys,numpy as np,cv2,os,math
from mathutils import Vector
n=sys.argv[1]; vues=sys.argv[2].split(','); RES=int(sys.argv[3]) if len(sys.argv)>3 else 900; SPP=int(sys.argv[4]) if len(sys.argv)>4 else 32
D=pickle.load(open(f'out_{n}.pkl','rb')); O=f'/home/claude/work/v2/sortie/{n}'; os.makedirs(O,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
B=lambda V:np.stack([V[:,0],-V[:,2],V[:,1]],1)*.01
for k,t in zip(('couleur','orm','normale','emission'),D['tex']): cv2.imwrite(f'{O}/{k}.png',t if k!='orm' else t[...,::-1])
def img(k,srgb):
    i=bpy.data.images.load(f'{O}/{k}.png'); i.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; return i
def mat():
    m=bpy.data.materials.new('Tenue'); m.use_nodes=True; t=m.node_tree; N=t.nodes; b=N['Principled BSDF']; L=t.links.new
    def tx(k,s): q=N.new('ShaderNodeTexImage'); q.image=img(k,s); return q
    c=tx('couleur',1);o=tx('orm',0);r=tx('normale',0);e=tx('emission',1); s=N.new('ShaderNodeSeparateColor'); L(o.outputs[0],s.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.55; L(c.outputs[0],mx.inputs[6]); L(s.outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs['Base Color']); L(s.outputs[1],b.inputs['Roughness']);L(s.outputs[2],b.inputs['Metallic']); nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=1.; L(r.outputs[0],nm.inputs[1]);L(nm.outputs[0],b.inputs['Normal']); L(e.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=2.
    return m
M=mat()
def verre(c):
    m=bpy.data.materials.new('Verre'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*[(x/255)**2.2 for x in c],1); b.inputs['Roughness'].default_value=.06; b.inputs['Alpha'].default_value=.72; b.inputs['Coat Weight'].default_value=1; b.inputs['Metallic'].default_value=.35; return m
arm=bpy.data.armatures.new('rig'); A=bpy.data.objects.new('rig',arm); sc.collection.objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT')
for k,(h,t) in D['J'].items():
    e=arm.edit_bones.new(k); e.head,e.tail=B(np.array([h,t]))
bpy.ops.object.mode_set(mode='OBJECT'); BN=D['BN']
def objet(nom,V,F,W,uv,m,N=None):
    me=bpy.data.meshes.new(nom); me.from_pydata(B(V).tolist(),[],F.tolist()); me.validate(); 
    if uv is not None:
        l=me.uv_layers.new(name='UV'); vi=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); q=uv[vi].copy(); q[:,1]=1-q[:,1]; l.data.foreach_set('uv',q.astype('f').ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if N is not None: me.normals_split_custom_set_from_vertices(B(N)*100)
    me.materials.append(m); o=bpy.data.objects.new(nom,me); sc.collection.objects.link(o); o.parent=A
    for j in np.nonzero(W.max(0)>.01)[0]:
        g=o.vertex_groups.new(name=BN[j]); 
        for q in np.unique(np.round(W[:,j],2)):
            if q>0: g.add(np.nonzero(np.round(W[:,j],2)==q)[0].tolist(),float(q),'REPLACE')
    o.modifiers.new('Armature','ARMATURE').object=A; return o
for q in D['m']: objet(q['nom'],q['V'],q['F'],q['W'],q['uv'],M,q['N'])
for q in D['verre']: objet(q['nom'],q['V'],q['F'],q['W'],None,verre(q['couleur']))
# studio
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.44,.48,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
def lampe(p,c,e,t,cib=(0,0,1.1)):
    l=bpy.data.lights.new('L','AREA'); l.energy=e;l.color=c;l.size=t; o=bpy.data.objects.new('L',l); o.location=p; o.rotation_euler=(Vector(cib)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
lampe((-2.2,-3,3.2),(1,.95,.88),190,1.4); lampe((2.8,-2.2,1.6),(.8,.88,1),70,2); lampe((1.6,2.8,2.6),(1,.86,.84),150,1.2); lampe((-2.4,2.2,1.8),(.8,.9,1),90,1.2)
g=bpy.data.meshes.new('sol'); a=np.linspace(0,1,2); import itertools
g.from_pydata([(-80,-80,0),(80,-80,0),(80,80,0),(-80,80,0)],[],[(0,1,2,3)]); gm=bpy.data.materials.new('Sol'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.12,.13,.15,1); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.55; g.materials.append(gm); sc.collection.objects.link(bpy.data.objects.new('sol',g))
cam=bpy.data.cameras.new('C'); C=bpy.data.objects.new('C',cam); sc.collection.objects.link(C); sc.camera=C
sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.0; sc.cycles.max_bounces=4; sc.render.threads_mode='AUTO'
for i in bpy.data.images: i.pack()
bpy.ops.wm.save_as_mainfile(filepath=f'{O}/{n}.blend',compress=True)
V={'face':(0,.93,4.6,84,.6),'trois':(35,.93,4.6,84,.6),'profil':(90,.93,4.6,84,.6),'dos':(180,.93,4.6,84,.6),'trd':(215,.93,4.6,84,.6),'tete':(18,1.64,1.25,105,.8),'buste':(-22,1.32,2.2,72,.8),'pieds':(40,.16,1.6,75,1.4),'tetep':(75,1.66,1.25,105,.8)}
for v in vues:
    a,z,d,f,r=V[v]; a=math.radians(a); C.location=(math.sin(a)*d,-math.cos(a)*d,z+.12*d*.3); cam.lens=f; C.rotation_euler=(Vector((0,0,z))-C.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=int(RES*r) if r<=1 else RES; sc.render.resolution_y=RES if r<=1 else int(RES/r); sc.render.filepath=f'{O}/{v}.png'; bpy.ops.render.render(write_still=True)
