import sys,torch,numpy as np,time,trimesh
sys.path.insert(0,'/tmp/lib/tsg'); torch.set_num_threads(2)
from PIL import Image
from triposg.pipelines.pipeline_triposg import TripoSGPipeline
import triposg.pipelines.pipeline_triposg as PP
from skimage import measure
import scipy.ndimage as nd
def extraire(geometric_func,device,bounds=(-1.005,)*3+(1.005,)*3,dense_octree_depth=8,hierarchical_octree_depth=9):
    b=1.005; lin=lambda k:torch.linspace(-b,b,k+1)
    def ev(ijk,k): return geometric_func((ijk.float()/k*2*b-b).unsqueeze(0).to(torch.bfloat16)).float().view(-1).numpy()
    torch.save([c.cell_contents for c in (geometric_func.__closure__ or []) if isinstance(c.cell_contents,torch.Tensor)],out+'.z')
    k=64; g=np.stack(np.meshgrid(*[np.arange(k+1)]*3,indexing='ij'),-1).reshape(-1,3); v=ev(torch.from_numpy(g),k).reshape((k+1,)*3); print('64',(v>0).mean(),flush=True)
    for k2 in (128,256,512):
        up=nd.zoom(v,(k2+1)/v.shape[0],order=1); s=v>0; e=nd.binary_dilation(s,iterations=2 if k2<512 else 1)&~nd.binary_erosion(s,iterations=2 if k2<512 else 1); m=np.zeros((k2+1,)*3,bool); i=np.argwhere(e)
        for a in (-1,0,1):
            for bb in (-1,0,1):
                for c in (-1,0,1): q=np.clip(i*2+[a,bb,c],0,k2); m[q[:,0],q[:,1],q[:,2]]=True
        q=np.argwhere(m); print(k2,len(q),flush=True); r=np.concatenate([ev(torch.from_numpy(q[j:j+400000]),k2) for j in range(0,len(q),400000)]); up[q[:,0],q[:,1],q[:,2]]=r; v=up.astype(np.float32)
    np.save(out+'.npy',v.astype(np.float16)); V,F,_,_=measure.marching_cubes(v,0); return [((V/512*2*b-b).astype(np.float32),np.ascontiguousarray(F))]
PP.hierarchical_extract_geometry=extraire
n,steps,seed,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
im=np.array(Image.open(f'/home/claude/recu/REYN-5v5-Claude/01_Personnages/Vues/{n}/Face.png').convert('RGB')).astype(float)
m=np.array(Image.open(f'/home/claude/jeux_decombat/outils/masques/{n.lower()}_face.png').convert('L').resize(im.shape[1::-1])).astype(float)/255
ys,xs=np.where(m>.5);im=im*m[...,None]+255*(1-m[...,None]);im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]
S=int(max(im.shape[:2])*1.12);c=np.full((S,S,3),255.);y=(S-im.shape[0])//2;x=(S-im.shape[1])//2;c[y:y+im.shape[0],x:x+im.shape[1]]=im
img=Image.fromarray(c.astype('uint8'));img.save(out+'.png')
t=time.time();p=TripoSGPipeline.from_pretrained('/tmp/lib/tsg/w',torch_dtype=torch.bfloat16);print('chargé',time.time()-t,flush=True)
with torch.no_grad(): o=p(image=img,generator=torch.Generator().manual_seed(seed),num_inference_steps=steps,guidance_scale=7.0).samples[0]
me=trimesh.Trimesh(o[0].astype(np.float32),np.ascontiguousarray(o[1]));me.export(out+'.ply');print(len(me.faces),me.bounds,time.time()-t)
