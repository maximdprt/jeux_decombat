"""Ferme chaque doigt sur l'arme jusqu'au contact (champ d'épaisseur de l'arme), main droite et main de soutien."""
import pickle,numpy as np,json,glob
from scipy import ndimage as ndi
D=pickle.load(open('main.pkl','rb')); X,W,JH,os_=D['X'],D['W'],D['JH'],D['os']; DG=('thumb','index','middle','ring','pinky')
from atelier import normales
N=normales(X,D['F'])
def ax(k):
    d=JH[k][1]-JH[k][0]; d=d/np.linalg.norm(d); n=np.array([-.52,-.80,-.28]) if k.startswith('thumb') else np.array([-1.,0,0]); n=n-d*(n@d); n/=np.linalg.norm(n); f=np.cross(d,n); return f/np.linalg.norm(f),(np.array([0,0,1.]) if k.startswith('thumb') else np.array([1.,0,0]))
AX={k:ax(k) for k in JH}
def rod(a,t):
    K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def doigt(d,c):
    """sommets du doigt posé (repère main)"""
    R=np.eye(3);T=np.zeros(3); out=0; i0=os_.index(d+'_01'); w=W[:,i0:i0+3]; m=w.sum(1)>.55; ws=w[m]/w[m].sum(1)[:,None]; o=np.zeros((m.sum(),3)); P=[]
    for i in range(3):
        k=f'{d}_0{i+1}'; h=JH[k][0]; q=rod(AX[k][0],c[i]); 
        if i==0 and c[3]: q=rod(AX[k][1],c[3])@q
        # M' = M * T(h) q T(-h)
        T=T+R@(h-q@h); R=R@q; o+=ws[:,i:i+1]*(X[m]@R.T+T); P.append((R@JH[k][0]+T,R@JH[k][1]+T))
    return o,P,m
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def base(f,p):
    """repère main : doigts vers f, paume vers p"""
    f=f/np.linalg.norm(f); p=p-f*(p@f); p/=np.linalg.norm(p); t=np.cross(f,p); t=-t if np.linalg.norm(np.cross(t,f)-p)>.1 else t; return np.stack([-p,t,-f],1)
def quat(R):
    from scipy.spatial.transform import Rotation; return Rotation.from_matrix(R).as_quat().tolist()
class Champ:
    def __init__(s,A): s.E,s.s,s.g=A['E'],A['s'],A['g']; s.extra=[]
    def prof(s,P):
        px=P[:,2]/s.s+s.g[0]; py=s.g[1]-P[:,1]/s.s; e=ndi.map_coordinates(s.E,[py*2,px*2],order=1,mode='constant'); d=e-np.abs(P[:,0]); d=np.where(e<=1e-4,-1.,d)
        for y0,x0,x1,rx_,ry_ in s.extra: # manchon de pompe
            q=(P[:,2]>x0)&(P[:,2]<x1); dd=1-((np.abs(P[:,0])/rx_)**2.6+(np.abs(P[:,1]-y0)/ry_)**2.6)**(1/2.6); d=np.maximum(d,np.where(q,dd*rx_,-1))
        return d
def ferme(ch,Wp,R,dep,maxi,ouv=(0,0,0),pen=.0012,pas=.035):
    res={}
    for d in DG:
        c=np.array(dep[d],float); lim=maxi[d]
        f=lambda c:ch.prof(doigt(d,c)[0]@R.T+Wp).max()
        for i in(0,1,2):
            o=os_.index(d+'_01'); 
            while c[i]<lim[i]:
                n=c.copy();n[i]+=pas; V,P,m=doigt(d,n); w=W[m][:,o:o+3]; k=(w[:,i:].sum(1)>.6) # phalanges mues
                if ch.prof((V[k])@R.T+Wp).max()>pen: break
                c=n
        res[d]=[round(float(x),3) for x in c]
    return res
OUV={'thumb':[-.1,0,0,.0],'index':[0,.05,.05,.02],'middle':[0,.05,.05,0],'ring':[0,.05,.05,-.02],'pinky':[0,.05,.05,-.06]}
MAX={'thumb':[.9,.8,.7],'index':[1.35,1.5,1.0],'middle':[1.35,1.5,1.0],'ring':[1.4,1.5,1.0],'pinky':[1.45,1.45,1.0]}
pal=lambda y,z:X[(np.abs(X[:,1]-y)<.012)&(np.abs(X[:,2]-z)<.012)][:,0].min()
if __name__=='__main__':
    out={}; print('paume x',pal(.0,-.07),pal(.02,-.09))
    for fn in sorted(glob.glob('arme_*.pkl')):
        n=fn[5:-4]; A=pickle.load(open(fn,'rb')); ch=Champ(A); fam,fin=n.split('_'); c=A['c']; nd={k:np.array(v) for k,v in A['noeuds'].items()}; o={}
        th=dict(Pistolet=.30,Fusil=.42 if c.get('grip') else .80,Sniper=.42 if c.get('grip') else .5,Pompe=.12,Couteaux=1.25)[fam]
        # demi-épaisseur de la poignée sous le creux de la main
        psi=dict(Pistolet=-.42,Fusil=-.42,Sniper=-.42,Pompe=-.55,Couteaux=-.35)[fam]; axe=np.array([0,np.cos(th),-np.sin(th)]); R=rod(axe,psi)@rx(-th); web=np.array([-.022,.046,-.060]); web[0]=-.020; Wp=-(R@web)+np.array([.004,0,.004])
        if fam=='Pompe': Wp=Wp+[.012,.034,.022]
        if fam=='Couteaux': R=rod(np.array([0,.1,-1.])/np.hypot(1,.1),-.45)@rx(-1.42); Wp=-(R@np.array([-.034,.0,-.085]))
        pm=(W[:,1]>.9); dv=np.array([.5,0,.87]) if fam!='Couteaux' else np.array([.8,.6,0])
        if th>.7 and fam=='Fusil': dv=np.array([.95,.1,.3])
        for _ in range(90):
            if ch.prof(X[pm]@R.T+Wp).max()<.0028: break
            Wp=Wp+dv*.0008
        ec=0
        for e in np.arange(1.15,-.3,-.05):
            Vt,_,mt=doigt('thumb',[-.25,.05,.05,e]); kt=W[mt][:,os_.index('thumb_02'):os_.index('thumb_03')+1].sum(1)>.5
            if ch.prof(Vt[kt]@R.T+Wp).max()<.0015: ec=e; break
        dep=dict(OUV,thumb=[-.25,0,0,ec])
        ps=ferme(ch,Wp,R,dep,MAX)
        if fam=='Pompe': ps.update(index=[1.0,1.25,.6,0],middle=[1.05,1.3,.65,0],ring=[1.1,1.3,.65,0],pinky=[1.12,1.25,.65,0],thumb=[.2,.5,.4,0])
        if fam!='Pompe': ps['thumb']=dict(Pistolet=[-.05,.12,.1,.95],Fusil=[.05,.35,.3,.75],Sniper=[0,.3,.25,.85],Couteaux=[.2,.5,.4,.8])[fam]
        o['D']=dict(p=np.round(Wp,4).tolist(),q=np.round(quat(R),4).tolist(),pose=ps)
        if fam in('Fusil','Sniper','Pistolet'):
            dt=nd['detente']; best=None # index : repos le long du pontet, puis sur la détente
            for a in np.arange(0,1.0,.05):
                for b in np.arange(0,1.4,.06):
                    V,P,m=doigt('index',[a,b,b*.55,0]); q=np.array([P[2][1]*.7+P[2][0]*.3])@R.T+Wp; e=np.linalg.norm((q[0]-dt-[.004,0,.006])*[.8,1,1]); e+=max(0,ch.prof(V[(W[m][:,os_.index('index_03')]>.5)]@R.T+Wp).max()-.004)*3
                    if best is None or e<best[0]: best=(e,a,b)
            o['tir']=[round(best[1],3),round(best[2],3),round(best[2]*.55,3),0]; o['repos']=[.04,.12,.06,.30] if fam=='Pistolet' else [max(0,round(best[1]-.22,3)),.2,.1,.22]; o['D']['pose']['index']=o['repos']; o['err']=round(best[0],4); o['pouce']=round(float(ec),2)
        # main de soutien, résolue en miroir comme une main droite
        if fam!='Couteaux':
            s_=nd['soutien']
            if fam=='Pistolet':
                RL=rx(-.35)@base(np.array([-.62,-.05,-1.]),np.array([-1.,.12,.45])); WL=np.array([.066,-.060,.030])+0; pt=None
                ch2=Champ(A); 
                # enveloppe la main droite : épaisseur ajoutée
                ch2.E=np.where(ch.E>1e-4,ch.E+.0,0); ps=ferme(ch2,WL,RL,OUV,{k:[min(v[0],.95),min(v[1],1.0),.55] for k,v in MAX.items()},pen=-.013); o['G']=dict(p=WL.tolist(),q=np.round(quat(RL),4).tolist(),pose=ps)
            else:
                if fam=='Pompe':
                    x0,x1=c['pompe']; ym=(A['g'][1]-np.mean(c['canons']))*A['s']; hh=(abs(c['canons'][1]-c['canons'][0])/2+c['rc'])*A['s']; ch.extra=[(ym,(x0-A['g'][0])*A['s'],(x1-A['g'][0])*A['s'],c['rc']*A['s']+.009,hh+.007)]; r=hh+.007
                else:
                    zz=np.linspace(-.03,.03,7); yy=np.linspace(-.08,.08,161); r=max(-min([y for y in yy if ch.prof(np.array([[0,s_[1]+y,s_[2]+z]])).max()>0] or [-.02]) for z in zz)
                RL=base(np.array([-.72,.10,-.69]),np.array([-.28,1.,.0])); contact=np.array([-.006,s_[1]-r,s_[2]]); q=np.array([pal(.0,-.082)+.001,.004,-.085]); WL=contact-RL@q
                for _ in range(60):
                    if ch.prof(X[pm]@RL.T+WL).max()<.002: break
                    WL=WL-np.array([0,.0008,0])
                ps=ferme(ch,WL,RL,OUV,MAX); o['G']=dict(p=np.round(WL,4).tolist(),q=np.round(quat(RL),4).tolist(),pose=ps)
        out[n]=o
    json.dump(out,open('/home/claude/jeux_decombat/public/assets/v2/prises.json','w'),separators=(',',':'))
    for k in('Fusil_Cerisier','Pistolet_Cerisier','Pompe_Cerisier','Couteaux_Acier'): print(k,json.dumps(out[k]))
