import numpy as np,json,struct,cv2,sys
from scipy.sparse import csr_matrix
sys.argv=[sys.argv[0]]+sys.argv[1:];n=sys.argv[1];exec(open('/tmp/export_armes2.py').read().split("GR=")[0]);O='/home/claude/jeux_decombat/public/perso/'
d=np.load(f'/tmp/{n}_uv.npz');w=np.load(f'/tmp/{n}_w.npz',allow_pickle=True);J=json.load(open(f'/tmp/{n}_j.json'));N=[str(x) for x in w['noms']];W=w['w'].copy();Q=w['q'];G=w['g'];vi=d['vi']
C=cv2.imread(f'/tmp/{n}_c.png').astype(float)/255;uv=np.zeros((len(Q),2));uv[vi]=d['uv'];c=C[np.clip(((1-uv[:,1])*2048).astype(int),0,2047),np.clip((uv[:,0]*2048).astype(int),0,2047)]
i={k:N.index(k) for k in N};PL=json.load(open(f'/home/claude/jeux_decombat/outils/fiches/{n}.json'))
# voisinage, pour adoucir
e=np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]);A=csr_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(Q),len(Q)));A.data[:]=1;dg=np.asarray(A.sum(1)).ravel();L=lambda x,k:[x:=(x+(A@x)/(dg[:,None] if x.ndim>1 else dg))/2 for _ in range(k)][-1]
# le bas du manteau suit le bassin et un peu chaque cuisse, sans coller aux jambes
if False:
    rouge=((c[:,2]-c[:,1])>.10)&(c[:,1]<.36)&(Q[:,1]<1.12)&(Q[:,1]>.50)&(np.abs(Q[:,0])<.34);man=np.clip(L(rouge.astype(float),14)*1.7-.15,0,1)*(Q[:,1]<1.14)
    haut=1.05;bas=.50;k=np.clip((haut-Q[:,1])/(haut-bas),0,1);g=1/(1+np.exp(-Q[:,0]/.045));R=np.zeros_like(W);R[:,i['bassin']]=1-.78*k;R[:,i['cuisseG']]=.78*k*g;R[:,i['cuisseD']]=.78*k*(1-g);W=W*(1-man[:,None])+R*man[:,None];print('manteau',(man>.5).sum())
    # l'épaulière reste rigide sur le haut du bras et le buste
    ep=(Q[:,0]>.15)&(Q[:,1]>1.30)&(Q[:,1]<1.70);rg=np.zeros_like(W);rg[:,i['brasG']]=.55;rg[:,i['buste']]=.45;m=np.clip(L(ep.astype(float),6),0,1)[:,None]*np.clip((Q[:,0]-.17)/.06,0,1)[:,None];W=W*(1-m)+rg*m
W=L(W,3);W/=W.sum(1,keepdims=True)
# mains et avant-bras : seuls les points proches de l'os en dépendent ; le reste retourne au bassin
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1)
from scipy.sparse.csgraph import maximum_flow,breadth_first_order
# découpe bras / corps : coupe minimale, attirée par les creux du volume
Fn=np.cross(Q[G[:,1]]-Q[G[:,0]],Q[G[:,2]]-Q[G[:,0]]);Fn/=np.linalg.norm(Fn,axis=1,keepdims=True)+1e-12;ed={}
for t_,g_ in enumerate(G.tolist()):
    for a_,b_,c_ in((0,1,2),(1,2,0),(2,0,1)):ed.setdefault((min(g_[a_],g_[b_]),max(g_[a_],g_[b_])),[]).append((t_,g_[c_]))
EE=np.array(list(ed));cap_=np.zeros(len(EE))
for j_,(k_,l_) in enumerate(ed.items()):
    if len(l_)<2:cap_[j_]=.4;continue
    (t1,c1),(t2,c2)=l_[:2];v_=Q[c2]-Q[k_[0]];v_/=np.linalg.norm(v_)+1e-9;h_=Fn[t1]@v_;cap_[j_]=.05 if h_>.45 else .25 if h_>.2 else 1.        # creux marqué, creux, plat ou bosse
cap_*=np.clip(np.linalg.norm(Q[EE[:,0]]-Q[EE[:,1]],axis=1)/.012,.3,2.5);BRAS={}
cal=json.load(open(f'/tmp/{n}_cal.json'))
for s in 'DG':
    sg=-1 if s=='D' else 1;A_=np.array(J['bras'+s]);E_=np.array(J['avantbras'+s]);M=np.array(J['main'+s]);bx,by=PL['bout'][s];bx=(bx-cal['mx'])*cal['ex']+cal['cx'];by=(cal['y1']-by)*cal['ey']
    pr=(np.abs(Q[:,0]-bx)<.045)&(np.abs(Q[:,1]-by-.04)<.04);zz=Q[pr,2];bz=PL['bout'].get('z'+s)
    if bz is None:bz=np.clip(np.median(zz[np.abs(zz-M[2]-.05)<.13]) if (np.abs(zz-M[2]-.05)<.13).any() else M[2]+.04,M[2]-.04,M[2]+.13)
    BT=np.array([bx,by,bz]);dm=seg(Q,M,BT);da=np.minimum(np.minimum(seg(Q,E_,M),dm),seg(Q,A_+[0,-.10,0],E_));dt=np.minimum(np.minimum(seg(Q,E_,M),seg(Q,A_,E_))/PL['bout'].get('R',.17),dm/PL['bout'].get('Rm',.135))
    jb=np.minimum(seg(Q,J['cuisse'+s],J['tibia'+s]),seg(Q,J['bassin'],J['buste']));haut_=Q[:,1]<A_[1]-.13
    src=haut_&(da<PL['bout'].get('r1',.042))&(da<jb*.8);pui=haut_&~src&((dt>1)|(Q[:,0]*sg<PL['bout'].get('x',.10))|(jb<.05));nQ=len(Q);S_,T_=nQ,nQ+1;ci=np.maximum((cap_*200).astype(np.int32),1);v1,v2=EE[:,0],EE[:,1];ks=haut_[v1]&haut_[v2];big=10**7;a1,a2=np.where(src)[0],np.where(pui)[0]
    gr_=csr_matrix((np.r_[ci[ks],ci[ks],np.full(len(a1),big,np.int32),np.full(len(a2),big,np.int32)],(np.r_[v1[ks],v2[ks],np.full(len(a1),S_),a2],np.r_[v2[ks],v1[ks],a1,np.full(len(a2),T_)])),(nQ+2,nQ+2),dtype=np.int32);fl_=maximum_flow(gr_,S_,T_);rs=gr_-fl_.flow;rs.data[rs.data<0]=0;rs.eliminate_zeros();at=breadth_first_order(rs,S_,return_predecessors=False);reg=np.zeros(nQ+2,bool);reg[at]=True;reg=reg[:nQ]&haut_
    print(s,'poignet',M.round(3),'doigts',BT.round(3),'coupe',fl_.flow_value,'sommets',reg.sum(),'x',Q[reg][:,0].min().round(3),Q[reg][:,0].max().round(3));BRAS[s]=reg
    dehors=(~reg)&(Q[:,1]<A_[1]-.13)
    for k in('main'+s,'avantbras'+s,'bras'+s):
        x=W[:,i[k]]*dehors;W[:,i[k]]-=x;hb_=Q[:,1]>J['ventre'][1];W[:,i['buste']]+=x*hb_;W[:,i['bassin']]+=x*~hb_
    m=reg&(Q[:,1]<A_[1]-.16)
    x=W[m][:,[i['bras'+s],i['avantbras'+s]]]+1e-6;W[m]=0;W[np.ix_(m,[i['bras'+s],i['avantbras'+s]])]=x/x.sum(1,keepdims=True)
    m=reg&(Q[:,1]<M[1]-.01);W[m]=0;W[m,i['main'+s]]=1
    m=reg&(Q[:,1]>=M[1]-.01)&(Q[:,1]<E_[1]-.06);t=np.clip((Q[m,1]-M[1]+.01)/.05,0,1);W[m]=0;W[m,i['avantbras'+s]]=t;W[m,i['main'+s]]=1-t
if PL.get('epaule'):                                                 # le torse ne suit pas le bras
    for s in 'DG':
        sg=-1 if s=='D' else 1;ax_=abs(J['bras'+s][0]);t=np.clip((Q[:,0]*sg-ax_+PL['epaule'])/PL['epaule'],0,1);t=t*t*(3-2*t)
        for k in('bras'+s,'avantbras'+s):x=W[:,i[k]]*(1-t);W[:,i[k]]-=x;W[:,i['buste']]+=x
for r in PL.get('rigide',[]):                                            # pièces qui ne plient jamais : boîte [x0,x1,y0,y1,z0,z1], os
    b_=r['b'];ax=np.abs(Q[:,0]) if r.get('sym') else Q[:,0];m=(ax>b_[0])&(ax<b_[1])&(Q[:,1]>b_[2])&(Q[:,1]<b_[3])&(Q[:,2]>b_[4])&(Q[:,2]<b_[5]);m&=(L(((c[:,2]-c[:,0])>r['vif']).astype(float),4)>.5) &~BRAS['D']&~BRAS['G'] if 'vif' in r else True;m&=(L((c.mean(1)<r['noir']).astype(float),4)>.5)&~BRAS['D']&~BRAS['G'] if 'noir' in r else True;W[m]=0;W[m,i[r['os']]]=1;print('rigide',r['os'],m.sum())
if 'derriere' in PL:
    q_=PL['derriere'];m=(Q[:,1]>q_['ymin'])&(Q[:,2]-Q[:,0]*q_['k']<q_['w']+np.maximum(Q[:,1]-q_['y0'],0)*q_['p'])&~BRAS['D']&~BRAS['G'];t=np.clip((Q[m,1]-1.44)/.14,0,1);W[m]=0;W[m,i['tete']]=t;W[m,i['buste']]=1-t;print('chevelure',m.sum())
W/=W.sum(1,keepdims=True);ix=np.argsort(-W,1)[:,:4];ww=np.take_along_axis(W,ix,1);ww/=ww.sum(1,keepdims=True)
fa=d['f'];garde=np.ones(len(fa),bool)
for s_ in 'DG':
    lb=BRAS[s_][vi][fa];bas_=Q[vi][fa][:,:,1].max(1)<J['bras'+s_][1]-.15;garde&=~((lb.sum(1)>0)&(lb.sum(1)<3)&bas_)
# posture d'épreuve : bras levés vers l'avant, jambes en course ; ce qui se déchire en ruban est coupé
def Rx(a):c_,s_=np.cos(np.radians(a)),np.sin(np.radians(a));return np.array([[1,0,0],[0,c_,-s_],[0,s_,c_]])
def Rz(a):c_,s_=np.cos(np.radians(a)),np.sin(np.radians(a));return np.array([[c_,-s_,0],[s_,c_,0],[0,0,1]])
def plie(rot):
    M_={}
    for k,(pa,*_) in PL['os'].items():
        r_=rot.get(k,np.eye(3));p_=np.array(J[k])
        if pa is None:M_[k]=(r_,p_-r_@p_)
        else:Rp,tp=M_[pa];R_=Rp@r_;M_[k]=(R_,Rp@p_+tp-R_@p_)
    return sum(W[:,i[k]][:,None]*(Q@R_.T+t_) for k,(R_,t_) in M_.items())
def etire(X_):
    g_=vi[fa];return np.max([np.linalg.norm(X_[g_[:,a_]]-X_[g_[:,b_]],axis=1)/(np.linalg.norm(Q[g_[:,a_]]-Q[g_[:,b_]],axis=1)+.004) for a_,b_ in((0,1),(1,2),(2,0))],axis=0)
et=np.maximum(etire(plie({'brasD':Rx(-50)@Rz(-10),'avantbrasD':Rx(-75),'brasG':Rx(-60)@Rz(10),'avantbrasG':Rx(-50),'cuisseD':Rx(-40),'tibiaD':Rx(30),'cuisseG':Rx(35),'tibiaG':Rx(45)})),etire(plie({'brasD':Rx(-30),'avantbrasD':Rx(-95),'brasG':Rx(-75),'avantbrasG':Rx(-30),'cuisseG':Rx(-45),'tibiaG':Rx(40),'cuisseD':Rx(35),'tibiaD':Rx(40)})));print('étirement >4.5 :',(et>4.5).sum());garde&=et<4.5
print('triangles étirés retirés',(~garde).sum());
from scipy.sparse.csgraph import connected_components
f2=vi[fa[garde]];e2=np.concatenate([f2[:,[0,1]],f2[:,[1,2]]]);nc,lab=connected_components(csr_matrix((np.ones(len(e2)),(e2[:,0],e2[:,1])),(len(Q),len(Q))),directed=False);lf=lab[f2[:,0]];ta=np.bincount(lf,minlength=nc);AW=W[:,[i[k+s_] for s_ in 'DG' for k in('main','avantbras')]].sum(1);ma=np.bincount(lf,AW[f2].mean(1),minlength=nc)/np.maximum(ta,1);dm_=np.array([np.bincount(lab[vi[fa[garde]][:,0]],minlength=nc)]).ravel();fx=np.zeros(len(Q));fx[[m_ for m_ in range(len(Q)) if any(W[m_,i[r['os']]]==1 for r in PL.get('rigide',[]))]]=1;fr=np.bincount(lf,fx[f2].mean(1),minlength=nc)/np.maximum(ta,1);ok2=(ta[lf]>1500)|(fr[lf]>.9)|((ma[lf]>.6)&(ta[lf]>90));print('morceaux flottants retirés',(~ok2).sum(),'gardés',ta[ta>260]);d=dict(d);d['f']=fa[garde][ok2]
def bouche(f_):
    g_=vi[f_];cp={}
    for t_ in range(len(g_)):
        for a_,b_ in((0,1),(1,2),(2,0)):
            k_=(g_[t_,b_],g_[t_,a_]);cp[(g_[t_,a_],g_[t_,b_])]=f_[t_,a_]
    vus={k_:v_ for k_,v_ in cp.items() if (k_[1],k_[0]) not in cp};suiv={}
    for (x_,y_),rv in vus.items():suiv.setdefault(x_,[]).append((y_,rv))
    P_,N_,U_,V_,F_=[],[],[],[],[];n0=len(d['p']);nb=0
    while suiv:
        x0=next(iter(suiv));c_=[];x_=x0
        while x_ in suiv:
            y_,rv=suiv[x_].pop()
            if not suiv[x_]:del suiv[x_]
            c_.append((x_,rv));x_=y_
            if x_==x0:break
        if len(c_)<3 or x_!=x0:continue
        id_=[k_ for k_,_ in c_];cen=Q[id_].mean(0);u_=d['uv'][c_[0][1]];ray=np.linalg.norm(Q[id_]-cen,axis=1).max()
        if ray>.16:continue
        b0=n0+len(P_);wv=[k_ for k_ in id_];nn=np.zeros(3)
        for k_ in range(len(id_)):nn+=np.cross(Q[id_[(k_+1)%len(id_)]]-cen,Q[id_[k_]]-cen)
        nn/=np.linalg.norm(nn)+1e-9;nb+=1
        for k_ in id_:P_.append(Q[k_]);N_.append(nn);U_.append(u_);V_.append(k_)
        P_.append(cen+nn*.25*ray);N_.append(nn);U_.append(u_);V_.append(id_[0])
        for k_ in range(len(id_)):F_.append([b0+(k_+1)%len(id_),b0+k_,b0+len(id_)])
    print('trous bouchés',nb,len(F_));return P_,N_,U_,V_,F_
P_,N_,U_,V_,F_=bouche(d['f'])
if F_:
    d['p']=np.r_[d['p'],P_];d['n']=np.r_[d['n'],N_];d['uv']=np.r_[d['uv'],U_];vi=np.r_[vi,V_];d['f']=np.r_[d['f'],F_]

fi=json.load(open(f'/home/claude/jeux_decombat/outils/fiches/{n}.json'))['os']
T=[(s+'0',v) for s,v in zip('pnuf',q((d['p'],d['n'],d['uv'],d['f'])))]+[('i0',ix[vi].astype(np.uint8).reshape(-1)),('w0',(ww[vi]*255).round().astype(np.uint8).reshape(-1))]
ecrit(n,dict(os={k:dict(parent=fi[k][0],p=J[k]) for k in N},taille=float(d['p'][:,1].max())),T)
cv2.imwrite(O+n+'_c.webp',cv2.imread(f'/tmp/{n}_c.png'),[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite(O+n+'_r.webp',cv2.resize(cv2.imread(f'/tmp/{n}_r.png'),(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,84])

cv2.imwrite(O+n+'_n.webp',cv2.imread(f'/tmp/{n}_n.png'),[cv2.IMWRITE_WEBP_QUALITY,90])
np.savez(f'/tmp/{n}_fin.npz',p=d['p'],f=d['f'],w=W[vi],noms=N,uv=d['uv'],pose=plie({'brasD':Rx(-30),'avantbrasD':Rx(-95),'brasG':Rx(-75),'avantbrasG':Rx(-30),'cuisseG':Rx(-45),'tibiaG':Rx(40),'cuisseD':Rx(35),'tibiaD':Rx(40)})[vi])
