"""Corps humain (base MakeHuman CC0) mis à la pose et aux proportions de la planche. Unités : cm, Y haut, +Z avant."""
import numpy as np,gzip,json,os
R='/home/claude/work/mpfb2/src/mpfb/data/'
def load_obj():
    V=[];G={};uvs=[];cur='';F=[];Fg=[]
    for l in open(R+'3dobjs/base.obj'):
        if l[:2]=='v ': V.append([float(t) for t in l.split()[1:4]])
        elif l[:2]=='g ': cur=l.split()[1]
        elif l[:2]=='f ': f=[int(t.split('/')[0])-1 for t in l.split()[1:]]; F.append(f); Fg.append(cur)
    return np.array(V),F,np.array(Fg)
_v,_f,_g=load_obj()
def tgt(p,w,V):
    for l in gzip.open(R+'targets/'+p+'.target.gz','rt'):
        if l[0]=='#' or not l.strip(): continue
        a=l.split(); V[int(a[0])]+=w*np.array([float(t) for t in a[1:4]])
def forme(g=1,race={'african':1},mus=.75,poids=.5,extra={}):
    """g: 1 homme 0 femme"""
    V=_v.copy()
    for s,ws in(('male',g),('female',1-g)):
        if ws<=0: continue
        for r,wr in race.items(): tgt(f'macrodetails/{r}-{s}-young',ws*wr,V)
        ms=[('averagemuscle',1-abs(mus-.5)*2),('maxmuscle' if mus>.5 else 'minmuscle',abs(mus-.5)*2)]
        ps=[('averageweight',1-abs(poids-.5)*2),('maxweight' if poids>.5 else 'minweight',abs(poids-.5)*2)]
        for m,a in ms:
            for p,b in ps:
                if a*b>0:
                    tgt(f'macrodetails/universal-{s}-young-{m}-{p}',ws*a*b,V)
                    q=f'macrodetails/proportions/{s}-young-{m}-{p}-idealproportions'
                    if os.path.exists(R+'targets/'+q+'.target.gz'): tgt(q,ws*a*b*.6,V)
    for k,w in extra.items(): tgt(k,w,V)
    return V*10
RIG=json.load(open(R+'rigs/standard/rig.game_engine.json')); RIG=RIG.get('bones',RIG)
WG=json.load(open(R+'rigs/standard/weights.game_engine.json'))['weights']
CUBE={}
for f,g in zip(_f,_g):
    if g.startswith('joint'): CUBE.setdefault(g,set()).update(f)
CUBE={k:np.array(sorted(v)) for k,v in CUBE.items()}
BN=[b for b in RIG if b!='Root']
def poids_mat():
    W=np.zeros((len(_v),len(BN)))
    for i,b in enumerate(BN):
        for v,w in WG.get(b,[]): W[v,i]=w
    s=W.sum(1); W[s>0]/=s[s>0][:,None]; return W
WM=poids_mat()
def joints(V):
    J={}
    for b in BN:
        r=RIG[b]; q=[]
        for e in('head','tail'):
            d=r[e]
            if d.get('strategy')=='CUBE': q.append(V[CUBE[d['cube_name']]].mean(0))
            elif d.get('strategy')=='MEAN': q.append(V[d['vertex_indices']].mean(0))
            elif d.get('strategy')=='VERTEX': q.append(V[d['vertex_index']])
            else: raise Exception(str(d)[:200])
        J[b]=q
    return J
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def aff(h,t,H,T,rad,axial=None):
    a=t-h;l=np.linalg.norm(a);a/=l;L=np.linalg.norm(T-H); k=(axial or L/l)
    S=rad*np.eye(3)+(k-rad)*np.outer(a,a); M=rot(a,T-H)@S; return M,H-M@h
def pose(V,P,rad):
    """P : cibles {nom: xyz} ; rad : échelle radiale par groupe. Renvoie sommets posés + articulations posées."""
    J=joints(V); A={}; A3=lambda k:np.array(P[k],float)
    v3=lambda *a:np.array(a,float)
    pel,neck,head=A3('bassin'),A3('cou'),A3('tete')
    # colonne : tout est translaté/étiré entre bassin et cou
    chain=['pelvis','spine_01','spine_02','spine_03','neck_01','head']
    y=[J[b][0][1] for b in chain]; hy=J['head'][1][1]
    base=J['pelvis'][0]; kn=J['neck_01'][0]; r=rad['torse']
    sp=lambda q: pel+(neck-pel)*((q[1]-base[1])/(kn[1]-base[1]))+v3((q[0]-base[0])*r,0,(q[2]-(base[2]+(kn[2]-base[2])*((q[1]-base[1])/(kn[1]-base[1]))))*r)
    ky=(neck[1]-pel[1])/(kn[1]-base[1])
    for b in chain[:4]:
        M=np.diag([r,ky,r]); 
        # cisaillement z le long de la colonne
        s=np.eye(3); s[2,1]=((neck[2]-pel[2])/(kn[1]-base[1])-r*(kn[2]-base[2])/(kn[1]-base[1])); s[0,1]=(neck[0]-pel[0])/(kn[1]-base[1]); M=np.diag([r,ky,r]); M[2,1]=s[2,1]; M[0,1]=s[0,1]
        A[b]=(M,pel-M@base)
    h=J['head'][0]; A['neck_01']=aff(kn,h,neck,head,rad.get('cou',r))
    k=rad['tete']; M=np.diag([k*rad.get('teteL',1),k,k*rad.get('teteP',1)]); A['head']=(M,head-M@h)
    for s,c in(('_l','D'),('_r','G')):
        q=J['clavicle'+s][0]; H=A['spine_03'][0]@q+A['spine_03'][1]
        A['clavicle'+s]=aff(q,J['upperarm'+s][0],H,A3('bras'+c),r)
        A['upperarm'+s]=aff(J['upperarm'+s][0],J['lowerarm'+s][0],A3('bras'+c),A3('avant'+c),rad['bras'])
        A['lowerarm'+s]=aff(J['lowerarm'+s][0],J['hand'+s][0],A3('avant'+c),A3('main'+c),rad['bras'])
        a=aff(J['hand'+s][0],J['middle_01'+s][0],A3('main'+c),A3('main'+c)+np.array(P.get('dirmain'+c,A3('main'+c)-A3('avant'+c)),float),rad['main'],rad['main'])
        for b in BN:
            if b.endswith(s) and b.split('_')[0] in('hand','thumb','index','middle','ring','pinky'): A[b]=a
        A['thigh'+s]=aff(J['thigh'+s][0],J['calf'+s][0],A3('cuisse'+c),A3('tibia'+c),rad['jambe'])
        A['calf'+s]=aff(J['calf'+s][0],J['foot'+s][0],A3('tibia'+c),A3('pied'+c),rad['jambe'])
        f=rad['pied']; an=P.get('angpied'+c,0); ca,sa=np.cos(an),np.sin(an); M=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]])@np.diag([f,f,f]); q=J['foot'+s][0]
        for b in('foot'+s,'ball'+s): A[b]=(M,A3('pied'+c)-M@q)
    Ms=np.stack([A[b][0] for b in BN]);ts=np.stack([A[b][1] for b in BN])
    out=np.einsum('vb,bij,vj->vi',WM,Ms,V)+WM@ts
    JP={b:(A[b][0]@J[b][0]+A[b][1],A[b][0]@J[b][1]+A[b][1]) for b in BN}
    return out,JP
FACES=np.array([f for f,g in zip(_f,_g) if g=='body']); GR=_g
def faces(g): return np.array([f for f,h in zip(_f,_g) if h==g])
# ----- affichage de contrôle
def quads2tri(F): F=np.asarray(F); return np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]) if F.shape[1]==4 else F
def rendu(V,F,view,w=1300,h=1850,px=10,col=None):
    """projette comme les vues de référence ; renvoie image ombrée + profondeur"""
    T=quads2tri(F); X=np.asarray(V)
    ax={'Face':(0,1,2,1,1),'Dos':(0,1,2,-1,-1),'Vers-gauche':(2,1,0,-1,1),'Vers-droite':(2,1,0,1,-1)}[view]
    u=X[:,ax[0]]*ax[3]*px+w/2; v=h-X[:,1]*px; d=X[:,ax[2]]*ax[4]
    n=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    from raster import zbuf
    return zbuf(u,v,d,T.astype(np.int64),w,h)+(n,)
