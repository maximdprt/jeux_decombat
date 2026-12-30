"""Bras droit à la première personne de Lumen : vraie anatomie, peau procédurale, manches. Repère : poignet à l'origine, doigts -Z, pouce +Y, paume -X (mètres)."""
import numpy as np,pickle,cv2,sys
from atelier import *
import atelier
V0=forme(1,{'african':1},.72,.42); J=joints(V0)
s='_r'; W0=J['hand'+s][0]; El=J['lowerarm'+s][0]; M=J['middle_01'+s][0]; ac=J['index_01'+s][0]-J['pinky_01'+s][0]
nz=-(M-W0)/np.linalg.norm(M-W0); ny=ac-nz*(ac@nz); ny/=np.linalg.norm(ny); nx=np.cross(ny,nz); R=np.stack([nx,ny,nz])
K=.0104 # cm -> m, main d'homme 19,5 cm
f=lambda X:(X-W0)@R.T*K
jl=[f'{d}_0{i}' for d in('thumb','index','middle','ring','pinky') for i in(1,2,3)]
JH={b:(f(J[b+s][0]),f(J[b+s][1])) for b in jl}; Ec=f(El)
Wm=WM.copy(); keep=['lowerarm'+s,'hand'+s]+[b+s for b in jl]; ix=[BN.index(b) for b in keep]
sel=(WM[:,ix].sum(1)>.97)
F,X,W,_=extrait(FACES,sel,V0,WM[:,ix]); X=f(X); W/=W.sum(1)[:,None]
# avant-bras aligné sur +Z
Q=rot(Ec,np.array([0,0,1.])); X=X*(1-W[:,:1])+(X@Q.T)*W[:,:1]; LA=np.linalg.norm(Ec)
# paume vérifiée
print('pouce y',JH['thumb_03'][1],'index',JH['index_01'][0],JH['index_03'][1],'coude',LA, 'faces',len(F))
# subdivision de Catmull-Clark dans Blender
import bpy
def catmull(X,F,W,n=1):
    bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('m'); me.from_pydata(X.tolist(),[],F.tolist()); o=bpy.data.objects.new('m',me); bpy.context.scene.collection.objects.link(o)
    at=[]; 
    for j in range(W.shape[1]):
        g=o.vertex_groups.new(name=str(j)); 
        for i in np.nonzero(W[:,j]>1e-3)[0]: g.add([int(i)],float(W[i,j]),'REPLACE')
    m=o.modifiers.new('s','SUBSURF'); m.levels=n; m.boundary_smooth='PRESERVE_CORNERS'; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); V=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',V); V=V.reshape(-1,3); G=np.array([list(p.vertices) for p in e.polygons]); U=np.zeros((len(V),W.shape[1]))
    for i,v in enumerate(e.vertices):
        for g in v.groups: U[i,g.group]=g.weight
    return V,G,U/U.sum(1)[:,None]
X,F,W=catmull(X,F,W,1); N=normales(X,F); print('quads',len(F))
os_=['avant','main']+jl
if __name__=='__main__': pickle.dump(dict(X=X,F=F,W=W,JH=JH,LA=LA,os=os_),open('main.pkl','wb'))
