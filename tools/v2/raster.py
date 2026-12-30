import numpy as np,numba as nb
@nb.njit(cache=True)
def zbuf(u,v,d,T,w,h):
    Z=np.full((h,w),-1e9);I=np.full((h,w),-1)
    for t in range(len(T)):
        a,b,c=T[t]; x0,y0,x1,y1,x2,y2=u[a],v[a],u[b],v[b],u[c],v[c]
        A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(A)<1e-12: continue
        for y in range(max(0,int(np.floor(min(y0,y1,y2)))),min(h,int(np.ceil(max(y0,y1,y2)))+1)):
            for x in range(max(0,int(np.floor(min(x0,x1,x2)))),min(w,int(np.ceil(max(x0,x1,x2)))+1)):
                w1=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/A; w2=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/A
                if w1<-1e-3 or w2<-1e-3 or w1+w2>1.001: continue
                z=d[a]+w1*(d[b]-d[a])+w2*(d[c]-d[a])
                if z>Z[y,x]: Z[y,x]=z;I[y,x]=t
    return Z,I
@nb.njit(cache=True)
def uvraster(uv,T,n):
    """triangle et barycentriques de chaque texel"""
    I=np.full((n,n),-1);B=np.zeros((n,n,2),np.float32)
    for t in range(len(T)):
        a,b,c=T[t]; x0,y0=uv[a,0]*n-.5,uv[a,1]*n-.5;x1,y1=uv[b,0]*n-.5,uv[b,1]*n-.5;x2,y2=uv[c,0]*n-.5,uv[c,1]*n-.5
        A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(A)<1e-12: continue
        for y in range(max(0,int(np.floor(min(y0,y1,y2)))-1),min(n,int(np.ceil(max(y0,y1,y2)))+2)):
            for x in range(max(0,int(np.floor(min(x0,x1,x2)))-1),min(n,int(np.ceil(max(x0,x1,x2)))+2)):
                w1=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/A; w2=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/A
                e=.0 if I[y,x]>=0 else .0
                if w1<-e or w2<-e or w1+w2>1+e: continue
                I[y,x]=t;B[y,x,0]=w1;B[y,x,1]=w2
    return I,B
