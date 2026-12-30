import bpy,sys,json,numpy as np
from mathutils import Vector
n=sys.argv[1];d=np.load(f'/tmp/{n}_uv.npz');c=json.load(open(f'/tmp/{n}_cal.json'));O=json.load(open(f'/home/claude/jeux_decombat/outils/fiches/{n}.json'))['os'];P,F,vi=d['p'],d['f'],d['vi']
# sommets soudés
nv=vi.max()+1;Q=np.zeros((nv,3));Q[vi]=P;G=vi[F];G=G[(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2])]
J={}
for k,(pa,px,py,_) in O.items():
    x=(px-c['mx'])*c['ex']+c['cx'];y=(c['y1']-py)*c['ey']+c['yb'];r=.055
    m=(np.abs(Q[:,0]-x)<r)&(np.abs(Q[:,1]-y)<.05);z=(Q[m,2].min()+Q[m,2].max())/2 if m.any() else 0
    if k in('bassin','ventre','buste'):z=J.get('z0',0.) if 'z0' in J else z
    J[k]=[float(x),float(y),float(z)]
for k in('bassin','ventre','buste','tete'):J[k][0]=0. if k!='tete' else J[k][0]
for k in J:print(k,np.round(J[k],3).tolist())
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;b=lambda p:(p[0],-p[2],p[1])
me=bpy.data.meshes.new('m');me.from_pydata([b(p) for p in Q.tolist()],[],G.tolist());o=bpy.data.objects.new('m',me);S.collection.objects.link(o)
ar=bpy.data.armatures.new('a');a=bpy.data.objects.new('a',ar);S.collection.objects.link(a);bpy.context.view_layer.objects.active=a;bpy.ops.object.mode_set(mode='EDIT');E={}
bout={'bassin':'ventre','ventre':'buste','buste':'tete','brasD':'avantbrasD','brasG':'avantbrasG','avantbrasD':'mainD','avantbrasG':'mainG','cuisseD':'tibiaD','cuisseG':'tibiaG','tibiaD':'piedD','tibiaG':'piedG'}
for k,(pa,*_) in O.items():
    e=ar.edit_bones.new(k);e.head=b(J[k]);t=J[bout[k]] if k in bout else ([J[k][0],J[k][1]+.22,J[k][2]] if k=='tete' else [J[k][0],J[k][1]-.13,J[k][2]+.02] if k.startswith('main') else [J[k][0],max(.02,J[k][1]-.08),J[k][2]+.16]);e.tail=b(t)
    if pa:e.parent=ar.edit_bones[pa]
bpy.ops.object.mode_set(mode='OBJECT');o.select_set(True);a.select_set(True);bpy.context.view_layer.objects.active=a;bpy.ops.object.parent_set(type='ARMATURE_AUTO')
N=list(O);W=np.zeros((nv,len(N)));gn={g.index:g.name for g in o.vertex_groups}
for v in me.vertices:
    for g in v.groups:
        if gn[g.group] in N:W[v.index,N.index(gn[g.group])]=g.weight
s=W.sum(1);print('sans poids',(s<1e-3).sum(),nv);z=s<1e-3
if z.any():
    D=np.stack([np.linalg.norm(Q[z]-np.array(J[k]),axis=1) for k in N],1);W[np.where(z)[0],D.argmin(1)]=1
np.savez(f'/tmp/{n}_w.npz',w=W/W.sum(1,keepdims=True),q=Q,g=G,noms=N);json.dump(J,open(f'/tmp/{n}_j.json','w'))
