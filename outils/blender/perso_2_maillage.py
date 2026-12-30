import sys,torch,numpy as np,gc
sys.path.insert(0,'/tmp/lib/tsg');torch.set_num_threads(2)
from triposg.models.autoencoders import TripoSGVAEModel
from skimage import measure;import scipy.ndimage as nd,trimesh
out=sys.argv[1];K=int(sys.argv[2]);z=torch.load(out+'.z')[0];print(z.shape,z.dtype)
vae=TripoSGVAEModel.from_pretrained('/tmp/lib/tsg/w',subfolder='vae',torch_dtype=torch.bfloat16).eval();b=1.005
f=lambda x:vae.decode(z,sampled_points=x).sample
@torch.no_grad()
def ev(i,k):return np.concatenate([f((torch.from_numpy(i[j:j+300000]).float()/k*2*b-b).unsqueeze(0).to(torch.bfloat16)).float().view(-1).numpy() for j in range(0,len(i),300000)])
k=64;g=np.stack(np.meshgrid(*[np.arange(k+1,dtype=np.int16)]*3,indexing='ij'),-1).reshape(-1,3);v=ev(g,k).reshape((k+1,)*3).astype(np.float32)
for k2 in [x for x in(128,256,512) if x<=K]:
    s=v>0;n=2 if k2<256 else 1;e=nd.binary_dilation(s,iterations=n)&~nd.binary_erosion(s,iterations=n,border_value=1);i=np.argwhere(e).astype(np.int16);m=np.zeros((k2+1,)*3,bool)
    for a in(-1,0,1):
        for bb in(-1,0,1):
            for c in(-1,0,1):q=np.clip(i*2+np.array([a,bb,c],np.int16),0,k2);m[q[:,0],q[:,1],q[:,2]]=True
    up=nd.zoom(v,(k2+1)/v.shape[0],order=1,output=np.float32);q=np.argwhere(m).astype(np.int16);del m;gc.collect();print(k2,len(q),flush=True);up[q[:,0],q[:,1],q[:,2]]=ev(q,k2);v=up
del vae;gc.collect();V,F,_,_=measure.marching_cubes(v,0);V=(V/K*2*b-b).astype(np.float32);print(len(V),len(F),V.min(0),V.max(0));trimesh.Trimesh(V,F,process=False).export(out+'.ply')
