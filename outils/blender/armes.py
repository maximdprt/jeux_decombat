# Armes dans un repère commun : x droite, y haut, -z vers le canon, en mètres
import bpy,numpy as np,json,sys
from mathutils import Vector
def charge(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'/tmp/lib/obj/{f}.glb');R=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        me=o.data;me.calc_loop_triangles();M=np.array(o.matrix_world);M3=np.linalg.inv(M[:3,:3]).T;P=np.array([v.co for v in me.vertices])@M[:3,:3].T+M[:3,3];ln=np.array([c.vector for c in me.corner_normals])@M3.T;uv=np.array([u.uv for u in me.uv_layers[0].data]);li=np.array([t.loops[:] for t in me.loop_triangles]);vi=np.array([l.vertex_index for l in me.loops])
        if np.linalg.det(M[:3,:3])<0:li=li[:,::-1]
        R.append(dict(n=o.name,m=me.materials[0].name,p=P[vi],nn=ln,uv=uv,f=li))
    return R
def indexe(d):
    k=np.round(np.hstack([d['p']*2e4,d['nn']*50,d['uv']*8e3])).astype(np.int64);_,a,b=np.unique(k,axis=0,return_index=True,return_inverse=True);n=d['nn'][a];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;return dict(n=d['n'],m=d['m'],p=d['p'][a],nn=n,uv=d['uv'][a],f=b.reshape(-1)[d['f']])
def enregistre(nom,L):
    np.savez(f'/tmp/w/{nom}.npz',noms=[d['n'] for d in L],mats=[d['m'] for d in L],**{f'{k}{i}':d[k] for i,d in enumerate(L) for k in('p','nn','uv','f')})
    for d in L:print(nom,d['n'][:34],d['m'][:16],len(d['f']),d['p'].min(0).round(3),d['p'].max(0).round(3))
def tourne(L,R,s,o):
    R=np.array(R,float)
    for d in L:d['p']=(d['p']-np.array(o))@R.T*s;d['nn']=d['nn']@R.T
    return [indexe(d) for d in L]
# AR : canon vers -y → -z ; haut z → y ; x : droite = -x
L=tourne(charge('429b6ef8'),[[-1,0,0],[0,0,1],[0,1,0]],1.02,[.003,0,0]);enregistre('ar',L)
L=[d for d in charge('d95901bd') if '2_' not in d['n']];c=[3.70,0,0];L=tourne(L,[[1,0,0],[0,0,1],[0,-1,0]],.0247,c);enregistre('pistolet',L)
L=charge('dfd7606f');L=tourne(L,[[1,0,0],[0,0,1],[0,-1,0]],.00054,[0,0,0]);enregistre('karambit',L)
