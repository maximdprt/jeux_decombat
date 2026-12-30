# Gants, manches et manchettes au style REYN, peints d'après la position réelle de chaque point du bras
import cv2,numpy as np,json
N=2048;L='/tmp/lib/obj/t_3b321da3_';Z=np.load('/tmp/w/bras.npz');OS=json.load(open('/tmp/w/bras_os.json'))
rd=lambda i:cv2.resize(cv2.imread(L+f'{i}.png'),(N,N),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
o=rd(1);n=rd(2)*2-1;AO=cv2.GaussianBlur(o[...,2],(0,0),1.5)
def raster(c):
    uv=Z[c+'_uv'];F=Z[c+'_f'];P=Z[c+'_p'];NN=Z[c+'_n'];W=Z[c+'_w'];s=1 if c=='G' else -1;nm=[b[0] for b in OS[c]]
    dis=sum(W[:,nm.index(f+k)] for f in('index','majeur','annulaire','auriculaire') for k in('2','3') if f+k in nm)+W[:,nm.index('pouce2')];attr=np.concatenate([P*[s,1,1],NN*[s,1,1],dis[:,None]],1).astype(np.float32);O=np.zeros((N,N,7),np.float32);M=np.zeros((N,N),bool);px=np.stack([uv[:,0]*N,(1-uv[:,1])*N],1)
    for t in F:
        a,b,d=px[t];x0,y0=np.floor(np.minimum(np.minimum(a,b),d)-1).astype(int);x1,y1=np.ceil(np.maximum(np.maximum(a,b),d)+1).astype(int);x0=max(x0,0);y0=max(y0,0);x1=min(x1,N);y1=min(y1,N)
        if x1<=x0 or y1<=y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5);D=(b[1]-d[1])*(a[0]-d[0])+(d[0]-b[0])*(a[1]-d[1])
        if abs(D)<1e-9:continue
        u=((b[1]-d[1])*(X-d[0])+(d[0]-b[0])*(Y-d[1]))/D;v=((d[1]-a[1])*(X-d[0])+(a[0]-d[0])*(Y-d[1]))/D;w=1-u-v;e=.8/np.sqrt(abs(D));k=(u>-e)&(v>-e)&(w>-e);q=(u[...,None]*attr[t[0]]+v[...,None]*attr[t[1]]+w[...,None]*attr[t[2]]);O[y0:y1,x0:x1][k]=q[k];M[y0:y1,x0:x1]|=k
    return O,M
G,M=raster('G');D,MD=raster('D');sm=M&MD;print('atlas commun aux deux bras',np.abs(G-D)[sm][:,:3].max(1).mean().round(4),'occupé',M.mean().round(3));A=np.where(M[...,None],G,D);MM=M|MD
from scipy import ndimage as nd
i=nd.distance_transform_edt(~MM,return_distances=False,return_indices=True);A=A[i[0],i[1]]
x,y,z,nx,ny,nz,dis=[A[...,k] for k in range(7)]
S=lambda v,a,b:np.clip((v-a)/(b-a),0,1)
def lin(h):v=np.array([int(h[k:k+2],16)/255 for k in(1,3,5)]);return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4).astype(np.float32)
rng=np.random.default_rng(3);br=lambda s:cv2.resize(rng.normal(size=(N//s,N//s)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)
# dos de la main : panneau à pans coupés
def poly(P,sd):                                                        # distance signée dans le plan x,z (cm)
    m=np.full(x.shape,-9.,np.float32);c=np.mean(P,0)
    for a,b in zip(P,P[1:]+P[:1]):
        a,b=np.array(a),np.array(b);e=b-a;nn=np.array([e[1],-e[0]])/np.hypot(*e)
        if (c-a)@nn>0:nn=-nn
        m=np.maximum(m,(x*100-a[0])*nn[0]+(z*100-a[1])*nn[1])
    return m
PAN=poly([(-2.6,-1.6),(1.7,-1.2),(2.7,-3.0),(2.3,-7.6),(-.2,-9.0),(-3.4,-7.4),(-3.6,-3.6)],0);dos=S(ny,.15,.35)
# manche : distance le long de l'avant-bras, angle autour
ax=np.array([.0248,.0092,.2218]);ax/=np.linalg.norm(ax);t=(x*ax[0]+y*ax[1]+z*ax[2])*100;cx,cy=x-t/100*ax[0],y-t/100*ax[1];ang=np.degrees(np.arctan2(cx,cy))    # 0 : dessus
n2=np.dstack([cv2.GaussianBlur(n[...,k],(0,0),2.2) for k in range(3)]);pli=np.clip(n2[...,1]*.5+n2[...,2]*.25,-.4,.4)
def peindre(nom,gant,pan,bande,m1,m2,doigts):
    g,p,b,a1,a2=[lin(h) for h in(gant,pan,bande,m1,m2)];C=np.empty((N,N,3),np.float32);C[:]=g;R=np.full((N,N),.62,np.float32)
    def met(k,c,r=None):
        nonlocal C,R;k=k[...,None];C=C*(1-k)+np.asarray(c)*k
        if r is not None:R=R*(1-k[...,0])+r*k[...,0]
    met(S(-ny,.2,.6)*S(z,.0,-.01),g*.62,.8)                                                  # paume plus sombre
    met(dos*S(-PAN,-.32,-.26),b,.55);met(dos*S(-PAN,.0,.05),p,.48);met(dos*S(-PAN,.12,.2)*S(PAN,-.36,-.28)*0,p*1.4)
    for f0,f1 in((-10.6,-11.6),):met(S(ny,.2,.45)*S(z*100,f0,f0-.15)*S(z*100,f1-.15,f1)*(1-S(dis,.05,.2)),g*1.9,.5)   # renforts des phalanges
    if doigts:
        k=S(dis,.40,.46);met(S(dis,.24,.29)*(1-k),b*.8,.7);pe=lin('#D9966F');met(k,pe,.55);met(k*S(dis,.40,.46)*S(.60-dis,0,.12),pe*.72)                       # bouts de doigts nus
        met(k*S(-ny,.1,.7),lin('#E2A584'),.55)
    # manche
    s=S(t,6.0,6.1);met(s,a1,.82);q=((np.abs(ang)<62)|(np.abs(ang)>118)).astype(np.float32);q=cv2.GaussianBlur(q,(0,0),1.2);met(s*q*S(t,9.6,9.7)*(1-S(t,19.6,19.7)),a2,.78)
    for t0,t1 in((8.6,9.7),(19.6,20.9),(27.5,28.6)):met(S(t,t0,t0+.08)*(1-S(t,t1,t1+.08)),b,.66)
    for a0 in(62,-62,118,-118):met(s*S(t,9.6,9.7)*(1-S(t,19.6,19.7))*S(3.2-np.abs(ang-a0),0,.5),b,.66)
    met(S(t,21.5,21.6)*(1-S(t,26.6,26.7))*S(38-np.abs(ang-70),0,1),a2,.78)
    om=(.40+.60*AO**1.25);C=C*om[...,None]*np.array([.98,1,1.03])*(1+pli[...,None]*.55)*(1+.02*br(64)+.012*br(16))[...,None];C=np.clip(C,0,1);c=np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-7)**(1/2.4)-.055)
    # manchette : bande réservée en bas à droite de l'atlas
    return c,R
occ=cv2.dilate(MM.astype(np.uint8),np.ones((9,9)));best=None
I=cv2.integral(occ)
for h_ in(260,200,150,110,80):
    w_=h_*4;s=I[h_:,w_:]-I[:-h_,w_:]-I[h_:,:-w_]+I[:-h_,:-w_];k=np.argwhere(s==0)
    if len(k):best=(int(k[0][0]),int(k[0][1]),h_,w_);break
print('zone libre',best);Y0,X0,H,Wd=best
def manchette(c,R,corps,barres,lis):
    im=np.empty((H,Wd,3),np.float32);sr=lambda h:np.array([int(h[k:k+2],16)/255 for k in(1,3,5)],np.float32);im[:]=sr(corps);v=np.arange(H)/H;im[(v<.10)|(v>.90)]=np.clip(sr(corps)*1.5,0,1);im[((v>.13)&(v<.17))|((v>.83)&(v<.87))]=sr(corps)*.6
    big=cv2.resize(im,(Wd*3,H*3),interpolation=cv2.INTER_NEAREST);cxx=Wd*3*.5
    for ce,e in[(c_,e_) for c_ in(0,.5,1) for e_ in(-1,1)]:
        u=Wd*3*ce+e*H*3*.21;h2=H*3*.25;w2=H*3*.095;s=H*3*.13;P=np.array([[u-w2-s,H*1.5+h2],[u+w2-s,H*1.5+h2],[u+w2+s,H*1.5-h2],[u-w2+s,H*1.5-h2]]);cv2.fillPoly(big,[P.astype(np.int32)],sr(barres).tolist(),cv2.LINE_AA)
    c[Y0:Y0+H,X0:X0+Wd]=cv2.resize(big,(Wd,H),interpolation=cv2.INTER_AREA);R[Y0:Y0+H,X0:X0+Wd]=.45
for nom,a in(('iris',('#2A2E3D','#2C6B76','#D8CBBB','#262B3A','#2A6A74',True)),('reyn',('#2A2E3D','#2342D2','#F3F1E9','#262B3A','#2342D2',False)),('rivet',('#2B2C36','#7A2E36','#FF7A1A','#2A2A34','#6E2B33',True)),('nacre',('#3A3336','#E8DFDA','#FFB02E','#D9D0CE','#F0A52A',False)),('mue',('#2A2730','#D8332B','#F3F1E9','#2A2730','#D8332B',False)),('lumen',('#3A2A30','#E86A72','#F3F1E9','#E6DCD4','#D9486A',False)),('prisme',('#26283A','#2C3FC4','#7FE3FF','#2A36B0','#3FA6F0',False)),('sirocco',('#2B2A30','#F08A1C','#F3E9D8','#D8C7AC','#F08A1C',True)),('sonar',('#28243A','#8A3FE0','#D9B8FF','#2A2638','#7A34CC',True)),('sourdine',('#D9DADF','#8FB3BA','#FFFFFF','#E4E2E6','#7FA0A8',False)),('trame',('#2A2C30','#6E9A2A','#C8E23A','#2A2B30','#7FA52E',True))):
    c,R=peindre(nom,*a);manchette(c,R,'#2C3142','#F3F1E9' if nom in('iris','reyn') else a[2],a[2]);cv2.imwrite(f'/tmp/w/bras_{nom}_c.png',(np.clip(c,0,1)[...,::-1]*255).round().astype(np.uint8));cv2.imwrite(f'/tmp/w/bras_{nom}_r.png',cv2.merge([np.zeros((N,N),np.uint8),(R*255).astype(np.uint8),(AO*255).clip(0,255).astype(np.uint8)]))
q=n2.copy();q[...,1:]*=.75;peau=S(dis,.3,.4)[...,None];q[...,1:]*=1-.8*peau;q[Y0-6:Y0+H+6,X0-6:X0+Wd+6]=[1,0,0];q/=np.linalg.norm(q,axis=-1,keepdims=True)+1e-6;cv2.imwrite('/tmp/w/bras_da_n.png',((q*.5+.5)*255).clip(0,255).astype(np.uint8))
# géométrie de la manchette, rigide sur le poignet
out={}
for c in 'GD':
    P=Z[c+'_p'];s=1 if c=='G' else -1;Q=P*[s,1,1];k=16;V=[];U=[];NNs=[];F=[]
    pr=[(.024,-.012),(.022,.0010),(.026,.0050),(.033,.0060),(.060,.0060),(.067,.0050),(.071,.0008),(.069,-.014)]
    ce=[];ra=[]
    for zz,_ in pr:
        b=Q[(np.abs(Q[:,2]-zz)<.010)];m=(b[:,:2].min(0)+b[:,:2].max(0))/2;ce.append(m);A_=np.arctan2(b[:,0]-m[0],b[:,1]-m[1]);r_=np.hypot(b[:,0]-m[0],b[:,1]-m[1]);ra.append([max([r_[j] for j in range(len(b)) if abs((A_[j]-(2*np.pi*i/k-np.pi)+np.pi)%(2*np.pi)-np.pi)<.32] or [np.median(r_)]) for i in range(k)])
    
    b=Q[(Q[:,2]>.026)&(Q[:,2]<.062)];cm=(b[:,:2].min(0)+b[:,:2].max(0))/2;A_=np.arctan2(b[:,0]-cm[0],b[:,1]-cm[1]);r_=np.hypot(b[:,0]-cm[0],b[:,1]-cm[1]);r1=np.array([np.percentile([r_[j] for j in range(len(b)) if abs((A_[j]-(2*np.pi*i/k-np.pi)+np.pi)%(2*np.pi)-np.pi)<.40],85) for i in range(k)]);r1=(r1+np.roll(r1,1)+np.roll(r1,-1))/3;print(c,'rayon du poignet',r1.round(3));ra=np.repeat(r1[None],len(pr),0)
    pt=np.array([[[cm[0]+(ra[j][i%k]+e)*np.sin(2*np.pi*i/k-np.pi),cm[1]+(ra[j][i%k]+e)*np.cos(2*np.pi*i/k-np.pi),zz] for i in range(k+1)] for j,(zz,e) in enumerate(pr)])
    for j in range(len(pr)-1):
        for i in range(k):
            a=[pt[j][i],pt[j][i+1],pt[j+1][i+1],pt[j+1][i]];nn=np.cross(a[1]-a[0],a[3]-a[0]);mi=np.mean(a,0)-[cm[0],cm[1],0];nn=nn/np.linalg.norm(nn);fl=nn[0]*mi[0]+nn[1]*mi[1]<0;nn=-nn if fl else nn;b=len(V)
            for q_,(ii,jj) in zip(a,((i,j),(i+1,j),(i+1,j+1),(i,j+1))):
                V.append(q_*[s,1,1]);NNs.append(nn*[s,1,1]);u=ii/k;u=(1-u) if c=='D' else u;v=np.clip((pr[jj][0]-.022)/.049,0,1);U.append(((X0+4+u*(Wd-8))/N,1-(Y0+3+v*(H-6))/N))
            f=[(b,b+1,b+2),(b,b+2,b+3)];F+=[t if (fl==(s<0)) else t[::-1] for t in f]
    V=np.array(V,np.float32);n0=len(P);w=np.zeros((len(V),Z[c+'_w'].shape[1]),np.float32);b_=(Q[:,2]>.030)&(Q[:,2]<.066);w[:]=Z[c+'_w'][b_].mean(0);print('poids manchette',w[0].round(2))
    # orientation : on vérifie chaque face contre sa normale
    F=np.array(F);NNs=np.array(NNs);g=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);r=(g*NNs[F[:,0]]).sum(1)<0;F[r]=F[r][:,::-1]
    out|={c+'_p':np.vstack([P,V]).astype(np.float32),c+'_n':np.vstack([Z[c+'_n'],NNs]).astype(np.float32),c+'_uv':np.vstack([Z[c+'_uv'],U]),c+'_w':np.vstack([Z[c+'_w'],w]).astype(np.float32),c+'_f':np.vstack([Z[c+'_f'],F+n0])}
np.savez('/tmp/w/bras_da.npz',**out);cv2.imwrite('/tmp/v.jpg',cv2.resize(np.hstack([cv2.imread(f'/tmp/w/bras_{k}_c.png') for k in('iris','reyn')]),(1600,800),interpolation=cv2.INTER_AREA))
