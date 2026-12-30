"""Version jeu d'un héros v2 : soude, allège (3 niveaux), convertit le squelette vers les noms du jeu, écrit GLB + webp + rigs."""
import pickle,numpy as np,cv2,sys,os,json,bpy
from scipy.spatial import cKDTree
from glb import glb
n=sys.argv[1]; D=pickle.load(open(f'out_{n}.pkl','rb')); O='/home/claude/jeux_decombat/public/assets/v2'; BN=D['BN']; J=D['J']
def reg(b):
    s={'_l':'D','_r':'G'}.get(b[-2:],''); a=b[:-2] if s else b
    if a in('pelvis','spine_01'): return [('bassin',1)]
    if a=='spine_02': return [('bassin',.35),('torse',.65)]
    if a in('spine_03','clavicle'): return [('torse',1)]
    if a=='neck_01': return [('torse',.5),('tete',.5)]
    if a=='head': return [('tete',1)]
    if a.startswith('thumb'): return [('pouce'+s,1)]
    if a.split('_')[0] in('index','middle','ring','pinky'): return [(('doigts' if a.endswith('01') else 'bouts')+s,1)]
    return [({'upperarm':'bras','lowerarm':'avant','hand':'main','thigh':'cuisse','calf':'tibia','foot':'pied','ball':'pied'}[a]+s,1)]
OS=['bassin','torse','tete']+[k+c for c in 'GD' for k in('bras','avant','main','doigts','bouts','pouce','cuisse','tibia','pied')]
M=np.zeros((len(BN),len(OS))); 
for i,b in enumerate(BN):
    for o,w in reg(b): M[i,OS.index(o)]=w
PAR=dict(torse='bassin',tete='torse')
for c in 'GD': PAR.update({'bras'+c:'torse','avant'+c:'bras'+c,'main'+c:'avant'+c,'doigts'+c:'main'+c,'bouts'+c:'doigts'+c,'pouce'+c:'main'+c,'cuisse'+c:'bassin','tibia'+c:'cuisse'+c,'pied'+c:'tibia'+c})
p={}; m=lambda *b:np.mean([J[x][0] for x in b],0)
p['bassin']=J['pelvis'][0];p['torse']=J['spine_02'][0];p['tete']=J['head'][0]
for s,c in(('_l','D'),('_r','G')):
    for k,b in(('bras','upperarm'),('avant','lowerarm'),('main','hand'),('cuisse','thigh'),('tibia','calf'),('pied','foot'),('pouce','thumb_01')): p[k+c]=J[b+s][0]
    p['doigts'+c]=m(*[f'{d}_01{s}' for d in('index','middle','ring','pinky')]); p['bouts'+c]=m(*[f'{d}_02{s}' for d in('index','middle','ring','pinky')])
bout={}
for s,c in(('_l','D'),('_r','G')): bout.update({'bras'+c:p['avant'+c],'avant'+c:p['main'+c],'main'+c:p['doigts'+c],'doigts'+c:p['bouts'+c],'bouts'+c:m(*[f'{d}_03{s}' for d in('index','middle','ring','pinky')]),'pouce'+c:J['thumb_02'+s][0],'cuisse'+c:p['tibia'+c],'tibia'+c:p['pied'+c],'pied'+c:J['ball'+s][0]})
from scipy.spatial.transform import Rotation as Ro
def rq(o):
    if o not in bout: return Ro.identity()
    d=bout[o]-p[o]; d/=np.linalg.norm(d); v=np.cross([0,1,0],d); s=np.linalg.norm(v); return Ro.from_rotvec(v/(s+1e-9)*np.arctan2(s,d[1]))
Rg={o:rq(o) for o in OS}; jt=[]
for o in OS:
    q=PAR.get(o); t=p[o]*.01 if not q else Rg[q].inv().apply((p[o]-p[q])*.01); r=Rg[o] if not q else Rg[q].inv()*Rg[o]; jt.append((o,q,t,r.as_quat()))
def alleger(L,cible):
    V=[];F=[];U=[];W=[];k=0
    for a in L: V.append(a['V']);F.append(a['F']+k);U.append(a['uv']);W.append(a['W']);k+=len(a['V'])
    V=np.vstack(V);F=np.vstack(F);U=np.vstack(U);W=np.vstack(W)@M; q,ix,inv=np.unique(np.round(V*300).astype(np.int64),axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); X=V[ix]*.01; G=inv[F]; ok=(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2]); G=G[ok];lu=U[F[ok]].reshape(-1,2)
    bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('m'); me.vertices.add(len(X)); me.vertices.foreach_set('co',X.ravel()); me.loops.add(len(G)*3); me.loops.foreach_set('vertex_index',G.ravel().astype(np.int32)); me.polygons.add(len(G)); me.polygons.foreach_set('loop_start',np.arange(0,len(G)*3,3,dtype=np.int32)); uvl=me.uv_layers.new(name='UV'); uvl.data.foreach_set('uv',lu.astype('f').ravel()); me.update(calc_edges=True); me.validate(); o=bpy.data.objects.new('m',me); bpy.context.scene.collection.objects.link(o)
    d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,cible/len(G)); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); Y=np.zeros(len(e.vertices)*3);e.vertices.foreach_get('co',Y);Y=Y.reshape(-1,3);T=np.zeros(len(e.loop_triangles)*3,int);e.loop_triangles.foreach_get('vertices',T);Lp=np.zeros(len(e.loop_triangles)*3,int);e.loop_triangles.foreach_get('loops',Lp);uv=np.zeros(len(e.loops)*2);e.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[Lp]
    Tt=T.reshape(-1,3); nf=np.cross(Y[Tt[:,1]]-Y[Tt[:,0]],Y[Tt[:,2]]-Y[Tt[:,0]]); N=np.zeros_like(Y); [np.add.at(N,Tt[:,i],nf) for i in range(3)]
    dd,ii=cKDTree(X).query(Y,k=3); w=1/(dd+1e-5); w/=w.sum(1)[:,None]; Wn=np.einsum('ij,ijk->ik',w,W[ix][ii])
    key=np.column_stack([T,np.round(uv*8192).astype(int)]); _,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); return dict(V=Y[T[i]],N=N[T[i]],W=Wn[T[i]],uv=uv[i],F=inv.reshape(-1,3))
fin=[a for a in D['m'] if a['nom'].startswith(('tete','main'))]; reste=[a for a in D['m'] if a not in fin and not a['nom'].startswith('oeil')]; yeux=[a for a in D['m'] if a['nom'].startswith('oeil')]
def assemble(L):
    V=np.vstack([a['V'] for a in L]);k=np.cumsum([0]+[len(a['V']) for a in L]); return dict(V=V,N=np.vstack([a['N'] for a in L]),W=np.vstack([a['W'] for a in L]),uv=np.vstack([a['uv'] for a in L]),F=np.vstack([a['F']+b for a,b in zip(L,k)]))
ve=D['verre']; tv=lambda c:(lambda V,F:dict(V=V,F=F))(np.vstack([a['V'] for a in ve])*.01,np.vstack([a['F'] for a in ve]))
from atelier import normales
for lod,(a,b,y) in enumerate(((9000,42000,1),(2600,12500,1),(900,4600,0))):
    A=assemble([alleger(fin,a),alleger(reste,b)]+([alleger(yeux,600)] if y else [])); ms=[dict(nom=f'corps',mat='tenue',**A)]
    if lod<2: q=tv(0); W=np.zeros((len(q['V']),len(OS)));W[:,2]=1; ms.append(dict(nom='verre',mat='verre',V=q['V'],F=q['F'],N=normales(q['V'],q['F']),uv=None,W=W))
    print(n,'lod',lod,glb(f'{O}/{n}_{lod}.glb',ms,jt),len(A['V']))
c,o,nn,e=D['tex']; r=lambda i,s:cv2.resize(i,(s,s),interpolation=cv2.INTER_AREA)
# occlusion légèrement mêlée à la couleur, le reste dans la carte dédiée
for k,i,q in(('c',r(c,2048),86),('n',r(nn,2048),86),('orm',r(o[...,::-1],1024),82)): cv2.imwrite(f'{O}/{n}_{k}.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])
f=O+'/rigs.json'; g=json.load(open(f)) if os.path.exists(f) else {}; g[n]={k:np.round(p[k]*.01,4).tolist() for k in OS}; json.dump(g,open(f,'w')); os.system(f'ls -la {O}/{n}_*')
