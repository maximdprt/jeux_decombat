import numpy as np,cv2,sys
n,b=sys.argv[1],sys.argv[2];d=np.load(f'/tmp/{n}_uv.npz');P,F,N=d['p'],d['f'],d['n'];h=1000;H=P[:,1].max();s=h/H;w=640
xy=np.stack([P[:,0]*s+w/2,(H-P[:,1])*s],1);o=np.argsort(P[F].mean(1)[:,2]);I=np.full((h,w,3),255,np.uint8);L=np.array([-.45,.5,.75]);L/=np.linalg.norm(L);fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12;sh=(40+200*np.clip(fn@L,0,1))
for i in o:
    if fn[i,2]>0:cv2.fillConvexPoly(I,(xy[F[i]]*8).astype(np.int32),(int(sh[i]),)*3,shift=3)
im=cv2.imread(f'/tmp/da/{b}.png');k=1000/im.shape[0];im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
def gr(I):
    for x in range(0,I.shape[1],50):cv2.line(I,(x,0),(x,I.shape[0]),(0,0,255) if x%100==0 else(0,180,255),1);cv2.putText(I,str(x),(x+1,9),0,.33,(255,0,0),1)
    for y in range(0,I.shape[0],50):cv2.line(I,(0,y),(I.shape[1],y),(0,0,255) if y%100==0 else(0,180,255),1);cv2.putText(I,str(y),(1,y+10),0,.33,(255,0,0),1)
    return I
cv2.imwrite('/tmp/v.png',np.hstack([gr(im),gr(I)]));print(im.shape,s)
