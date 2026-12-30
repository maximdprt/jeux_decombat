import cv2,numpy as np
N=2048;L='/tmp/lib/obj/t_3b321da3_'
b=cv2.resize(cv2.imread(L+'0.png'),(N,N),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;o=cv2.resize(cv2.imread(L+'1.png'),(N,N),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;n=cv2.resize(cv2.imread(L+'2.png'),(N,N),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255*2-1
AO=o[...,2];RO=o[...,1];y,x=np.mgrid[0:N,0:N].astype(np.float32);u,v=x/N,y/N
lum=b@np.array([.114,.587,.299],np.float32)
# frontière gant / manche relevée sur l'atlas
pts=np.array([[0,.553],[.12,.528],[.213,.522],[.28,.462],[.33,.437],[.45,.432],[.58,.450],[.64,.452],[.72,.436],[.80,.43],[.83,.39],[.86,.42],[1,.50]]);lim=np.interp(u,pts[:,0],pts[:,1]);gant=(v<lim).astype(np.float32);gant=cv2.GaussianBlur(gant,(5,5),0)
rng=np.random.default_rng(3)
def bruit(s,k=1): return cv2.resize(rng.normal(size=(int(N/s),int(N/s))).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*k
hp=lum-cv2.GaussianBlur(lum,(0,0),7)
# cuir : grain en cellules
g=np.zeros((N,N),np.float32);P=rng.uniform(0,N,(52000,2)).astype(int);m=np.full((N,N),255,np.uint8);m[P[:,1],P[:,0]]=0;dt=cv2.distanceTransform(m,cv2.DIST_L2,5);cu=np.clip(dt/5.5,0,1)
usure=np.clip(bruit(60,.5)+bruit(18,.35),0,1)*.35
cuir=.52*(.050+.030*cu*.5+.03*usure)*(.35+.65*AO**1.4)
CU=np.stack([cuir*1.04,cuir*1.0,cuir*.99],-1)
pt=np.clip((hp-.035)*9,0,1)*(lum>.28);PT=np.stack([.09*np.ones_like(u),.22*np.ones_like(u),.36*np.ones_like(u)],-1); CU=CU*(1-pt[...,None]*.7)+PT*pt[...,None]*.7
# zones souples (tissu nervuré) un peu plus claires
souple=np.clip((b[...,1]-b[...,2]-.015)*14,0,1);CU*=1+.45*souple[...,None]
# manche : toile ripstop vert olive
rip=np.maximum((x%22<2.2),(y%22<2.2)).astype(np.float32);tis=.5+.5*np.sin(x*np.pi/1.5)*np.sin(y*np.pi/1.5)
gx=cv2.Sobel(cv2.GaussianBlur(AO,(0,0),3),cv2.CV_32F,1,0);pli=np.clip(n[...,1]*.35-n[...,2]*.0,-.3,.3)
ol=(.62+.38*AO)*(1+.05*tis-.02)*(1+.13*rip)*(1+bruit(120,.05)+bruit(9,.018))*(1+pli*.5)
MA=np.stack([.046*ol,.083*ol,.074*ol],-1)
C=MA*(1-gant[...,None])+CU*gant[...,None]
C=np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-6)**(1/2.4)-.055)
cv2.imwrite('/tmp/w/bras_c.png',np.clip(C*255,0,255).astype('uint8'))
R=(.93+0*u)*(1-gant)+gant*np.clip(.40+.16*(1-cu)+.22*souple+.25*pt-.10*usure,0,1)
cv2.imwrite('/tmp/w/bras_r.png',cv2.merge([np.zeros((N,N),np.uint8),np.clip(R*255,0,255).astype('uint8'),np.clip(AO*255,0,255).astype('uint8')]))
h=gant*(cu*.55)+(1-gant)*(rip*.8+tis*.18);dx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8;dy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8
nn=n.copy();nn[...,2]=n[...,2]*1.15-dx*1.1;nn[...,1]=n[...,1]*1.15+dy*1.1;nn/=np.linalg.norm(nn,axis=-1,keepdims=True)+1e-6
cv2.imwrite('/tmp/w/bras_n.png',np.clip((nn*.5+.5)*255,0,255).astype('uint8'))
cv2.imwrite('/tmp/tx.jpg',cv2.resize(np.hstack([cv2.imread('/tmp/w/bras_c.png'),cv2.imread('/tmp/w/bras_n.png')]),(1600,800),interpolation=cv2.INTER_AREA))
