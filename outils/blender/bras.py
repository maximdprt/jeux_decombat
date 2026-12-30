# Extrait les bras du modèle, subdivise, et range tout dans un repère simple : poignet à l'origine, x = pouce, y = dos de la main, -z = doigts (main droite)
import bpy,bmesh,numpy as np,json
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/tmp/lib/obj/3b321da3.glb');S=bpy.context.scene
arm=[o for o in S.objects if o.type=='ARMATURE'][0]
H={b.name:np.array(arm.matrix_world@b.head_local) for b in arm.data.bones}; PA={b.name:b.parent.name if b.parent else None for b in arm.data.bones}
def num(n): return int(n.split('_')[0][5:] or 1) if n.startswith('joint') else 0
J={num(n):n for n in H if n.startswith('joint')}
G={'epaule':1,'coude':2,'main':3,'index':[5,18,19,20],'majeur':[6,7,8,9],'annulaire':[10,11,12,13],'auriculaire':[14,15,16,17],'pouce':[21,22,23]}
D={'epaule':24,'coude':25,'main':26,'index':[28,29,30,31],'majeur':[32,33,34,35],'annulaire':[36,37,38,39],'auriculaire':[40,41,42,43],'pouce':[44,45,46]}
fus={4:3,27:26}                                              # la paume suit la main
out={}
for nom,B in(('G',G),('D',D)):
    os=[('epaule',B['epaule'],-1),('coude',B['coude'],0),('main',B['main'],1)]
    for f in('pouce','index','majeur','annulaire','auriculaire'):
        for i,k in enumerate(B[f]): os.append((f+str(i),k,2 if i==0 else len(os)-1))
    idx={k:i for i,(_,k,_) in enumerate(os)}; idx[4 if nom=='G' else 27]=2
    # maillage de ce bras, subdivisé une fois
    o=[m for m in S.objects if m.type=='MESH' and len(m.data.polygons)>300 and (np.mean([(m.matrix_world@v.co).x for v in m.data.vertices])>0)==(nom=='G')][0]
    me=o.data.copy();bm=bmesh.new();bm.from_mesh(me);
    q=bpy.data.objects.new('q',me);S.collection.objects.link(q)
    for g in o.vertex_groups:q.vertex_groups.new(name=g.name)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(me);bm.free()
    md=q.modifiers.new('s','SUBSURF');md.levels=md.render_levels=1;md.boundary_smooth='PRESERVE_CORNERS';q.matrix_world=o.matrix_world
    dg=bpy.context.evaluated_depsgraph_get();e=q.evaluated_get(dg).to_mesh();e.calc_loop_triangles()
    vn={i:g.name for i,g in enumerate(o.vertex_groups)};P=np.array([q.matrix_world@v.co for v in e.vertices]);M3=q.matrix_world.to_3x3();N=np.array([M3@v.normal for v in e.vertices]);N/=np.linalg.norm(N,axis=1,keepdims=True)
    W=np.zeros((len(P),len(os)),np.float32)
    for v in e.vertices:
        for g in v.groups:
            k=num(vn[g.group]); 
            if k in idx: W[v.index,idx[k]]+=g.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-6)
    p0=H[J[B['main']]];f=H[J[B['majeur'][0]]]-p0;f/=np.linalg.norm(f);s=H[J[B['index'][0]]]-H[J[B['auriculaire'][0]]];s-=f*(s@f);s/=np.linalg.norm(s)
    t=np.mean([H[J[B[k][3]]]-H[J[B[k][0]]] for k in('index','majeur','annulaire','auriculaire')],0);n=np.cross(f,s);n=n if n@t>0 else -n   # n : sort de la paume
    # main droite, paume vers le bas (-y), doigts vers -z : le pouce est vers -x
    R=np.stack([(-s if nom=='D' else s),-n,-f]);sc=.0088
    if np.linalg.det(R)<0: print('repère miroir',nom)
    X=lambda a:(R@(np.asarray(a)-p0).T).T*sc
    uv=e.uv_layers.active.data;key={};V=[];F=[]
    for tri in e.loop_triangles:
        r=[]
        for li in tri.loops:
            vi=e.loops[li].vertex_index;u=uv[li].uv;k=(vi,round(u[0],5),round(u[1],5))
            if k not in key:key[k]=len(V);V.append(k)
            r.append(key[k])
        F.append(r)
    vi=np.array([k[0] for k in V]);out[nom]=dict(p=X(P[vi]),n=(R@N[vi].T).T,uv=np.array([[k[1],k[2]] for k in V]),w=W[vi],f=np.array(F),os=[(a,X(H[J[k]]).tolist(),pp) for a,k,pp in os])
    print(nom,len(V),len(F),{a:np.round(p,3).tolist() for a,p,_ in out[nom]['os']})
np.savez('/tmp/w/bras.npz',**{f'{n}_{k}':v for n,d in out.items() for k,v in d.items() if k!='os'});json.dump({n:d['os'] for n,d in out.items()},open('/tmp/w/bras_os.json','w'))
