# rendu ombré rapide : python zb.py sortie x0 x1 y0 y1 (fractions de hauteur) fichiers…
import numpy as np,sys
def charge(f):
    if f.endswith('.npz'):
        d=np.load(f);return d['p'],d['n']
    import struct
    b=open(f,'rb').read();i=b.index(b'end_header\n')+11;h=b[:i].decode().split('\n');nv=int([l for l in h if l.startswith('element vertex')][0].split()[-1]);nf=int([l for l in h if l.startswith('element face')][0].split()[-1]);p=[l for l in h if l.startswith('property') and 'list' not in l];print(p)
    dt=np.dtype([(l.split()[-1],{'float':'<f4','double':'<f8','uchar':'u1'}[l.split()[1]]) for l in p]);v=np.frombuffer(b,dt,nv,i);P=np.stack([v['x'],v['y'],v['z']],1).astype(np.float64);F=np.frombuffer(b,np.dtype([('n','u1'),('i','<i4',3)]),nf,i+nv*dt.itemsize)['i'];fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,F[:,k],fn)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;return P,N
if __name__=='__main__':
    for f in sys.argv[1:]:P,N=charge(f);print(f,len(P),P.min(0),P.max(0))
