# ferme l'anneau du col d'Iris derrière la tête (le volume généré l'avait laissé ouvert)
import numpy as np
d=dict(np.load('/tmp/iris_da_uv0.npz'));P=d['p'];G=[(-.177,1.664,-.172),(-.150,1.692,-.186),(-.085,1.728,-.212),(0,1.742,-.224),(.080,1.728,-.205),(.138,1.692,-.162),(.161,1.662,-.134)];G=np.array(G)
from scipy.interpolate import CubicSpline
t=np.linspace(0,1,len(G));C=CubicSpline(t,G);u=np.linspace(0,1,22);c=C(u);T=C(u,1);T/=np.linalg.norm(T,axis=1,keepdims=True);n0=len(P);m=10;V=[];N=[]
for i in range(len(u)):
    a=np.cross(T[i],[0,1,0]);a/=np.linalg.norm(a);b=np.cross(a,T[i])
    for k in range(m):
        q=k/m*2*np.pi;n=a*np.cos(q)+b*np.sin(q);V.append(c[i]+a*np.cos(q)*.017+b*np.sin(q)*.024);N.append(n)
F=[]
for i in range(len(u)-1):
    for k in range(m):
        x,y=n0+i*m+k,n0+i*m+(k+1)%m;F+=[[x,y,x+m],[y,y+m,x+m]]
F=np.array(F);A=np.r_[P,V];f=F[0];s=np.dot(np.cross(A[f[1]]-A[f[0]],A[f[2]]-A[f[0]]),N[0]);F=F if s>0 else F[:,::-1]
k=np.argmin(np.linalg.norm(P-np.array([-.21,1.634,-.15]),axis=1));d['p']=A;d['n']=np.r_[d['n'],N];d['uv']=np.r_[d['uv'],np.repeat(d['uv'][k][None],len(V),0)];d['vi']=np.r_[d['vi'],d['vi'].max()+1+np.arange(len(V))];d['f']=np.r_[d['f'],F];np.savez('/tmp/iris_da_uv.npz',**d);print(len(V),'sommets ajoutés')
