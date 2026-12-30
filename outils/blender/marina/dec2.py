import sys,numpy as np
from skimage import measure;import trimesh
out=sys.argv[1];K=512;b=1.005;v=np.load(out+'.npy',mmap_mode='r');s=np.asarray(v>0);bb=[]
for a in range(3):
    w=np.where(s.any(axis=tuple(x for x in range(3) if x!=a)))[0];bb.append((max(w[0]-2,0),w[-1]+3))
del s;c=np.array(v[tuple(slice(*x) for x in bb)],dtype=np.float32);V,F,_,_=measure.marching_cubes(c,0);V=((V+[x[0] for x in bb])/K*2*b-b).astype(np.float32);print(len(V),len(F),V.min(0),V.max(0));trimesh.Trimesh(V,F,process=False).export(out+'.ply')
