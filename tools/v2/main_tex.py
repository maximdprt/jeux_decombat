import pickle,numpy as np,cv2,xatlas,sys,os
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from atelier import normales,tri,lofte,tube,mir,courbe,joint
from raster import uvraster
D=pickle.load(open('main.pkl','rb')); X,F,W,JH,LA=D['X'],tri(D['F']),D['W'],D['JH'],D['LA']; NB=W.shape[1]
rng=np.random.default_rng(4); G=rng.random((64,64,64)).astype(np.float32)
def bruit(P,e,o=3):
    r=0;a=1;t=0
    for i in range(o): r=r+a*ndi.map_coordinates(G,(P/e*(2**i)%64).T,order=1,mode='grid-wrap');t+=a;a*=.5
    return r/t
P=[];avant=np.zeros(NB);avant[0]=1
def piece(nom,V,F,W=None,uv=1.): P.append(dict(nom=nom,V=V,F=tri(F),W=np.tile(avant,(len(V),1)) if W is None else W,uv=uv))
piece('peau',X,F,W,2.5)
def manchon(z0,z1,r0,r1,n,m=64,sx=1.,sy=1.,dy0=0.,dy1=0.,pli=.0,k=7,rentre=.4,phase=0,seed=0):
    a=np.arange(m)/m*2*np.pi; L=[]; ts=np.r_[np.linspace(0,1,n)]
    prof=[(0,-rentre*.01*6),(0,-rentre*.01*1.)]
    for q,dr in prof[:1]: L.append(np.stack([np.cos(a)*(r0+dr*.5)*sx,np.sin(a)*(r0+dr*.5)*sy+dy0,np.full(m,z0+.02)],1))
    for i,t in enumerate(ts):
        r=r0+(r1-r0)*t+.0022*np.sin(np.pi*min(1,t*18))*(t<.06); w=1+pli*np.sin(a*k+t*5+phase)*np.sin(np.pi*np.clip(t*1.2+.1,0,1))+pli*.6*np.sin(a*3-t*11+phase)+pli*.5*np.sin(t*26+a*2+phase)
        L.append(np.stack([np.cos(a)*r*w*sx,np.sin(a)*r*w*sy+dy0+(dy1-dy0)*t,np.full(m,z0+(z1-z0)*t)],1))
    V,F=lofte(np.array(L)); N=normales(V,F); 
    if (N[m*4]@(V[m*4]*[1,1,0]))<0: F=F[:,::-1]
    return V,F
# poignet serré, revers rose, grande manche
V,Fq=manchon(.052,.20,.0385,.047,26,72,1.,.92,0,-.004,.016,9); piece('manchette',V,Fq,uv=1.)
V,Fq=manchon(.115,.30,.056,.066,30,80,1.,.95,-.002,-.01,.03,7,phase=1.3); piece('revers',V,Fq)
V,Fq=manchon(.185,.52,.098,.122,48,110,.92,1.12,-.028,-.03,.055,6,phase=.4); piece('manche',V,Fq,uv=.8)
for z,r,sx,sy,dy,e in((.052,.0395,1,.92,0,.0022),(.115,.0572,1,.95,-.002,.0026),(.185,.0995,.92,1.12,-.028,.0036)):
    a=np.linspace(0,2*np.pi,90); V,Fq=tube(np.stack([np.cos(a)*r*sx,np.sin(a)*r*sy+dy,np.full(90,z)],1),e,8,False); piece('ourlet',V,Fq,uv=.8)
def textures(n=2048,hd=True):
    at=xatlas.Atlas(); 
    for p in P: at.add_mesh((p['V']*p['uv']*100).astype(np.float32),p['F'].astype(np.uint32))
    co=xatlas.ChartOptions();co.max_iterations=2;po=xatlas.PackOptions();po.resolution=n;po.padding=6; at.generate(co,po)
    col=np.zeros((n,n,3),np.float32);rug=np.full((n,n),.8,np.float32);H=np.zeros((n,n),np.float32);met=np.zeros((n,n),np.float32);ok=np.zeros((n,n),bool);out=[]; ech=np.full((n,n),1.,np.float32); ao=np.ones((n,n),np.float32)
    h_=lambda v:'/home/claude/work/libre/hd/Lumen_%s.png'%v
    import ref; vu=ref.views('Lumen'); PX=10
    src={}
    for v in('Face','Dos'):
        im=vu[v]; m=ndi.binary_erosion(im[...,3]>0,iterations=2); _,(iy,ix)=ndi.distance_transform_edt(~m,return_indices=True); src[v]=im[iy,ix][...,:3].astype(np.float32)
        if hd and os.path.exists(h_(v)):
            big=cv2.imread(h_(v),-1); lo=cv2.imread(f'/home/claude/work/cut/Lumen_{v}.png',-1); src[v]=ref_hd(v,big,lo)
    for i,p in enumerate(P):
        vm,Fi,uv=at[i]; vm=vm.astype(int);Fi=Fi.astype(int); I,B=uvraster(uv.astype(np.float64),Fi.astype(np.int64),n); ys,xs=np.nonzero(I>=0); t=Fi[I[ys,xs]]; b=B[ys,xs]; w=np.stack([1-b.sum(1),b[:,0],b[:,1]],1); g=lambda A:np.einsum('ij,ijk->ik',w,A[vm][t]); N0=normales(p['V'],p['F']); Y=g(p['V']); N=g(N0); N/=np.linalg.norm(N,axis=1)[:,None]
        # taille d'un texel en m
        T0=vm[Fi]; A3=np.linalg.norm(np.cross(p['V'][T0[:,1]]-p['V'][T0[:,0]],p['V'][T0[:,2]]-p['V'][T0[:,0]]),axis=1).sum(); e1=uv[Fi[:,1]]-uv[Fi[:,0]];e2=uv[Fi[:,2]]-uv[Fi[:,0]]; A2=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()*n*n; te=np.sqrt(A3/A2)
        if p['nom']=='peau': C,h,r=peau(Y,N)
        else: C,h,r=tissu(p['nom'],Y,N,src)
        col[ys,xs]=C;H[ys,xs]=h;rug[ys,xs]=r;ok[ys,xs]=True;ech[ys,xs]=te; out.append(dict(nom=p['nom'],V=p['V'][vm],N=N0[vm],F=Fi,W=p['W'][vm],uv=uv)); print(p['nom'],'texel mm',round(te*1000,3))
    _,(iy,ix)=ndi.distance_transform_edt(~ok,return_indices=True); col=col[iy,ix];rug=rug[iy,ix];H=H[iy,ix];ech=ech[iy,ix]
    gx=np.gradient(H,axis=1)/ech;gy=np.gradient(H,axis=0)/ech; nn=np.dstack([-gx,gy,np.ones_like(H)]); nn/=np.linalg.norm(nn,axis=2)[...,None]
    cav=np.clip(1+ (H-cv2.GaussianBlur(H,(0,0),6))/ech*.35,.55,1.12); col=col*cav[...,None]
    orm=np.dstack([np.clip(cav,0,1),rug,met])
    return out,np.clip(col,0,255).astype('uint8'),(np.clip(orm,0,1)*255).astype('uint8'),((nn*.5+.5)*255)[...,::-1].astype('uint8')
def ref_hd(v,big,lo):
    m=(lo[...,3]>110); ys,xs=np.nonzero(m); y0,y1=ys.min(),ys.max(); s=1800/(y1-y0)*2; import ref as R_
    a=R_.views('Lumen'); # même recalage, à 20 px/cm
    if v=='Face': c=.5*lo.shape[1]
    else:
        r=ys<y0+.075*(y1-y0); c=(xs[r].min()+xs[r].max())/2; f=cv2.imread('/home/claude/work/cut/Lumen_Face.png',-1)[...,3]>110; Y_,X_=np.nonzero(f); q=Y_<Y_.min()+.075*(Y_.max()-Y_.min()); hx=((X_[q].min()+X_[q].max())/2-.5*f.shape[1])*1800/(Y_.max()-Y_.min()); c+=hx/(s/2)
    M=np.float32([[s/4,0,1300-c*s],[0,s/4,3700-y1*s]]); return cv2.warpAffine(big[...,:3],M,(2600,3700),flags=cv2.INTER_AREA if s<4 else cv2.INTER_CUBIC).astype(np.float32)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def peau(Y,N):
    pal=sm(-.05,.65,-N[:,0]); gr=bruit(Y,.012); fi=bruit(Y+3,.0028,3)
    dos=np.array([96,60,43.]);pau=np.array([158,112,90.]); 
    pl=pal*(.55+.45*sm(.02,-.03,Y[:,2])); C=dos*(1-pl)[:,None]+pau*pl[:,None]; C*=(.86+.28*gr)[:,None]*(.93+.14*fi)[:,None]
    h=np.zeros(len(Y)); h+=(fi-.5)*.00018
    # grain de peau : cellules de 0,7 mm + pores
    lo,hi=Y.min(0),Y.max(0); vol=np.prod(hi-lo); 
    for t,a in((.0011,.00006),(.0023,.00008)):
        k=int(min(3.0e6,vol/t**3)); q=lo+rng.random((k,3))*(hi-lo); 
        if k<3e6 or True: q=q[cKDTree(Y[::97]).query(q,distance_upper_bound=.004)[0]<.004]
        d,_=cKDTree(q).query(Y,k=2); c=np.clip((d[:,1]-d[:,0])/t*2.2,0,1); h+=a*(c-1); C*=(.965+.035*c)[:,None]
    r=.52+.12*(fi-.5)-.05*pal
    # articulations : plis et teinte
    bones=[(b,JH[b]) for b in JH]
    for b,(a0,a1) in bones:
        d=(a1-a0);l=np.linalg.norm(d);d/=l; v=Y-a0; s_=v@d; pr=v-s_[:,None]*d; rad=np.linalg.norm(pr,axis=1); near=np.exp(-(np.maximum(0,rad-.011)/.004)**2); first=b.endswith('01'); wav=(bruit(Y+7,.006,2)-.5)*.0032
        on=near*(np.abs(s_)<.02); dorsal=sm(-.1,.5,N[:,0]) if not b.startswith('thumb') else sm(-.2,.4,N[:,0]+N[:,1]*.4)
        dk=np.exp(-(s_/.0085)**2)*on; C*=(1-(.20 if not first else .16)*dk*dorsal)[:,None]
        for o in(-.0058,-.0034,-.0012,.0010,.0033,.0056):
            h-=.00034*np.exp(-((s_-o+wav)/.00042)**2)*on*dorsal*(1 if not first else .35)*np.exp(-(o/.006)**2)
        for o in(-.0011,.0011): h-=.0006*np.exp(-((s_-o+wav*.5)/.0006)**2)*on*pal*(0 if first else 1); 
        C*=(1-.18*np.exp(-((s_+wav*.5)/.0016)**2)*on*pal*(0 if first else 1))[:,None]
        if b.endswith('03'): # ongle
            up=np.array([1.,0,0]) if not b.startswith('thumb') else np.array([.80,.55,.2]); up=up-d*(up@d);up/=np.linalg.norm(up); la=np.cross(d,up); u=(s_/l-.70)/.27; w=(pr@la)/(.0068 if not b.startswith('thumb') else .0088); e=(np.abs(w)**2.6+np.abs(u)**2.6)**(1/2.6); m=sm(1.04,.93,e)*sm(.35,.6,N@up)*(rad<.017)
            pc=np.array([150,103,88.])*(1-.0*u)[:,None]; lun=sm(-.45,-.75,u)[:,None]*np.array([16,14,13]); bl=sm(.74,.86,u)[:,None]*np.array([40,42,38]); C=C*(1-m)[:,None]+(pc+lun+bl)*m[:,None]; h=h*(1-m)+.00012*m; h-=.00035*np.exp(-((e-1.02)/.05)**2)*(rad<.017)*sm(.2,.5,N@up); r=r*(1-m)+.26*m
    # tendons et veines du dos de la main
    dors=sm(.2,.8,N[:,0])*sm(-.10,-.07,Y[:,2])*sm(.02,-.02,Y[:,2])
    for b in('index','middle','ring','pinky'):
        a1=JH[b+'_01'][0]; a0=np.array([.012,a1[1]*.35,-.01]); d=a1-a0; t=np.clip(((Y-a0)@d)/(d@d),0,1); q=np.linalg.norm((Y-a0-t[:,None]*d)[:,1:],axis=1); h+=.0006*np.exp(-(q/.0032)**2)*sm(.25,.6,N[:,0])*np.sin(np.pi*np.clip(t,0,1))**.5
    for pts in([(-.004,.02),(-.03,.008),(-.055,.016),(-.085,.012)],[(-.03,.008),(-.05,-.006),(-.08,-.012)],[(.01,-.012),(-.02,-.018),(-.06,-.02)]):
        L=np.array(pts); 
        for a,b_ in zip(L[:-1],L[1:]):
            d=b_-a; v=np.stack([Y[:,2],Y[:,1]],1)-a; t=np.clip((v@d)/(d@d),0,1); v=v+((bruit(np.column_stack([Y[:,2],Y[:,1],Y[:,2]*0+1]),.022,2)-.5)*.011)[:,None]; t=np.clip((v@d)/(d@d),0,1); q=np.linalg.norm(v-t[:,None]*d,axis=1); k=np.exp(-(q/.0021)**2)*sm(.4,.8,N[:,0]); h=np.maximum(h,h*0+.00024*k+h*(1-k*.4)); 
    # lignes de la main
    for pts in([(-.028,.034),(-.045,.012),(-.03,-.01),(-.008,-.012)],[(-.052,.03),(-.062,.0),(-.052,-.028)],[(-.078,.026),(-.07,-.005),(-.072,-.032)]):
        c=courbe([(a,b,0) for a,b in pts],500)[:,:2]; q=cKDTree(c).query(np.stack([Y[:,2],Y[:,1]],1))[0]; k=np.exp(-(q/.0009)**2)*sm(.35,.7,-N[:,0]); h-=.0007*k; C*=(1-.2*k)[:,None]
    return C[:,::-1],h,np.clip(r,.2,.8)
def tissu(nom,Y,N,src):
    a=np.arctan2(Y[:,1],Y[:,0]); z=Y[:,2]; fi=bruit(Y,.01); fr=bruit(Y,.03); rr=np.hypot(Y[:,0],Y[:,1])
    s1=a*.05; tr=np.sin(s1/.0011*2*np.pi)*np.sin(z/.0011*2*np.pi) # trame
    h=tr*.00004+(fr-.5)*.0011; ab=np.abs
    if nom=='ourlet': return np.tile(np.array([192,198,232.]),(len(Y),1))*(.93+.14*fi)[:,None],h,.7
    if nom=='manchette':
        C=np.tile(np.array([196,210,226.]),(len(Y),1))*(.90+.2*fr)[:,None]; 
        for z0 in(.058,.0612): C*=(1-.18*np.exp(-((z-z0)/.0004)**2)*(np.sin(s1/.0024*2*np.pi)>-.3))[:,None]; h-=.0004*np.exp(-((z-z0)/.0005)**2)
        h+=.0011*np.exp(-((((a+.5)*.045)%.045-.022)/.0011)**2); return C,h,.62
    g=src['Dos'] if nom=='revers' else src['Face']; S=g.shape[1]/1300*10; x0=g.shape[1]/2; yb=g.shape[0]
    if nom=='revers': xx=-1.3+(mir(a*5.,5.)-2.5)*.9; yy=53+mir(z*100,13); sx=-1
    else: # manche brodée : flanc visible = manche de la planche
        t=(z-.185)/.335; u=mir((a-.4)/np.pi+.5,1.); xx=15.5+u*13.5; yy=109+t*22; sx=1
        yy=np.maximum(yy,108+0*yy)
    C=np.stack([ndi.map_coordinates(g[...,j],[yb-yy*S,x0+sx*xx*S],order=1,mode='nearest') for j in range(3)],1); L=C@np.array([.114,.587,.299]); h+=np.clip((L-150)/255,-.4,.3)*.0016
    if nom=='revers': C=C*np.array([.98,.93,.98])
    return C,h,.8
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 2048; out,c,o,nn=textures(n); pickle.dump(dict(m=out,JH=JH,LA=LA,os=D['os'],tex=(c,o,nn)),open('main_tex.pkl','wb')); cv2.imwrite('/tmp/v/mc.png',cv2.resize(c,(1000,1000),interpolation=3))
