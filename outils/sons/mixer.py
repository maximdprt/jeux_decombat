# Sons du jeu : enregistrements du domaine public (CC0, FSD50K / Freesound) découpés, superposés et renforcés
import soundfile as sf,numpy as np,os
from scipy.signal import butter,sosfilt,resample_poly
from fractions import Fraction
R=44100;O='/home/claude/jeux_decombat/public/sons/';os.makedirs(O,exist_ok=True);rng=np.random.default_rng(1)
def brut(i):
    x,r=sf.read(f'/tmp/son/brut/{i}.wav');x=x if x.ndim==1 else x.mean(1)
    if r!=R:f=Fraction(R,r).limit_denominator(1000);x=resample_poly(x,f.numerator,f.denominator)
    return x/(np.abs(x).max()+1e-9)
def bande(x,hp=0,lp=0,o=2):
    if hp:x=sosfilt(butter(o,hp,'hp',fs=R,output='sos'),x)
    if lp:x=sosfilt(butter(o,lp,'lp',fs=R,output='sos'),x)
    return x
def C(i,d,g=1,ton=1,hp=0,lp=0,n=0,t=0,att=.0015,chute=.5,debut=None):
    """extrait i : n-ième attaque, durée d, ton (1 = d'origine), départ t"""
    x=brut(i);e=np.abs(x);k=int(debut*R) if debut is not None else 0
    if debut is None:
        s=np.where(e>.42*e.max())[0];k=s[0]
        for _ in range(n):s=s[s>k+int(.25*R)];k=s[0]
        k=max(0,k-int(.003*R))
    x=x[k:k+int(d*ton*R)+2]
    if ton!=1:m=int(len(x)/ton);x=np.interp(np.arange(m)*ton,np.arange(len(x)),x)
    x=bande(x,hp,lp);m=len(x);a=int(att*R);w=np.ones(m);w[:a]=np.linspace(0,1,a);c=int(m*chute);w[m-c:]*=(np.linspace(1,0,c)**1.6);x=x*w;x/=np.abs(x).max()+1e-9;return int(t*R),x*g
def T(d,f0,f1,g=1,t=0,forme='sin',courbe=1,att=.001):
    n=int(d*R);u=np.linspace(0,1,n);f=f0*(f1/f0)**(u**courbe);p=2*np.pi*np.cumsum(f)/R;x=np.sin(p) if forme=='sin' else np.sign(np.sin(p))*.6 if forme=='carre' else 2/np.pi*np.arcsin(np.sin(p));w=np.exp(-u*5)*(1-u);w[:int(att*R)]*=np.linspace(0,1,int(att*R));return int(t*R),x*w*g
def mix(nom,L,force=1.6,niveau=.92,lp=0):
    N=max(t+len(x) for t,x in L);o=np.zeros(N+64)
    for t,x in L:o[t:t+len(x)]+=x
    o=bande(o,28,lp);o=np.tanh(o*force)/np.tanh(force);o*=niveau/np.abs(o).max();o[-200:]*=np.linspace(1,0,200);sf.write(O+nom+'.wav',o.astype(np.float32),R,subtype='PCM_16');n=int(.02*R);e=np.array([np.sqrt((o[i:i+n]**2).mean()) for i in range(0,len(o),n)]);print(nom.ljust(12),round(len(o)/R,2),'s  rms max',round(e.max(),2),' énergie <200Hz',round((bande(o,0,200)**2).sum()/(o**2).sum(),2),' >3k',round((bande(o,3000)**2).sum()/(o**2).sum(),2))
for v in range(3):
    p=[1,.965,1.035][v]
    mix(f'fusil{v}',[C(371041,.34,.95,.90*p),C(396316,.22,.95,1.05*p,lp=420),C(162403,.13,.85,1.1*p,hp=2200),C(183451,.04,.35,.9,hp=2500),C(332362,.14,.42,1.5,lp=300),T(.055,1500*p,240,.22,forme='tri'),C(389690,.03,.10,1,hp=2500,t=.05)],1.9)
    mix(f'pistolet{v}',[C(391328,.30,.95,1.0*p),C(396316,.18,.85,1.25*p,lp=500),C(371440,.22,.5,1.1*p,hp=700),T(.05,1900*p,320,.24,forme='tri')],1.8)
for v in range(2):
    p=[1,.95][v]
    mix(f'pompe{v}',[C(148166,.62,.95,.86*p),C(391180,.45,.8,.80*p),C(397986,.40,.9,.9*p,lp=300),C(332362,.25,.6,1.1,lp=250),T(.08,900,120,.25,forme='tri')],2.2)
    mix(f'sniper{v}',[C(388054,1.05,.95,.80*p,chute=.8),C(392226,1.15,.55,.75*p,chute=.85),C(397986,.5,.9,.75,lp=260),C(162398,.16,.5,1,hp=2200),T(.12,2600,160,.28,forme='tri')],2.2)
mix('culasse',[C(149177,.40,.9,1.05,debut=.72,hp=300,chute=.3),C(386196,.06,.35,1.5,hp=1500,t=.03),C(386196,.07,.45,1.25,hp=1200,t=.20)],1.3,.8)
# touches : sec, rond, un peu cartoon ; la tête sonne plus haut et cristallin
for v in range(3):
    p=[1,1.06,.95][v]
    mix(f'touche{v}',[C(431439,.10,1.0,1.35*p,hp=250),C(348243,.09,.30,1.9*p,lp=900),T(.085,1180*p,620*p,.62),T(.04,2700*p,1700*p,.42,forme='tri'),C(183451,.03,.40,1.1,hp=2600)],1.5,.88)
mix('tete',[C(431439,.09,.75,1.6),C(255668,.42,.62,1.12,hp=700),C(255654,.40,.40,1.5,hp=700,t=.012),T(.09,1650,980,.7),C(183451,.05,.55,1.0,hp=2000),C(332362,.12,.38,1.8,lp=400)],1.5,.92)
mix('mort',[C(209393,.14,.9,1.0),C(332362,.30,.95,1.0,lp=260),C(255651,.55,.45,1.0,t=.05),C(255654,.55,.45,1.06,t=.12),C(255668,.75,.5,1.0,t=.19),T(.16,300,900,.35,t=.03,forme='tri'),T(.22,880,1320,.28,t=.19)],1.5,.95)
mix('bouclier',[C(417296,.42,.9,1.15,hp=500),C(255668,.30,.4,1.4),C(413219,.22,.6,1.2),T(.18,1900,300,.4,forme='tri')],1.6,.92)
mix('touchebouc',[C(255651,.12,.6,1.5,hp=900),C(431439,.08,.6,1.5),T(.07,1500,900,.55),T(.05,2600,2000,.2,forme='tri')],1.4,.8)
mix('lame0',[C(395264,.20,.85,1.45,hp=250),C(391952,.22,.9,1.15,hp=700)],1.3,.6);mix('lame1',[C(395265,.20,.85,1.35,hp=250),C(391952,.22,.9,1.0,hp=600)],1.3,.6);mix('lamelourde',[C(395266,.28,.85,1.05,hp=160),C(391952,.30,.9,.8,hp=400)],1.4,.75)
mix('entaille',[C(209393,.12,.95,1.1),C(183451,.06,.55,.9,hp=1200),C(413292,.05,.7,1.1,n=1),C(395264,.12,.5,1.8,hp=1500),C(332362,.14,.7,1.5,lp=300)],1.8,.92)
mix('raye',[C(386196,.30,.9,1.25,hp=700,chute=.8),C(267893,.25,.4,1.4,hp=1200)],1.3,.7)
mix('tour',[C(391952,.14,.9,1.7,hp=1500,att=.03,chute=.6)],1.1,.35);mix('attrape',[C(413292,.05,.8,1.3,n=2),C(386196,.05,.35,1.9,hp=2500)],1.2,.45);mix('cliquet',[C(386196,.045,.8,2.1,hp=2500),C(183451,.03,.5,1.3,hp=3000)],1.2,.45)
mix('impact0',[C(183451,.05,.8,.8,hp=400),C(417296,.10,.35,1.3,hp=900),C(431439,.06,.5,.8)],1.4,.7);mix('impact1',[C(183451,.05,.8,.95,hp=400,n=1),C(431439,.06,.6,.9)],1.4,.7)
