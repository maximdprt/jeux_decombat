import sys,os,gc,time,torch,numpy as np
sys.path.insert(0,'/tmp/lib/tsg');torch.set_num_threads(2);W='/tmp/lib/tsg/w';from PIL import Image
L=sys.argv[2:]
if sys.argv[1]=='enc':
    from transformers import Dinov2Model,BitImageProcessor
    m=Dinov2Model.from_pretrained(W+'/image_encoder_dinov2',torch_dtype=torch.bfloat16).eval();f=BitImageProcessor.from_pretrained(W+'/feature_extractor_dinov2')
    for n in L:
        im=np.array(Image.open(f'/tmp/da/{n}.png').convert('RGB')).astype(float);k=np.array(Image.open(f'/tmp/da/{n}_m.png').convert('L')).astype(float)/255;ys,xs=np.where(k>.5);im=im*k[...,None]+255*(1-k[...,None]);im=im[ys.min():ys.max()+1,xs.min():xs.max()+1];S=int(max(im.shape[:2])*1.12);c=np.full((S,S,3),255.);y=(S-im.shape[0])//2;x=(S-im.shape[1])//2;c[y:y+im.shape[0],x:x+im.shape[1]]=im
        with torch.no_grad():torch.save(m(f(Image.fromarray(c.astype('uint8')),return_tensors='pt').pixel_values.to(torch.bfloat16)).last_hidden_state,f'/tmp/da/{n}.emb')
        print(n,flush=True)
else:
    from triposg.models.transformers import TripoSGDiTModel;from triposg.schedulers import RectifiedFlowScheduler
    m=TripoSGDiTModel.from_pretrained(W+'/transformer',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True).eval();gc.collect()
    for n in L:
        s=RectifiedFlowScheduler.from_pretrained(W+'/scheduler');e=torch.load(f'/tmp/da/{n}.emb');e=torch.cat([torch.zeros_like(e),e]);s.set_timesteps(32);z=torch.randn((1,2048,m.config.in_channels),generator=torch.Generator().manual_seed(7),dtype=torch.bfloat16);t0=time.time()
        with torch.no_grad():
            for i,t in enumerate(s.timesteps):
                p=m(torch.cat([z,z]),t.expand(2),encoder_hidden_states=e,return_dict=False)[0];u,c=p.chunk(2);z=s.step(u+7*(c-u),t,z,return_dict=False)[0].to(torch.bfloat16)
                if i%8==0:print(n,i,round(time.time()-t0),flush=True)
        torch.save([z],f'/tmp/da_{n}_a.z');print(n,'fini',flush=True)
