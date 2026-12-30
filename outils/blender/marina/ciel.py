import numpy as np,cv2
r=np.random.default_rng(12);W,H=4096,2048
def h(x):return np.array([int(x[i:i+2],16) for i in(1,3,5)],np.float32)/255
v=np.linspace(1,-1,H)*90;c=np.zeros((H,W,3),np.float32)
k=[(-90,'#9FDCF0'),(-1,'#CDEFF8'),(4,'#BFE9F8'),(14,'#8FD5F7'),(32,'#5DBDF4'),(60,'#3C9FEA'),(90,'#2F8CE0')]
for i in range(3):c[...,i]=np.interp(v,[a for a,_ in k],[h(b)[i] for _,b in k])[:,None]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
A=np.zeros((H,W),np.float32);C=np.zeros((H,W,3),np.float32)
haut,mid,bas=h('#FFFDF6'),h('#EAF1FB'),h('#A9C3E6')
def puff(x,y,R,yb,Hc):
    R=max(R,3);x0,x1,y0,y1=int(x-R-2),int(x+R+3),int(max(0,y-R-2)),int(min(H,y+R+3));ix=np.arange(x0,x1)%W;Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);dx,dy=(X-x)/R,(Y-y)/R;an=np.arctan2(dy,dx);d=np.sqrt(dx*dx+dy*dy)*(1+.05*np.sin(an*5+x)+.035*np.sin(an*9+y))
    a=np.clip((1-d)/.10,0,1)*np.clip((yb-Y)/(6+R*.12),0,1);l=np.clip(.52-.62*dy-.30*dx,0,1);l=l*.72+.28*np.clip((yb-Y)/Hc,0,1);l=np.clip((l-.18)/.60,0,1);l=l*l*(3-2*l)
    px=np.where(l[...,None]<.5,bas+(mid-bas)*(l[...,None]*2),mid+(haut-mid)*(l[...,None]*2-1));s=np.ix_(range(y0,y1),ix);a=a[...,None];C[s]=C[s]*(1-a)+px*a;A[s]=A[s]*(1-a[...,0])+a[...,0]
def nuage(az,el,L,Hc):
    x0=az/360*W;yb=(90-el)/180*H;n=int(46+L/6);P=[]
    for i in range(n):
        t=r.normal(0,.33);
        if abs(t)>1:continue
        m=(1-t*t)**1.2*(.65+.35*np.sin(t*7+az));u=r.uniform(0,1);P.append((x0+t*L,yb-u*m*Hc*.95,(.13+.17*r.random())*Hc*(1.15-.5*u)*(1-.45*abs(t)),yb,Hc))
    P.sort(key=lambda q:q[1]+q[2]*.3)
    for q in P:puff(*q)
for az in range(0,360,24):nuage(az+r.uniform(-9,9),r.uniform(3,6),r.uniform(130,260),r.uniform(45,95))
for az,el,L,Hc in((20,13,330,230),(75,20,250,150),(118,11,380,260),(170,24,280,170),(205,12,330,220),(250,17,390,270),(300,26,260,140),(330,12,300,210),(145,42,220,90),(275,48,240,100),(40,44,200,80)):nuage(az,el,L,Hc)
B=cv2.GaussianBlur(np.dstack([C,A]),(0,0),1.3);a=np.clip(B[...,3:],0,1);voile=np.clip(1-(yy*0+((H/2-yy)/H*180))/16,0,1)[...,None]*.38
o=c*(1-a)+B[...,:3]*(1) if False else c*(1-a)+np.where(a>0,B[...,:3]/np.maximum(a,1e-3),0)*a*(1-voile)+c*a*voile
cv2.imwrite('/tmp/mar/ciel.png',(np.clip(o,0,1)[...,::-1]*255).round().astype(np.uint8))
