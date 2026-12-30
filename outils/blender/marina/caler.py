import numpy as np,cv2,sys
from scipy.optimize import minimize
n,b=sys.argv[1],sys.argv[2];d=np.load(f'/tmp/{n}_uv.npz');P,F=d['p'],d['f'];M=cv2.imread(f'/tmp/da/{b}_m.png',0)>127;ys,xs=np.where(M);M=M[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.uint8);h=420;k=h/M.shape[0];M=cv2.resize(M,(int(M.shape[1]*k),h),interpolation=cv2.INTER_AREA);W=420;pad=np.zeros((h+60,W),np.uint8);x0=(W-M.shape[1])//2;pad[30:30+h,x0:x0+M.shape[1]]=M;ctr=P.mean(0);H=np.ptp(P[:,1])
def proj(q,Q):
    ya,pi,ro,inv,s,tx,ty=q;c,s_=np.cos(ya),np.sin(ya);X=Q-ctr;x=X[:,0]*c-X[:,2]*s_;z=X[:,0]*s_+X[:,2]*c;y=X[:,1]*np.cos(pi)-z*np.sin(pi);z=X[:,1]*np.sin(pi)+z*np.cos(pi);x,y=x*np.cos(ro)-y*np.sin(ro),x*np.sin(ro)+y*np.cos(ro);f=1/(1-z*inv);return np.stack([x*f*s+tx,-y*f*s+ty],1),z
def sil(q):
    xy,_=proj(q,P);I=np.zeros_like(pad);T=(xy[F]*8).astype(np.int32)
    for t in T:cv2.fillConvexPoly(I,t,1,shift=3)
    return I
LIM=np.radians(float(sys.argv[3]) if len(sys.argv)>3 else 90)
def cout(q):I=sil(q);return 1-(I&pad).sum()/(I|pad).sum()+8*max(0,abs(q[0])-LIM)**1+4*max(0,abs(q[1])-np.radians(9))+2*max(0,-q[3])
s0=h/H;best=None
for ya in np.radians([0]):
    for pi in np.radians([-8,0,8]):
        for inv in(0,.25):q=[ya,pi,0,inv,s0,W/2,30+h/2];c=cout(q);best=min(best or(9,),(c,q));
print('départ',round(best[0],3),np.degrees(best[1][:2]));q=np.array(best[1]);e=np.array([.05,.04,.02,.08,s0*.03,5,5])
rng=np.random.default_rng(0);mieux=(9,q)
for t in range(5):
    q0=mieux[1] if t else q;e2=e*(1 if t<2 else .6)*rng.choice([-1,1],7);sx=np.vstack([q0]+[q0+np.eye(7)[i]*e2[i] for i in range(7)]);r=minimize(cout,q0,method='Nelder-Mead',options=dict(initial_simplex=sx,maxfev=450,xatol=1e-3,fatol=1e-4));mieux=min(mieux,(r.fun,r.x),key=lambda z:z[0])
r.fun,q=mieux;print('final',round(r.fun,3),'lacet/tangage/roulis',np.degrees(q[:3]).round(1),'perspective',q[3].round(3))
# paramètres ramenés à l'image d'origine
g=1/k;np.savez(f'/tmp/{n}_cam.npz',q=q,g=g,ox=xs.min()-x0*g,oy=ys.min()-30*g,ctr=ctr);I=sil(q);cv2.imwrite('/tmp/v.png',np.dstack([I*255,pad*0,pad*255]))
