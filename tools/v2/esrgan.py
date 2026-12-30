import torch,torch.nn as nn,torch.nn.functional as F,numpy as np,cv2,sys
class RDB(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__(); [setattr(s,f'conv{i+1}',nn.Conv2d(n+i*g,g if i<4 else n,3,1,1)) for i in range(5)]
    def forward(s,x):
        L=[x]
        for i in range(4): L.append(F.leaky_relu(getattr(s,f'conv{i+1}')(torch.cat(L,1)),.2))
        return s.conv5(torch.cat(L,1))*.2+x
class RR(nn.Module):
    def __init__(s): super().__init__(); s.rdb1,s.rdb2,s.rdb3=RDB(),RDB(),RDB()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s):
        super().__init__(); c=lambda a,b:nn.Conv2d(a,b,3,1,1); s.conv_first=c(3,64); s.body=nn.Sequential(*[RR() for _ in range(23)]); s.conv_body=c(64,64);s.conv_up1=c(64,64);s.conv_up2=c(64,64);s.conv_hr=c(64,64);s.conv_last=c(64,3)
    def forward(s,x):
        f=s.conv_first(x);f=f+s.conv_body(s.body(f)); a=lambda t:F.leaky_relu(t,.2); u=lambda t:F.interpolate(t,scale_factor=2,mode='nearest'); f=a(s.conv_up1(u(f)));f=a(s.conv_up2(u(f)));return s.conv_last(a(s.conv_hr(f)))
net=Net();net.load_state_dict(torch.load('/home/claude/work/libre/esr.pth')['params_ema']);net.eval()
def up(im,t=192,p=12):
    """im BGR uint8 -> x4"""
    h,w=im.shape[:2]; o=np.zeros((h*4,w*4,3),'uint8'); q=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REFLECT)[...,::-1].astype('float32')/255
    with torch.inference_mode():
        for y in range(0,h,t):
            for x in range(0,w,t):
                a=q[y:y+t+2*p,x:x+t+2*p]
                if a.std()<.012: r=cv2.resize(a,None,fx=4,fy=4)
                else: r=net(torch.from_numpy(a.transpose(2,0,1).copy())[None])[0].numpy().transpose(1,2,0)
                r=r[4*p:r.shape[0]-4*p,4*p:r.shape[1]-4*p]; o[y*4:y*4+r.shape[0],x*4:x*4+r.shape[1]]=np.clip(r[...,::-1]*255,0,255)
    return o
if __name__=='__main__':
    for a in range(1,len(sys.argv),2):
        im=cv2.imread(sys.argv[a],-1); 
        if im.shape[2]==4: al=im[...,3]; bg=(im[...,:3]*(al[...,None]/255.)+ (1-al[...,None]/255.)*128).astype('uint8'); m=(al>120).astype('uint8'); from scipy import ndimage as ndi; ii=ndi.distance_transform_edt(m==0,return_indices=True)[1]; bg=np.where(m[...,None]>0,im[...,:3],cv2.GaussianBlur(im[...,:3][ii[0],ii[1]],(0,0),3)); r=np.dstack([up(bg),cv2.resize(al,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)])
        else: r=up(im)
        cv2.imwrite(sys.argv[a+1],r); print(sys.argv[a+1],r.shape,flush=True)
