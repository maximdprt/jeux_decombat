import numpy as np,cv2,scipy.ndimage as nd
def fl(a,sx,sy):return nd.gaussian_filter(a.astype(np.float32),(sy,sx),mode='wrap')
R=np.random.default_rng(4)
def bruit(n,s,oct=4,seed=0):
    r=np.random.default_rng(seed);o=np.zeros((n,n),np.float32);a=1;t=0
    for i in range(oct):
        k=max(2,int(n/s*2**i));g=r.standard_normal((k,k)).astype(np.float32);g=np.pad(g,2,mode='wrap');q=cv2.resize(g,(int(n*(k+4)/k),)*2,interpolation=cv2.INTER_CUBIC);d=int(2*n/k);o+=a*q[d:d+n,d:d+n];t+=a*a;a*=.5
    return o/np.sqrt(t)
def lin(h):h=h.lstrip('#');return np.array([int(h[i:i+2],16) for i in(0,2,4)],np.float32)/255
def sauve(n,c):cv2.imwrite(f'/tmp/mar/{n}.png',(np.clip(c,0,1)[...,::-1]*255).round().astype(np.uint8))
def dalles(n,N,rangs,cols,joint,pal,jc,biseau,seed,contraste):
    r=np.random.default_rng(seed);c=np.zeros((N,N,3),np.float32);h=N/rangs;yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
    for i in range(rangs):
        L=r.uniform(.75,1.3,cols);L=L/L.sum()*N;x=np.concatenate([[0],np.cumsum(L)]);dec=r.uniform(0,N)
        for j in range(cols):
            y0,y1=int(i*h),int((i+1)*h);X=(xx[y0:y1]-x[j]-dec)%N;m=X<L[j];Y=yy[y0:y1]-i*h
            d=np.minimum(np.minimum(X,L[j]-X),np.minimum(Y,h-Y))
            b=lin(pal[r.integers(len(pal))])*(1+r.normal(0,contraste));g=1+.045*(X/L[j]-.5)*r.choice([-1,1])+.05*(.5-Y/h)*r.uniform(-1,1)
            px=b[None,None]*g[...,None];e=np.clip(1-abs(d-joint-biseau*.6)/(biseau*.7),0,1);lum=np.where((Y<h/2)&(np.minimum(Y,h-Y)<np.minimum(X,L[j]-X)),.09,np.where(np.minimum(Y,h-Y)<np.minimum(X,L[j]-X),-.07,.02));px=px*(1+e*lum)[...,None]
            k=np.clip((d-joint)/2.2,0,1)[...,None];px=lin(jc)*(1-k)+px*k;c[y0:y1][m]=px[m]
    b=bruit(N,220,4,seed);p=fl(R.standard_normal((N,N)),14,1.6);p/=p.std()
    sauve(n,c*(1+.016*b+.008*p)[...,None])
dalles('pave',2048,6,4,3.2,['#EADCCB','#E2D3C6','#D9CAC6','#EFE3D3','#D3C6CB','#E6D6C4'],'#A08E92',7,3,.022)
dalles('pierre',1024,5,3,2.4,['#F1E6D4','#EBDFCD','#F4EBDC','#E8DAC8'],'#C2AFA2',6,8,.014)
N=1024;b=bruit(N,300,5,7);w=np.zeros((N,N),np.float32)
for s,sx,sy,a in((1,34,16,1),(2,70,30,1.2),(3,13,5,.35)):q=fl(np.random.default_rng(s).standard_normal((N,N)),sx,sy);w+=a*q/q.std()
sauve('stuc',np.repeat((.962+.012*b+.010*w)[...,None],3,2))
