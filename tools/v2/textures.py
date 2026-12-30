import numpy as np,cv2,xatlas
from scipy.spatial import cKDTree
from atelier import *
def deplie(p,n):
    """un atlas pour toutes les pièces opaques ; renvoie sommets éclatés"""
    at=xatlas.Atlas(); L=[q for q in p.pieces if q['mode']!='verre']
    for q in L:
        s=q.get('uv',1.); at.add_mesh((q['V']*s).astype(np.float32),q['F'].astype(np.uint32))
    co=xatlas.ChartOptions(); co.max_iterations=1; co.max_cost=3.; po=xatlas.PackOptions(); po.resolution=n; po.padding=4; po.bilinear=True; po.create_image=False
    at.generate(co,po); out=[]
    for i,q in enumerate(L):
        vm,F,uv=at[i]; out.append((q,vm.astype(int),F.astype(int),uv))
    print('atlas',at.width,at.height,at.atlas_count,'remplissage',round(at.utilization,2) if np.isscalar(at.utilization) else at.utilization); return out
def ao_sommets(p,ray=48,dist=16):
    import trimesh
    V,F=joint([(q['V'],q['F']) for q in p.pieces if q['mode']!='verre']); m=trimesh.Trimesh(V,F,process=False); N=normales(V,F); rng=np.random.default_rng(1); hit=np.zeros(len(V))
    for k in range(ray):
        d=rng.normal(size=(len(V),3)); d/=np.linalg.norm(d,axis=1)[:,None]; d=d+N; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9
        r=m.ray.intersects_first(V+N*.12,d); h=r>=0
        if h.any():
            c=m.triangles_center[r[h]]; hit[np.nonzero(h)[0]]+=np.clip(1.2-np.linalg.norm(c-V[h],axis=1)/dist,0,1)
    A=1-hit/ray; o=[];i=0
    for q in p.pieces:
        if q['mode']!='verre': o.append(A[i:i+len(q['V'])]);i+=len(q['V'])
    return o
def delave(im,f=.55,s=28):
    """retire l'ombrage large peint dans la planche"""
    m=(im[...,3]>0).astype(np.float32); lab=cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2LAB).astype(np.float32); L=lab[...,0]; g=lambda x,q:cv2.GaussianBlur(x,(0,0),q)
    b=g(L*m,s)/(g(m,s)+1e-3); B=g(L*m,s*4)/(g(m,s*4)+1e-3); lab[...,0]=np.clip(L+f*(B-b),0,255)*m
    return cv2.cvtColor(lab.astype('uint8'),cv2.COLOR_LAB2BGR).astype(np.float32)
def vues_hd(p):
    """planches agrandies x4 (Real-ESRGAN), recalées à 20 px/cm"""
    import os,ref; o={}
    for v in VUES:
        f=f'/home/claude/work/libre/hd/{p.nom}_{v}.png'
        if not os.path.exists(f): continue
        M=ref.MAT[p.nom][v] if hasattr(ref,'MAT') and p.nom in ref.MAT else (ref.views(p.nom),ref.MAT[p.nom][v])[1]
        A=np.array(M,float); A[:,:2]/=4; A*=2; o[v]=cv2.warpAffine(cv2.imread(f,-1)[...,:3],A,(2600,3700),flags=cv2.INTER_AREA).astype(np.float32)
    return o
def textures(p,n=4096,delav=.5):
    D=deplie(p,n); AO=ao_sommets(p)
    # visibilité depuis chaque vue
    allV,allF=joint([(q['V'],q['F']) for q in p.pieces if q['mode']!='verre' and not q.get('fantome')]); Z={}
    for v in VUES:
        u,w=p.pix(allV,v); a=AX[v]; Z[v]=zbuf(u,w,allV[:,a[2]]*a[4],allF.astype(np.int64),1300,1850)[0]
    src={};brut={}; HDV=vues_hd(p); HDC={}; print('vues HD',list(HDV))
    for v in VUES:
        im=p.im[v]; m=ndi.binary_erosion(im[...,3]>0,iterations=3); c=delave(im,delav); r_=im[...,:3].astype(np.float32)*(im[...,3:]>0); mb=m; 
        for f in getattr(p,'retouches',[]): r_,_=f(v,r_,mb)
        brut[v]=r_

        for f in getattr(p,'retouches',[]): c,m=f(v,c,m)
        src[v]=(c,m)
        if v in HDV:
            low=im[...,:3].astype(np.float32); up=lambda q:cv2.resize(q,(2600,3700),interpolation=cv2.INTER_LINEAR); fond=up(low); mm=up(m.astype(np.float32))[...,None]; h=HDV[v]*(mm>.5)+fond*(mm<=.5)
            HDC[v]=(np.clip(h+up(c-low),0,255),np.clip(h+up(brut[v]-low*(im[...,3:]>0)),0,255))
    col=np.zeros((n,n,3),np.float32);orm=np.zeros((n,n,3),np.float32);orm[...,0]=1;orm[...,1]=.8; emi=np.zeros((n,n),np.float32); ok=np.zeros((n,n),bool); H=np.zeros((n,n),np.float32); meshes=[]
    for (q,vm,F,uv),ao in zip(D,AO):
        I,B=uvraster(uv.astype(np.float64),F.astype(np.int64),n); ys,xs=np.nonzero(I>=0); t=F[I[ys,xs]]; b=B[ys,xs]; w=np.stack([1-b.sum(1),b[:,0],b[:,1]],1)
        g=lambda A:np.einsum('ij,ijk->ik',w,A[vm][t]); X=g(q['V']); Nn=normales(q['V'],q['F']); N=g(Nn); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; a=g(ao[:,None])[:,0]; k=len(X)
        if q['mode']=='couleur':
            C=np.tile(np.array(q['couleur'][::-1],np.float32),(k,1)); 
        elif q['mode']=='sommets': C=g(q['C'][:,::-1])
        elif q['mode']=='patch': # patch=(vue, repère : fonction UV->cm), T : coordonnées par sommet
            uvp=g(q['T']); v=q['vue']; x=uvp[:,0]*AX[v][3]*10+650; y=1850-uvp[:,1]*10; C=np.stack([ndi.map_coordinates((HDC[v][0] if v in HDC else src[v][0])[...,j],[y*(2 if v in HDC else 1),x*(2 if v in HDC else 1)],order=1,mode='nearest') for j in range(3)],1)
        else:
            C=np.zeros((k,3));S=np.zeros(k); vs=q.get('vues',VUES); pw=q.get('pw',4)
            for v in vs:
                nd=N@np.array(DIR[v],float); f=np.maximum(0,nd-.12)**pw; u,y=p.pix(X,v); d=X[:,AX[v][2]]*AX[v][4]; xi=np.clip(np.round(u),0,1299).astype(int); yi=np.clip(np.round(y),0,1849).astype(int)
                f=f*((d>Z[v][yi,xi]-q.get('tol',1.))|((X[:,1]<q.get('sansZ',-1))&v.startswith('Vers')))*src[v][1][yi,xi]*(1.6 if v=='Face' else 1)
                if q.get('hors') : f=f*(~q['hors'](v,X))
                z=f>1e-5
                for j in range(3): C[z,j]+=f[z]*ndi.map_coordinates((HDC[v][1 if q.get('brut') else 0] if v in HDC else brut[v] if q.get('brut') else src[v][0])[...,j],[y[z]*(2 if v in HDC else 1),u[z]*(2 if v in HDC else 1)],order=1,mode='nearest')
                S+=f
            z=S>1e-4; C[z]/=S[z][:,None]
            if (~z).any() and z.any():
                r=np.random.default_rng(0).permutation(np.nonzero(z)[0])[:60000]; dd,ii=cKDTree(np.hstack([X[r],N[r]*2])).query(np.hstack([X[~z],N[~z]*2]),k=6); wz=1/(dd+.2)**2; C[~z]=np.einsum('ij,ijk->ik',wz/wz.sum(1)[:,None],C[r][ii])
        if 'teinte' in q: C=q['teinte'](C,X,N,g)
        col[ys,xs]=C; ok[ys,xs]=True
        L=C@np.array([.114,.587,.299]); sat=(C.max(1)-C.min(1))/(C.max(1)+1)
        orm[ys,xs,0]=np.clip(a,0,1)**1.2; orm[ys,xs,1]=q.get('rug',.8)+np.clip((110-L)/255,-.2,.2)*q.get('vrug',.3); orm[ys,xs,2]=q.get('met',0)
        if 'emi' in q: emi[ys,xs]=q['emi'](C,X) if callable(q['emi']) else q['emi']
        h=np.zeros((n,n),np.float32); h[ys,xs]=q.get('bosse',1.); H=np.maximum(H,h)
        if 'grain' in q:
            pass
        meshes.append(dict(nom=q['nom'],V=q['V'][vm],N=Nn[vm],F=F,W=q['W'][vm],uv=uv,ao=ao[vm]))
    # débord des bords d'îlots
    _,(iy,ix)=ndi.distance_transform_edt(~ok,return_indices=True); col=col[iy,ix];orm=orm[iy,ix];emi=emi[iy,ix]*ok;Hb=H[iy,ix]
    # relief : hautes fréquences de la peinture -> normales (espace UV)
    L=(col@np.array([.114,.587,.299],np.float32)); 
    h=(cv2.GaussianBlur(L,(0,0),1.1)-cv2.GaussianBlur(L,(0,0),9))/255*Hb; h=np.clip(h,-.18,.14); gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3); k=3.2
    nn=np.dstack([-gx*k,gy*k*-1*-1,np.ones_like(h)]); nn/=np.linalg.norm(nn,axis=2)[...,None]
    nor=((nn*.5+.5)*255)
    return meshes,np.clip(col,0,255).astype('uint8'),np.clip(orm*255,0,255).astype('uint8'),nor[...,::-1].astype('uint8'),(np.clip(emi,0,1)[...,None]*col).astype('uint8')
