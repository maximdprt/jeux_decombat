import sys,pickle
from atelier import *
rng=np.random.default_rng(3)
interp=lambda t:(lambda y:np.interp(y,[a for a,_ in t][::-1] if t[0][0]>t[-1][0] else [a for a,_ in t],[b for _,b in t][::-1] if t[0][0]>t[-1][0] else [b for _,b in t]))
G=forme(1,{'african':1},.8,.55)
P=dict(bassin=(-1.5,95,0),cou=(-1,154,-1.5),tete=(-1,167.6,1.2),brasG=(-19.5,146,-1),avantG=(-28,122.5,-3),mainG=(-29.5,98,2.5),brasD=(17.5,146,-1),avantD=(26,122.5,-3),mainD=(26.8,98,2.5),
 cuisseG=(-11.5,92,0),tibiaG=(-17.5,52,1.5),piedG=(-22,12,-3.5),cuisseD=(8.5,92,0),tibiaD=(12.5,52,1.5),piedD=(14.5,12,-3.5),dirmainG=(.16,-1,.22),dirmainD=(-.16,-1,.22),angpiedG=-.13,angpiedD=.13)
p=Perso('Lumen',G,P,dict(torse=1.0,cou=.92,tete=.9,teteP=.93,teteL=.96,bras=.95,main=1.04,jambe=.95,pied=1.))
# --- tête calée sur les repères du visage (couronne, yeux, nez, bouche, menton)
h=p.J['head'][0]; k=.9
ym=interp([(h[1]-14,h[1]-14.5),(h[1]-6*k,161.2),(h[1]-2.8*k,166.1),(h[1]-1.5*k,168.1),(h[1]+4*k,172.2),(h[1]+15*k,179.9)])
hw=WM[:,BN.index('head')]; p.V[:,1]=p.V[:,1]*(1-hw)+ym(p.V[:,1])*hw
# les profils et le dos ne sont pas inclinés comme la face : on redresse la lecture
yp=interp([(154,154),(161.2,158.8),(166.1,164.3),(168.1,166.5),(172.2,171.6),(180,180)])
def lire(X,v):
    a=AX[v]; x=X[:,a[0]].copy(); y=X[:,1].copy(); t=(y>156)&(np.abs(X[:,0]+1)<9.5)
    if v.startswith('Vers'): y=np.where(t,yp(y),y)
    if v=='Dos':
        x=x+np.interp(y,[45,80],[2.6,0]); 
    return x*a[3]*10+650,1850-y*10
p.pix=lire; V=p.V; w=lambda *n:sum(WM[:,BN.index(b)] for b in BN if any(b.startswith(x) for x in n)) if n else 0
Yv=V[:,1]
# --- 1. peau : tête + cou, mains + avant-bras, chevilles
tete=(w('head','neck')>.35)&(Yv>151)
b,F,W=p.corps(tete); F,b,W=subdiv(F,b,W); 
def visiere(v,c,m): # efface la visière peinte : la vraie est en 3D
    if v=='Face':
        x0,x1,y0,y1=568,714,102,152
    elif v=='Vers-gauche': x0,x1,y0,y1=524,668,114,164
    elif v=='Vers-droite': x0,x1,y0,y1=632,776,114,164
    else: return c,m
    M=np.zeros(c.shape[:2],'uint8'); M[y0:y1,x0:x1]=255; M[~m]=0
    q=cv2.inpaint(c.astype('uint8'),M,9,cv2.INPAINT_TELEA).astype(np.float32); r=np.random.default_rng(0).normal(0,2.5,M.shape)[...,None]; q[M>0]=cv2.GaussianBlur(q,(0,0),4)[M>0]+cv2.GaussianBlur(r.astype(np.float32),(0,0),1)[...,None][M>0] if r.ndim==3 else q[M>0]; return q,m
p.retouches=[visiere]; ANK={}
def peau(C,X,N,g):
    L=C@np.array([.114,.587,.299]); s_=C.max(1)-C.min(1); k=np.clip((L-105)/25,0,1)*np.clip((163.5-X[:,1])/1.,0,1); k=np.maximum(k,np.clip((159-X[:,1])/2,0,1)); return C*(1-k)[:,None]+np.array([40,56,92])*k[:,None]
p.ajoute('tete',b,F,W,uv=2.3,rug=.56,vrug=.5,bosse=.28,pw=9,brut=True,teinte=peau)
for s,c in(('_l','D'),('_r','G')):
    m=(w('hand'+s,'thumb_01'+s,'thumb_02'+s,'thumb_03'+s,*[f'{d}_0{i}{s}' for d in('index','middle','ring','pinky') for i in(1,2,3)])+WM[:,BN.index('lowerarm'+s)]>.5)&(Yv<104)
    b,F,W=p.corps(m); F,b,W=subdiv(F,b,W); p.ajoute('main'+c,b,F,W,uv=1.5,rug=.5,brut=True,vues=('Face','Vers-gauche') if c=='D' else ('Face','Vers-droite'),bosse=.7)
    m=(WM[:,BN.index('calf'+s)]+WM[:,BN.index('foot'+s)]>.5)&(Yv<30)&(Yv>8); b,F,W=p.corps(m); q_=np.clip((b[:,1]-9)/6,0,1)*.27; ct=b[(b[:,1]>19)&(b[:,1]<26)].mean(0); b[:,[0,2]]+=(ct[[0,2]]-b[:,[0,2]])*q_[:,None]; ANK[c]=ct; p.ajoute('cheville'+c,b,F,W,uv=.7,rug=.5,mode='couleur',couleur=(96,58,43))
for e,sg in(('helper-l-eye',1),('helper-r-eye',-1)):
    f=faces(e); u,i=np.unique(f,return_inverse=True); X=V[u]; ce=X.mean(0); d=X-ce; r=np.linalg.norm(d,axis=1).mean(); a=np.arccos(np.clip(d[:,2]/np.linalg.norm(d,axis=1),-1,1)); C=np.where((a<.2)[:,None],[8,6,5],np.where((a<.5)[:,None],[62,36,22],[205,196,188]))
    p.ajoute('oeil'+str(sg),X,i.reshape(f.shape),'head',mode='sommets',C=C.astype(float),rug=.12,uv=.8)
# --- 2. pantalon
m=(w('pelvis','thigh','calf','spine_01')>.6)&(Yv>23.5)&(Yv<104); b,F,W=p.corps(m); F,b,W=subdiv(F,b,W); b=lisse(b,F,14); 
b=p.ajuste(b,F,mx=5,mn=-1.5,base=1.2,sel=b[:,1]<68,vues=('Face','Vers-gauche','Vers-droite')); b=lisse(b,F,3); F,b,W=subdiv(F,b,W); b=lisse(b,F,2); b=p.relief(b,F,.55)
b_=b[:,1]<27.5
for c,sd in(('G',b[:,0]<-3),('D',b[:,0]>-3)): # resserré vers le poignet côtelé
    q=b_&sd; k=np.clip((27.5-b[q,1])/2.5,0,1); d=b[q][:,[0,2]]-ANK[c][[0,2]]; r=np.linalg.norm(d,axis=1); b[np.ix_(q,[0,2])]+=d*((5.0/r-1)*k)[:,None]
p.ajoute('pantalon',b,F,W,sansZ=46,teinte=lambda C,X,N,g:C*(1-np.clip((X[:,1]-66)/8,0,1))[:,None]+np.array([196,208,220.])*np.clip((X[:,1]-66)/8,0,1)[:,None],rug=.86,bosse=1.1)
for c in 'GD':
    a=np.linspace(0,2*np.pi,161)[:-1]; L=[]
    for t in np.linspace(0,1,12):
        r=4.75+.5*np.sin(np.pi*t)**.6-.9*(t<.01)+.13*np.sign(np.sin(a*40))*np.sin(np.pi*t)**.3; L.append(np.stack([ANK[c][0]+r*np.cos(a)*.98,np.full(160,20.9+5.3*t),ANK[c][2]+r*np.sin(a)*1.05],1))
    U,F=lofte(np.array(L)); F=F if normales(U,F)[800]@(U[800]-ANK[c])>0 else F[:,::-1]; p.ajoute('cote'+c,U,F,'calf'+('_l' if c=='D' else '_r'),mode='couleur',couleur=(226,210,198),rug=.9)
# --- 3. baskets
def basket(c,x0,z0,an):
    ca,sa=np.cos(an),np.sin(an); R=lambda q:np.stack([x0+q[...,0]*ca+(q[...,2]-z0)*sa,q[...,1],z0-q[...,0]*sa+(q[...,2]-z0)*ca],-1); pied='foot'+('_l' if c=='D' else '_r'); balle=BN.index('ball'+pied[-2:]); 
    def P_(V): W=np.zeros((len(V),len(BN))); t=np.clip((V[:,2]-8)/5,0,1); W[:,balle]=t; W[:,BN.index(pied)]=1-t; return W
    demi=interp([(-12.2,0.2),(-11.6,2.6),(-10,4.),(-6,4.9),(0,4.9),(5,5.4),(10,6.2),(14,6.1),(17.5,4.9),(20,2.9),(21.3,.2)]); haut=interp([(-12.3,5),(-11.2,9),(-10,14),(-9,17.5),(-6,17.2),(-3,16.8),(1,17.5),(3.5,18.6),(6,16.6),(9,12.8),(12,10.2),(15.5,8.4),(18.5,7.1),(20.5,5.6),(21.3,4.5)])
    zz=-4.4+16.8*np.sin(np.linspace(-np.pi/2,np.pi/2,58))+8.8*(np.linspace(0,1,58)); zz=np.interp(np.linspace(0,1,58),[0,1],[0,1]); zz=-12.1+33.2*(.5-.5*np.cos(np.pi*zz))
    a=np.linspace(0,np.pi,25); L=[]
    for z in zz:
        hh=haut(z); d=demi(z)*.93; e=.62 if z<4 else .8; cs=np.cos(a);sn=np.sin(a); wd=d*np.sign(cs)*np.abs(cs)**e; yy=3.2+(hh-3.2)*sn**(.75 if z>4 else .55); 
        pin=1-.38*np.clip((yy-7)/11,0,1)*(1 if z<6 else np.clip((10-z)/4,0,1)); L.append(np.stack([wd*pin,yy,np.full(25,z)],1))
    U,F=lofte(np.array(L),False); F=F[:,::-1]; U=R(U); U=p.relief(U,F,.3,(4,14)); p.ajoute('tige'+c,U,F,P_(U),sansZ=30,uv=1.3,rug=.72,bosse=1.3)
    # semelle : 3 niveaux bombés + crampons
    t=np.linspace(0,2*np.pi,96,endpoint=False); L=[]; cz=4.55;az=16.9
    zs=cz-az*np.cos(t); sg=np.sign(np.sin(t)); 
    for y,o in((1.1,-.2),(1.5,.35),(2.6,.55),(3.4,.35),(4.2,.75),(5.2,.7),(5.8,.2),(5.9,-.6)):
        yy=y+np.interp(zs,[-12,-6,2,10,21],[1.1,1.0,.2,-.2,.1])*(y>2); w_=demi(zs)+o; L.append(np.stack([sg*w_,yy,zs+np.sign(zs-cz)*o*np.clip(np.abs(zs-cz)/az,0,1)**6*1.],1))
    U,F=lofte(np.array(L)); U=R(U); p.ajoute('semelle'+c,U,F,P_(U),sansZ=30,uv=1.3,rug=.7)
    C=[]; 
    for i in range(len(t)//4):
        z=zs[i*4];x=sg[i*4]*(demi(z)+.25); n_=8; C.append(_boite((x*.86,.62,z),(1.7,1.25,1.55)))
    for z in np.arange(-9,19,2.4):
        for x in(-.45,.12,.5): C.append(_boite((x*demi(z),.6,z),(1.5,1.2,1.5)))
    base=[(np.stack([sg*(demi(zs)-.2),np.full(96,1.2),zs],1),)]
    U,F=joint(C); U=R(U); U[:,1]+=np.interp(U[:,2],[14,21],[0,1.1]); p.ajoute('crampons'+c,U,F,P_(U),mode='couleur',couleur=(38,34,36),rug=.9,uv=.5)
    # col rembourré, languette, lacets
    a=np.linspace(0,2*np.pi,40); r=np.stack([3.9*np.cos(a),17.2+np.where(np.sin(a)>0,1.1,.2)*np.abs(np.sin(a)),-3.6+5.4*np.sin(a)],1); U,F=tube(r,.85,10,False); U=R(U); p.ajoute('col'+c,U,F,P_(U),mode='couleur',couleur=(222,204,192),rug=.9)
    g=np.array([[[x*(1+.12*(1-k)),17.2+6.1*k-.25*x*x*.4,2.5+.4*np.sin(k*3)+ (1-k)*2.2-.12*x*x] for x in np.linspace(-2.3,2.3,9)] for k in np.linspace(-.3,1,12)]); U,F=lofte(g,False); U,F,_=epaisseur(U,F[:,::-1],np.zeros((len(U),1)),.7); U=R(U); p.ajoute('languette'+c,U,F,P_(U),rug=.8)
    q=[(-7.6,19.2,0),(-9.2,20.4,0),(-9.6,18.5,0),(-9.2,16.2,0)]; U,F=tube(courbe([(0,17,-8.8),(0,19.8,-9.3),(0,20.2,-10.3),(0,17.5,-10.6),(0,15.5,-10.2)],16),.45,8,sec=(1.6,.6)); U=R(U); p.ajoute('tirette'+c,U,F,P_(U),mode='couleur',couleur=(219,120,140))
    T=[]
    for i in range(6):
        z=4.2+i*1.55; y=haut(z)+.25; d=2.6-.1*i
        for s_ in(1,-1): T.append(tube(courbe([(-d*s_,y-.7,z),(-d*.5*s_,y+.1,z+.35),(0,y+.32+.1*s_,z+.75),(d*.5*s_,haut(z+1.1)+.25,z+1.2),(d*s_,haut(z+1.5)-.35,z+1.5)],10),.27,6))
    for s_ in(1,-1):
        T.append(tube(courbe([(0,19.2,4.3),(1.5*s_,20.2,5.3),(3.8*s_,19.3,6.2),(4.2*s_,17.8,6.4),(2.4*s_,18.3,6.1),(0,19,4.8)],18),.27,6)); T.append(tube(courbe([(0,19,4.8),(1.6*s_,17.6,7),(3.2*s_,15.2,8.2),(4.4*s_,13,8)],14),.25,6))
    U,F=joint(T); U=R(U); p.ajoute('lacets'+c,U,F,P_(U),mode='couleur',couleur=(233,222,210),rug=.9,uv=.8)
def _boite(c,t):
    c=np.array(c);t=np.array(t)/2; V_=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float); V_[V_[:,1]<0]*=[.8,1,.8]; return c+V_*t,np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
basket('G',-21.8,-3.5,-.13); basket('D',14.6,-3.5,.13)
# --- 4. haut de kimono
m=(w('spine','clavicle','upperarm')>.5)&(Yv>108)&(Yv<157)&(w('neck')<.6); b,F,W=p.corps(m); F,b,W=subdiv(F,b,W); b=lisse(b,F,20); sel=(np.abs(b[:,0]+1)<17)&(b[:,1]<150)
b=p.ajuste(b,F,mx=4,mn=-1.5,base=1.1,sel=sel,vues=('Vers-gauche','Vers-droite','Face')); b=lisse(b,F,4); F,b,W=subdiv(F,b,W); b=p.relief(b,F,.4); p.ajoute('kimono',b,F,W,rug=.84,os=None)
tm=p.surface(('kimono',))
# --- 5. manches
def manche(c):
    sg=-1 if c=='G' else 1; ex=lambda t:interp(t)
    xo=ex([(151,24.),(146,30),(140,32),(130,33),(125,34),(120,36.5),(115,39.5),(110,42.5),(105,42.5),(99,41)]) if c=='G' else ex([(151,22),(146,28),(140,29.5),(130,30),(125,31),(120,32.5),(115,34.5),(110,37),(105,38),(99,37)])
    xi=ex([(151,13),(146,14.5),(140,16),(130,17.6),(120,18.4),(110,19),(105,20),(99,22)]) if c=='G' else ex([(151,11),(146,12),(140,13),(130,13.2),(120,14.5),(110,15.2),(105,17),(99,19)])
    zf=ex([(151,5),(146,7),(140,7.3),(130,5.8),(120,6),(114,7.2),(105,7)]); zb=ex([(151,-7),(146,-10),(140,-11.5),(130,-12),(120,-12),(110,-13.4),(103,-13.6),(99,-13)])
    n,m_=46,72; a=np.arange(m_)/m_*2*np.pi; L=[]
    bas=np.interp(np.sin(a),[-1,-.4,.3,1],[101,105,111,115.5])-np.clip(np.cos(a),0,1)*1.5
    for t in np.linspace(0,1,n):
        y=151+(bas-151)*t; X0,X1=xi(y),xo(y); cx,rx=(X0+X1)/2,(X1-X0)/2; Z0,Z1=zb(y),zf(y); e=.86
        pl=1+.035*np.sin(a*7+t*3)*np.clip((t-.45)*2,0,1)
        L.append(np.stack([sg*(cx+rx*np.sign(np.cos(a))*np.abs(np.cos(a))**e*pl),y,(Z0+Z1)/2+(Z1-Z0)/2*np.sign(np.sin(a))*np.abs(np.sin(a))**e*pl],1))
    U,F=lofte(np.array(L)); 
    if sg<0: F=F[:,::-1]
    if (normales(U,F)[m_*20]@np.array([sg,0,0]))<0: F=F[:,::-1]
    U=p.relief(U,F,.45); s='_l' if c=='D' else '_r'
    def PW(V_):
        t=np.clip((140-V_[:,1])/30,0,1); W=np.zeros((len(V_),len(BN))); W[:,BN.index('lowerarm'+s)]=t*.85; W[:,BN.index('upperarm'+s)]=1-t*.85; k=np.clip((V_[:,1]-143)/8,0,1)*np.clip((21-np.abs(V_[:,0]))/9,0,1); W*=(1-k)[:,None]; W[:,BN.index('clavicle'+s)]=k; return W
    p.ajoute('manche'+c,U,F,PW(U),rug=.84,vues=('Face','Dos','Vers-gauche' if c=='D' else 'Vers-droite'))
    # doublure rose + ourlet
    N=normales(U,F); q=2.2*m_; r0=int(n*.45); U2=(U-N*.45)[r0*m_:]; F2=F[(F>=r0*m_).all(1)]-r0*m_; uvp=np.stack([-3+mir((np.arange(len(U2))%m_)/m_*16,4),57+(np.arange(len(U2))//m_)/n*9],1); p.ajoute('doublure'+c,U2,F2[:,::-1],PW(U2),mode='patch',vue='Dos',T=uvp,rug=.8)
    B=U[-m_:]; U3,F3=tube(np.vstack([B,B[:1]])-N[-1]*.0,.42,8,False); p.ajoute('ourletM'+c,U3,F3,PW(U3),mode='couleur',couleur=(228,188,186))
    # pan tombant derrière l'avant-bras
    def pan(ct,z0,dz,coul):
        A,T,nb=remplit([(sg*x,y) for x,y in ct],.7); d=np.interp(A[:,1],[82,110],[1,0]); Z_=z0+dz*np.sin(np.abs(A[:,0])*.9+A[:,1]*.12)+d*2; U=np.column_stack([A,Z_]); T=T if normales(U,T)[0,2]>0 else T[:,::-1]; U4,T4,_=epaisseur(U,T,np.zeros((len(U),1)),.35); return U4,T4,U[:nb]
    for ct,z0 in([[(42.5,107),(41,99),(40.5,90),(38.2,82.5),(35,89),(31.5,96),(27,99),(22,100),(20,106),(28,111)],-10.5],[[(39,109),(37,100),(34,94),(30,90),(26,95),(23,102),(24,110)],-7]):
        if c=='D': ct=[(x-4.6,y) for x,y in ct]
        U,T,bd=pan(ct,z0,.9,None); p.ajoute('pan'+c,U,T,PW(U),mode='patch',vue='Dos',T=np.stack([-1.5+mir(np.abs(U[:,0])*.45,4),56+mir(U[:,1]*.5,11)],1),rug=.8); U,F=tube(np.vstack([bd,bd[:1]]),.32,7,False); p.ajoute('panb'+c,U,F,PW(U),mode='couleur',couleur=(233,186,186))
    # poignets : revers rose puis manchette blanche
    H0,H1=p.J['lowerarm'+s]; ax=(H1-H0)/np.linalg.norm(H1-H0); 
    for nm,t0,t1,r0_,r1_ in(('revers',.42,.8,5.4,4.9),('manchette',.66,1.02,3.75,3.45)):
        L=[]; u1=np.cross(ax,[0,0,1]);u1/=np.linalg.norm(u1);u2=np.cross(ax,u1)
        for i,t in enumerate(np.r_[np.linspace(t0,t1,14),t1,t1-.02]):
            r=np.interp(t,[t0,t1],[r0_,r1_])-(0 if i<14 else .5*(i-13)); a_=np.arange(36)/36*2*np.pi; k_=1+.02*np.sin(a_*5+i*.7)
            L.append(H0+(H1-H0)*t+(np.cos(a_)*r*k_)[:,None]*u1+(np.sin(a_)*r*k_*1.02)[:,None]*u2)
        U,F=lofte(np.array(L)); 
        if (normales(U,F)[40]@(U[40]-(H0+(H1-H0)*t0)))<0: F=F[:,::-1]
        p.ajoute(nm+c,U,F,'lowerarm'+s,rug=.85 if nm=='revers' else .6)
manche('G');manche('D')
# --- 6. cols
def anneau(y0,y1,rx0,rz0,rx1,rz1,cz0,cz1,cx=-1,a0=0,a1=2*np.pi,n=64,m_=9,e=.5,av=0):
    a=np.linspace(a0,a1,n); L=[]
    for t in np.linspace(0,1,m_):
        yy=y0+(y1(a) if callable(y1) else y1)*1.*t-(y0*t); rx=rx0+(rx1-rx0)*t;rz=rz0+(rz1-rz0)*t; L.append(np.stack([cx+rx*np.cos(a),yy*np.ones(n),cz0+(cz1-cz0)*t+rz*np.sin(a)],1))
    U,F=lofte(np.array(L),False); 
    if normales(U,F)[n//3+n]@(U[n//3+n]-[cx,U[n//3+n,1],cz0])<0: F=F[:,::-1]
    return U,F
nk=lambda V_:p.poids(V_,os=('neck','spine_03'))
U,F=anneau(150,lambda a:158.6+.6*np.sin(a*1.)*-1,8.2,8.2,6.9,7.4,0,.6,a0=np.pi/2+.05,a1=np.pi/2+2*np.pi-.05); U,F,_=epaisseur(U,F,np.zeros((len(U),1)),.5); p.ajoute('colblanc',U,F,nk(U),rug=.6)
z=tube([(-.8,148,10.9),(-.8,152,10),(-.8,156,8.9)],.35,8); p.ajoute('zip',*z,nk(z[0]),mode='couleur',couleur=(196,120,98),met=1,rug=.3)
q=_boite((-.8,153.3,10.4),(1.1,2.2,.5)); p.ajoute('tirezip',*q,nk(q[0]),mode='couleur',couleur=(205,130,105),met=1,rug=.28)
U,F=anneau(152.5,lambda a:np.interp(np.sin(a),[-1,0,.8],[164,163,158.5]),10.4,9.6,8.6,8.6,-1.2,-.6,a0=np.pi*.70-np.pi*1.0+np.pi,a1=np.pi*2.30,m_=12); U,F,_=epaisseur(U,F,np.zeros((len(U),1)),.6); p.ajoute('colkimono',U,F,nk(U),rug=.82)
def applique(nom,poly,v,m,dec,ep=.5,pas=.8,bord=.28,couleur=None,W=None,**o):
    """découpe un panneau suivant le dessin et le pose sur la surface m"""
    A,T,nb=remplit(poly,pas); X,_=p.vise(m,A,v); bad=np.isnan(X[:,0])
    if bad.any():
        j=cKDTree(A[~bad]).query(A[bad])[1]; X[bad]=X[~bad][j]; a=AX[v]; X[bad,a[0]]=A[bad,0]; X[bad,1]=A[bad,1]
    D=np.array(DIR[v],float); X=X+D*dec; T=T if normales(X,T).mean(0)@D>0 else T[:,::-1]
    zc=AX[v][2]; Ad,dg=lap(len(X),T); 
    for _ in range(6): X[:,zc]=.5*X[:,zc]+.5*(Ad@X[:,zc])/np.maximum(dg,1)
    U,F,_=epaisseur(X,T,np.zeros((len(X),1)),ep); w_=W(U) if W else None; p.ajoute(nom,U,F,w_,**{**dict(rug=.84),**o})
    if bord: B=np.vstack([X[:nb],X[:1]]); U,F=tube(B,bord,7,False); p.ajoute(nom+'_b',U,F,W(U) if W else None,**(dict(mode='couleur',couleur=couleur) if couleur else {}),rug=.7)
    return X
CR=(236,214,205)
applique('reversD',[(6.2,160),(8.2,157),(8.6,152),(6,148),(1,141),(-4,135),(-9,130),(-13,126),(-15,126),(-15,129),(-9,134),(-4,140),(-1,146),(3,152)],'Face',tm,.9,couleur=CR)
applique('reversG',[(-8.2,160),(-6.4,158),(-6.6,150),(-7,140),(-7.6,132),(-10,129),(-10.8,133),(-11,145),(-10.6,155)],'Face',tm,.7,couleur=CR)
# --- 7. obi, corde, noeud, glands
def bande(y0,y1,a,bf,bb,inc,n=90,ph=0):
    t=np.arange(n)/n*2*np.pi; L=[]
    for k in np.linspace(0,1,9):
        y=y0+(y1-y0)*k+inc*np.cos(t+ph); r=1+.028*np.sin(np.pi*k)**.5; L.append(np.stack([-1.5+a*r*np.sign(np.cos(t))*np.abs(np.cos(t))**.88,y,np.where(np.sin(t)>0,bf,bb)*r*np.abs(np.sin(t))**.88*np.sign(np.sin(t))+1.5],1))
    U,F=lofte(np.array(L)); F=F if normales(U,F)[200]@(U[200]-[-1.5,U[200,1],1.5])>0 else F[:,::-1]; return U,F
SW=lambda V_:p.poids(V_,os=('pelvis','spine_01','spine_02'))
for i,(y0,y1,a,inc) in enumerate(((113.6,119,13.9,.5),(116.5,122,13.5,-.7),(119.6,125.8,13.2,.4))):
    U,F=bande(y0,y1,a,13.3+.25*(2-i),12.6,inc); U=p.relief(U,F,.3); p.ajoute('obi'+str(i),U,F,SW(U),rug=.62,vues=('Face','Dos','Vers-gauche','Vers-droite'))
    for e in(0,-1): U2,F2=tube(np.vstack([U[(8 if e else 0)*90:][:90],U[(8 if e else 0)*90][None]]),.22,6,False); p.ajoute('obib',U2,F2,SW(U2),mode='couleur',couleur=(226,160,160))
t=np.linspace(0,2*np.pi,80,endpoint=False)
CO=(214,128,134)
for y,inc in((120.4,.8),(118.2,-.5)):
    L=np.stack([-1.5+14.5*np.sign(np.cos(t))*np.abs(np.cos(t))**.88,y+inc*np.cos(t),1.5+np.where(np.sin(t)>0,14.4,13.6)*np.sign(np.sin(t))*np.abs(np.sin(t))**.88],1); L=np.vstack([L,L[:1]]); U,F=tresse(L,.95,n=520); p.ajoute('corde',U,F,SW(U),mode='couleur',couleur=CO,rug=.6,uv=.8)
def boucle_(cx,cy,rx,ry,z,rot_,dz=1.):
    a=np.linspace(-.35,2*np.pi+.35,30); q=np.stack([rx*np.cos(a),ry*np.sin(a)],1); c,s=np.cos(rot_),np.sin(rot_); q=q@np.array([[c,s],[-s,c]]); return np.column_stack([cx+q[:,0],cy+q[:,1],z+dz*np.sin(a*.5)])
for q in(boucle_(3.4,118.6,2.5,2.0,17.6,.3),boucle_(7.6,122.9,2.1,2.4,17.4,.1,.7),boucle_(10.8,119.8,2.2,1.6,17.0,-.4),courbe([(2,120.5,17.8),(5,121.2,18.9),(8,119,19.1),(10.5,117.8,17.8)],20),courbe([(4.6,117.4,18.4),(6.5,120.2,19.5),(9.4,121.6,18.4)],20)):
    U,F=tresse(q,.82); p.ajoute('noeud',U,F,'spine_01',mode='couleur',couleur=CO,rug=.6,uv=.8)
def JW(V_):
    """jupe : bassin en haut, cuisses en bas"""
    t=np.clip((108-V_[:,1])/45,0,1)*.8; g=np.clip(.5-(V_[:,0]+1.5)/14,0,1); W=np.zeros((len(V_),len(BN))); W[:,BN.index('pelvis')]=1-t; W[:,BN.index('thigh_r')]=t*g; W[:,BN.index('thigh_l')]=t*(1-g); return W
for x,y1 in((5.7,102.6),(8.4,102.2)):
    U,F=tresse(courbe([(x+.4,119,18.6),(x+.1,114,18.3),(x,108,18.1),(x,y1,18.2)],30),.88); p.ajoute('cordon',U,F,JW(U),mode='couleur',couleur=CO,rug=.6,uv=.8)
    yy=np.array([0,.1,.5,.9,2.4,2.8,3.2,3.3]); rr=np.array([.7,1.12,1.2,1.05,1.05,1.2,1.1,.6]); U,F=tube(np.column_stack([np.full(8,x),y1+.2-yy,np.full(8,18.2)]),rr,18); p.ajoute('embout',U,F,JW(U),mode='couleur',couleur=(214,150,96),met=1,rug=.25)
    T=[]; 
    for i in range(46):
        r=np.sqrt(rng.random())*1.0;a=rng.random()*6.28; dx,dz=r*np.cos(a),r*np.sin(a); T.append(tube([(x+dx*.8,y1-2.9,18.2+dz*.8),(x+dx*1.15,y1-6,18.2+dz*1.15),(x+dx*1.35,y1-9.6-rng.random()*.9,18.2+dz*1.35)],.17,5))
    U,F=joint(T); p.ajoute('gland',U,F,JW(U),mode='couleur',couleur=(218,112,138),rug=.7,uv=.35)
MAINP=lambda v,X:v.startswith('Vers')&(X[:,2]>-2)&(X[:,2]<11.5)&(X[:,1]>76)&(X[:,1]<114)
# --- 8. jupe : panneaux découpés comme sur la planche
aj=interp([(114.5,13.4),(108,17.4),(100,19.8),(90,22.6),(80,25.6),(70,28.8),(60,30),(42,30)]); zf=interp([(114.5,14.4),(105,15.8),(90,16.9),(75,17.6),(42,17)]); zb=interp([(114.5,-10.6),(100,-12.4),(85,-13.8),(68,-14.4),(42,-13)]); cxj=interp([(114.5,-1.5),(90,-2),(70,-3),(42,-3)])
def surf(v,A,dec):
    x=A[:,0];y=A[:,1]; e=2.3
    if v in('Face','Dos'):
        r=np.clip(np.abs(x-cxj(y))/(aj(y)+.6),0,.992); q=(1-r**e)**(1/e); Zm=1.; z=Zm+((zf(y)-Zm) if v=='Face' else (zb(y)-Zm))*q; return np.column_stack([x,y,z+dec*(1 if v=='Face' else -1)])
    Zc=(zf(y)+zb(y))/2; r=np.clip(np.abs(x-Zc)/((zf(y)-zb(y))/2+.6),0,.99); q=(1-r**e)**(1/e); s=1 if v=='Vers-gauche' else -1; return np.column_stack([cxj(y)+s*(aj(y)*q+dec),y,x])
def panneau(nom,poly,v,dec,ep=.45,pas=.9,bord=.36,couleur=CR,ond=.5,**o):
    A,T,nb=remplit(poly,pas); X=surf(v,A,dec); D=np.array(DIR[v],float); b0=np.clip((100-A[:,1])/40,0,1); X+=D*(ond*np.sin(A[:,0]*.55+A[:,1]*.1)*b0)[:,None]
    T=T if normales(X,T).mean(0)@D>0 else T[:,::-1]; X=p.relief(X,T,.4); n=len(X); U,F,_=epaisseur(X,T,np.zeros((n,1)),ep); p.ajoute(nom,U,F,JW(U),**{**dict(rug=.84,tol=1.6,hors=MAINP),**o}); U,F=tube(np.vstack([X[:nb],X[:1]])+D*.05,bord,7,False); p.ajoute(nom+'_b',U,F,JW(U),mode='couleur',couleur=couleur,rug=.7)
# fond de jupe continu
n=100; t=np.arange(n)/n*2*np.pi; L=[]
for y in np.linspace(114.6,86,26):
    ec=lambda s_:np.sign(s_)*np.abs(s_)**.87; L.append(np.stack([cxj(y)+(aj(y)-1.3)*ec(np.cos(t)),np.full(n,y)-(np.clip(-np.sin(t),0,1)*8+np.abs(np.cos(t))*8)*(114.6-y)/28,np.where(np.sin(t)>0,zf(y)-1.6-1,1-zb(y)-1.6)*ec(np.sin(t))+1],1))
U,F=lofte(np.array(L)); F=F if normales(U,F)[300]@(U[300]-[-2,U[300,1],1])>0 else F[:,::-1]; p.ajoute('jupe',U,F,JW(U),rug=.85,hors=MAINP)
RO=(226,164,168)
F1=[(-13.2,114.5),(-17.5,110),(-20.5,100),(-24,88),(-28,74),(-31.8,65),(-30,62),(-27,66.5),(-20,71.5),(-10,79),(-4,86),(-.8,94),(.2,102),(1,114.5)]
panneau('F1',F1,'Face',.9)
panneau('F1t',[(-31.8,66),(-31.6,58),(-31.4,51),(-27.6,43.6),(-26.3,50),(-25,58),(-23.5,66),(-22,72),(-26,74)],'Face',.1,couleur=RO)
panneau('F2',[(1,114.5),(.3,104),(1,96),(4,89.5),(10.5,84),(14.3,91),(16,99),(13.4,108),(11,114.5)],'Face',.5)
panneau('F3',[(0,98),(1,88),(3,80.5),(6.3,74.4),(9,80),(12,90),(13,98)],'Face',-.3,couleur=CR)
panneau('F4',[(11,114),(15.5,106),(18,94),(18.4,82),(16.6,74.6),(12,69),(11.8,80),(11.5,96)],'Face',-.1)
panneau('F5',[(14,111),(19,101),(22,89),(25,77),(26.6,67),(24.4,60),(20.4,53),(21.6,60),(18.6,66),(13,69.5),(17,75),(18.5,86),(16,97)],'Face',-.7,couleur=RO)
panneau('F6',[(-4,114.5),(-9,114.5),(-13,106),(-17.6,98),(-11,99),(-7.4,103),(-5.2,109)],'Face',1.9)
panneau('F7',[(-10,114.5),(-13.5,114),(-18,107),(-21,100),(-23,93),(-18.5,97.5),(-14,104),(-11,109)],'Face',1.5)
panneau('F8',[(8,114.5),(12,114.5),(16.5,107),(19,99),(20,92),(16,99),(11.5,106)],'Face',1.1)
B1=[(-13,114.5),(-15,110),(-12,105),(-9,99),(-6,92),(-2,85.5),(4,79),(10,73.5),(16,67),(22,60),(25.4,66),(24.6,75),(21.5,88),(18.5,100),(15.5,110),(11,114.5)]
panneau('B1',B1,'Dos',1.)
panneau('B2',[(-9.5,103.5),(-12.5,97),(-15,88),(-20,82),(-24.5,74),(-27,67),(-20,69.5),(-13,75),(-7,81),(-3,86),(-6,93)],'Dos',.5)
panneau('B3',[(5,83),(3.6,74),(2.6,66),(-1,59),(-5,66),(-6,74),(-7.5,82),(-3,88)],'Dos',0)
panneau('B4',[(7,76),(4.4,66),(3,58),(-1,49.4),(-5.5,57),(-7.5,66),(-10,74),(-4,82),(4,82)],'Dos',-.8,couleur=RO)
panneau('B5',[(-20,73),(-23,71),(-27,67.5),(-26,59),(-23.2,52.2),(-21.4,58),(-20.5,65)],'Dos',-.3,couleur=RO)
panneau('B6',[(19,72),(22,72),(25.2,68),(23.6,60),(20.4,52.4),(18.6,58),(18.6,65)],'Dos',-.3,couleur=RO)
panneau('B7',[(-9,114),(-14,113),(-18,106),(-22,96),(-24,88),(-19,92),(-14,97),(-10,104)],'Dos',1.5)
panneau('B8',[(8,114),(13,113.5),(17,106),(20,97),(21.5,88.5),(16.5,95),(10.5,99),(7,106)],'Dos',1.5)
for v in('Vers-gauche','Vers-droite'):
    panneau('S1',[(5,113.5),(11,112.5),(12.5,95),(12,80),(10.8,70.5),(5,77.5),(1,84),(-2,95),(0,110)],v,.8)
    panneau('S2',[(6,79),(11,70),(5,66),(-1.4,61.6),(-3,70),(-2,79)],v,-.2,couleur=RO)
    panneau('S3',[(5,79),(-2,73),(-8.7,69.3),(-10.2,80),(-9,95),(0,100),(6,93)],v,.4)
    panneau('S4',[(-2,72),(-9,69.5),(-9.8,60),(-8.8,50.3),(-5,58),(-3,65)],v,-.6,couleur=RO)
    panneau('S5',[(-2,110),(-3,96),(-9,82),(-13.6,68),(-13.8,80),(-12.4,92),(-10.6,104),(-8,112)],v,1.1)
# --- 9. épaulières de pétales
def petale(base,ax,no,L_,l_,courb,n=11,m_=9):
    u=np.linspace(0,1,n)[:,None];v=np.linspace(-1,1,m_)[None]; prof=np.interp(u,np.linspace(0,1,11),[.42,.68,.87,.97,1.,.98,.9,.76,.56,.3,.03]); la=np.cross(no,ax); la/=np.linalg.norm(la)
    x=v*prof*l_/2; y=u*L_*np.ones_like(v); z=-.32*(np.abs(v)**2)*prof*l_*.28+courb*np.sin(u*np.pi*.9)*L_*.12+np.maximum(0,u-.35)**2*L_*.55-np.exp(-(v*5)**2)*.18+.1*np.cos(v*9+u*4)*(1-np.abs(v))
    P_=base+x[...,None]*la+y[...,None]*ax+z[...,None]*no; V_,F=lofte(P_,False); T=np.stack([(v*prof*.80).repeat(1,0).ravel() if False else (np.ones_like(u)*v*prof*.8).ravel(),(u*np.ones_like(v)).ravel()],1); 
    if normales(V_,F).mean(0)@no<0: F=F[:,::-1]
    bd=np.vstack([P_[:,0],P_[::-1][:,-1]]); return V_,F,T,bd
rp=interp([(155.5,.3),(154,4.),(151,9),(147,12),(142,13.6),(135,14.2),(124,14.6)])
for c,sg,cx in(('G',-1,-19.3),('D',1,17.2)):
    s='_l' if c=='D' else '_r'; PV=[];PF=[];PT=[];BD=[];nv=0
    for y0,y1,nb,am,l_,dec in((143,126.4,7,86,9.6,.2),(149,134.6,7,100,10.4,1.),(153,143,7,122,10.6,1.9),(155.4,147.6,6,146,10.4,2.7)):
        for i in range(nb):
            ph=np.radians(-am+2*am*i/(nb-1)+rng.normal(0,2)); d=np.array([sg*np.cos(ph),0,np.sin(ph)*.92]); pt=lambda y:np.array([cx,y,-1.])+d*(rp(y)+dec)
            A_,B_=pt(y0),pt(y1+rng.normal(0,.5)); ax=B_-A_;L_=np.linalg.norm(ax);ax/=L_; no=d-ax*(d@ax); no/=np.linalg.norm(no)
            V_,F,T,bd=petale(A_,ax,no,L_*1.03,l_,1.); PV.append(V_);PF.append(F+nv);nv+=len(V_);PT.append(T);BD.append(tube(bd,.2,6))
    V_=np.vstack(PV);F=np.vstack(PF);T=np.vstack(PT)
    def WP(X,s=s):
        t=np.clip((153-X[:,1])/14,.15,.9); W=np.zeros((len(X),len(BN))); W[:,BN.index('upperarm'+s)]=t; W[:,BN.index('clavicle'+s)]=1-t; return W
    n=len(V_); U,F2,_=epaisseur(V_,F,np.zeros((n,1)),.22); T2=np.vstack([T,T]); 
    # texture : un vrai pétale de la planche (dos, épaule)
    uvp=np.stack([-16.6+T2[:,0]*4.6,152.6-T2[:,1]*7.6],1); teint=np.repeat(rng.uniform(.93,1.05,len(PV)),[len(q) for q in PV]); teint=np.r_[teint,teint]
    p.ajoute('petales'+c,U,F2,WP(U),mode='patch',vue='Dos',T=uvp,rug=.72,Tn=teint[:,None],teinte=(lambda te:lambda C,X,N,g:C*g(te))(teint[:,None])); U,F=joint(BD); p.ajoute('petalesb'+c,U,F,WP(U),mode='couleur',couleur=(243,214,210),rug=.7,uv=.6)
# --- 10. fleurs et branches en relief
def fleur(c,no,r,tour=0,dbl=False):
    no=no/np.linalg.norm(no); a=np.cross(no,[.2,1,.1]);a/=np.linalg.norm(a);b=np.cross(no,a); V_=[];F=[];C=[];nn=0
    for et in range(2 if dbl else 1):
        for i in range(5):
            g=tour+i*2*np.pi/5+et*.63; d=a*np.cos(g)+b*np.sin(g); l=np.cross(no,d); u=np.linspace(.08,1,7)[:,None];v=np.linspace(-1,1,7)[None]; R_=r*(1-.28*et); pr=np.interp(u,[0,.25,.55,.8,1],[.12,.3,.44,.4,.17]); ent=-.1*np.exp(-(v*3)**2)*(u>.95)
            P_=c+no*(.25+et*.35)+((u+ent)[...,None]*d+(v*pr)[...,None]*l)*R_+((.12+.34*u**2+.22*v**2*pr*2)[...,None]*no)*R_*(.75 if not et else 1.3); q,f=lofte(P_,False); 
            if normales(q,f).mean(0)@no<0: f=f[:,::-1]
            V_.append(q);F.append(f+nn);nn+=len(q); t=(u*np.ones_like(v)).ravel()[:,None]; cc=np.array([206,72,112])*(1-t)**1.6+np.array([244,170,186])*(1-(1-t)**1.6); C.append(cc*(1-.10*np.exp(-(np.tile(v,(7,1)).ravel()[:,None]*4)**2)))
    for i in range(9):
        g=i*2*np.pi/9+tour; d=a*np.cos(g)+b*np.sin(g); q,f=tube([c+no*.3,c+no*r*.35+d*r*.12,c+no*r*.55+d*r*.3],[.05*r,.03*r,.06*r],5); V_.append(q);F.append(f+nn);nn+=len(q);C.append(np.tile([238,196,150],(len(q),1)))
    return np.vstack(V_),np.vstack([tri(f) for f in F]),np.vstack(C)
def fleurs(nom,L_,v,m,Wf,dbl=False):
    X,N=p.vise(m,[(x,y) for x,y,_ in L_],v); V_=[];F=[];C=[];n=0; D=np.array(DIR[v],float)
    for q,no,(x,y,r) in zip(X,N,L_):
        if np.isnan(q[0]): continue
        no=no/np.linalg.norm(no)+D*.6; a,f,c=fleur(q,no,r*1.02,rng.random()*6,dbl); V_.append(a);F.append(f+n);n+=len(a);C.append(c)
    V_=np.vstack(V_); p.ajoute(nom,V_,np.vstack(F),Wf(V_),mode='sommets',C=np.vstack(C),rug=.6,uv=.8,fantome=True)
def branche(nom,L_,v,m,r0,r1,Wf):
    c=courbe([(x,y,0) for x,y in L_],70)[:,:2]; X,N=p.vise(m,c,v); ok=~np.isnan(X[:,0]); X=X[ok]; r=np.linspace(r0,r1,len(X))*(1+.12*np.sin(np.arange(len(X))*1.3)); Z=ndi.gaussian_filter1d(X,2,axis=0); V_,F=tube(Z+np.array(DIR[v])*.15,r,12); N=normales(V_,F); V_=V_+N*(.12*np.sin(V_[:,1:2]*5+V_[:,:1]*4)*np.sin(V_[:,2:]*6)); p.ajoute(nom,V_,F,Wf(V_),rug=.85,tol=2.5,bosse=1.6)
TW=lambda V_:p.poids(V_,os=('spine','clavicle')); sj=p.surface(('F1','F2','F3','B1','B2','jupe')); 
AW=lambda c:(lambda V_:next(q['W'] for q in p.pieces if q['nom']=='manche'+c)[cKDTree(next(q['V'] for q in p.pieces if q['nom']=='manche'+c)).query(V_)[1]])
tp=p.surface(('kimono','reversD','reversG'))
branche('b1',[(-6,126.5),(-2.5,130),(1.5,134),(5,137),(10,138),(12.6,140.5),(10.5,143),(9.6,146),(12,149)],'Face',tp,1.25,.6,TW)
branche('b2',[(-26.2,72),(-24,76.5),(-19.5,80),(-16.5,86),(-10,89),(-7.5,95),(-3,100),(3.5,103.5)],'Face',sj,1.2,.5,JW)
branche('b3',[(8,126.5),(4,131.5),(0,136),(-5,139.5),(-9.5,141.5),(-8,145),(-9,149),(-12,151.5)],'Dos',tp,1.3,.7,TW)
branche('b4',[(21.5,74),(17,79),(13,86),(8,89.5),(3,92),(0,98),(-6,103),(-13,109.5)],'Dos',sj,1.3,.6,JW)
fleurs('f1',[(5.5,145.5,2.7),(13.5,144,3.5),(7,133.8,2.9),(12,135.3,1.9),(1.2,139.3,2.2),(-3.7,133.2,1.9),(8,151.8,2)],'Face',tp,TW)
fleurs('f2',[(-1,103.5,2.3),(-12.3,94.7,2.6),(-4.5,94,2.2),(-17.5,89.3,3),(-10,84.3,2.6),(-21,80,2.4),(-20,74.5,2)],'Face',sj,JW)
fleurs('f3',[(-1,142.5,3.7),(5,133.5,2.8),(-5.5,134.5,2.9),(-8.7,141.5,2.4),(-10.5,136.5,2.2),(2.5,128.5,1.8)],'Dos',tp,TW)
fleurs('f4',[(0,102.5,3.2),(-9,107.5,2),(-2,95.5,2.3),(6.5,95,3.4),(11,91,3),(4.5,84.5,2.5),(16.7,82,2.3),(15,76.5,2.7)],'Dos',sj,JW)
fleurs('f5',[(22.3,124.5,3.2),(25.5,128.5,2.3),(17.7,118,2.4),(21.3,114.5,2.2)],'Face',p.surface(('mancheD',)),AW('D')); fleurs('f6',[(22,117,2.8)],'Dos',p.surface(('mancheD',)),AW('D')); fleurs('f7',[(-25.5,121.5,2.8),(-22,116,2),(-26,112,1.8)],'Dos',p.surface(('mancheG',)),AW('G'))
_mp=p.surface(('petalesG','petalesD','kimono','mancheG','mancheD'))
def Y0(cx):
    r=_mp.ray.intersects_location([[cx,190,-1.]],[[0,-1,0]],multiple_hits=False)[0]; return r[0][1]+.1
for c,sg,cx in(('G',-1,-18.4),('D',1,15.9)):
    s='clavicle'+('_l' if c=='D' else '_r'); V_,F,C=fleur(np.array([cx,Y0(cx),-1.]),np.array([sg*.25,1,.35]),4.4,.4,True); p.ajoute('rosace'+c,V_,F,s,mode='sommets',C=C,rug=.6,uv=.9); V_,F,C=fleur(np.array([cx-sg*4.6,152.6,6.2]),np.array([sg*-.1,.7,.8]),2.7,.1); p.ajoute('rosace2'+c,V_,F,s,mode='sommets',C=C,rug=.6)
# --- 11. visière, oreillettes
hx=-1.; vs=lambda f,dz=0:np.stack([hx+(6.95+dz)*np.sin(f),-0*f,3.2+(9.0+dz)*np.cos(f)*np.where(np.abs(f)>0,1,1)],-1)
f=np.linspace(-1.32,1.32,61); ht=174.3-.5*np.abs(f)**2; ba=np.interp(np.abs(f),[0,.10,.24,.5,.95,1.25,1.32],[172.6,172.2,170.6,169.7,170,171.2,171.8]); L=[]
for t in np.linspace(0,1,8):
    q=vs(f,.45*np.sin(np.pi*t)); q[:,1]=ba+(ht-ba)*t; q[:,2]+=(1-t)*-.5; L.append(q)
V_,F=lofte(np.array(L),False); F=F if normales(V_,F)[230,2]>0 else F[:,::-1]; p.ajoute('verre',V_,F,'head',mode='verre',couleur=(214,96,122))
c=np.vstack([np.array(L)[-1],np.array(L)[0][::-1],np.array(L)[-1][:1]]); OR=(206,138,112)
V_,F=tube(c,.28,8,False); p.ajoute('monture',V_,F,'head',fantome=True,mode='couleur',couleur=OR,met=1,rug=.28,uv=1.2)
V_,F=tube(np.array(L)[-1]+[0,.15,.12],.42,8); p.ajoute('monture2',V_,F,'head',fantome=True,mode='couleur',couleur=(224,180,168),met=.8,rug=.3,uv=1.2)
for sg in(-1,1):
    q=courbe([(hx+sg*6.75,172.9,5.4),(hx+sg*6.95,172.7,2.5),(hx+sg*6.85,172.2,-.6),(hx+sg*6.4,170.4,-2.6)],16); V_,F=tube(q,np.linspace(.62,.3,16),8,sec=(.4,1)); p.ajoute('branche',V_,F,'head',fantome=True,mode='couleur',couleur=OR,met=1,rug=.3)
    V_,F=joint([tube([(hx+sg*6.0,168.3,1.3),(hx+sg*6.7,168.25,1.5),(hx+sg*7.4,168.2,1.7),(hx+sg*7.5,168.2,1.7)],[.5,.62,.55,.2],14),tube([(hx+sg*7.05,168.2,1.7),(hx+sg*7.05,166.4,2.2),(hx+sg*7.05,165.7,2.3),(hx+sg*7.05,165.6,2.3)],[.34,.34,.34,.15],10)]); p.ajoute('ecouteur',V_,F,'head',fantome=True,mode='couleur',couleur=(240,170,184),rug=.25)
print('tete',p.pieces[0]['V'].min(0),p.pieces[0]['V'].max(0)); print('triangles',sum(len(q['F']) for q in p.pieces),'pieces',len(p.pieces))
if __name__=='__main__':
    from textures import textures; import time; t0=time.time()
    R=textures(p,int(sys.argv[1]) if len(sys.argv)>1 else 2048,.25); V_=[dict(nom=q['nom'],V=q['V'],F=q['F'],W=q['W'],couleur=q['couleur']) for q in p.pieces if q['mode']=='verre']
    pickle.dump(dict(m=R[0],tex=R[1:],verre=V_,J=p.J,BN=BN),open('out_Lumen.pkl','wb')); print('textures',round(time.time()-t0))
