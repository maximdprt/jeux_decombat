import numpy as np,json,struct,cv2,sys
from scipy.sparse import csr_matrix
sys.argv=[sys.argv[0]]+sys.argv[1:];n=sys.argv[1];exec(open('/tmp/export_armes.py').read().split("GR=")[0]);O='/home/claude/jeux_decombat/public/perso/'
d=np.load(f'/tmp/{n}_uv.npz');w=np.load(f'/tmp/{n}_w.npz',allow_pickle=True);J=json.load(open(f'/tmp/{n}_j.json'));N=[str(x) for x in w['noms']];W=w['w'].copy();Q=w['q'];G=w['g'];vi=d['vi']
C=cv2.imread(f'/tmp/{n}_c.png').astype(float)/255;uv=np.zeros((len(Q),2));uv[vi]=d['uv'];c=C[np.clip(((1-uv[:,1])*2048).astype(int),0,2047),np.clip((uv[:,0]*2048).astype(int),0,2047)]
i={k:N.index(k) for k in N}
# voisinage, pour adoucir
e=np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]);A=csr_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(Q),len(Q)));A.data[:]=1;dg=np.asarray(A.sum(1)).ravel();L=lambda x,k:[x:=(x+(A@x)/(dg[:,None] if x.ndim>1 else dg))/2 for _ in range(k)][-1]
# le bas du manteau suit le bassin et un peu chaque cuisse, sans coller aux jambes
if n=='rivet':
    rouge=((c[:,2]-c[:,1])>.10)&(c[:,1]<.36)&(Q[:,1]<1.12)&(Q[:,1]>.50)&(np.abs(Q[:,0])<.34);man=np.clip(L(rouge.astype(float),14)*1.7-.15,0,1)*(Q[:,1]<1.14)
    haut=1.05;bas=.50;k=np.clip((haut-Q[:,1])/(haut-bas),0,1);g=1/(1+np.exp(-Q[:,0]/.045));R=np.zeros_like(W);R[:,i['bassin']]=1-.78*k;R[:,i['cuisseG']]=.78*k*g;R[:,i['cuisseD']]=.78*k*(1-g);W=W*(1-man[:,None])+R*man[:,None];print('manteau',(man>.5).sum())
    # l'épaulière reste rigide sur le haut du bras et le buste
    ep=(Q[:,0]>.15)&(Q[:,1]>1.30)&(Q[:,1]<1.70);rg=np.zeros_like(W);rg[:,i['brasG']]=.55;rg[:,i['buste']]=.45;m=np.clip(L(ep.astype(float),6),0,1)[:,None]*np.clip((Q[:,0]-.17)/.06,0,1)[:,None];W=W*(1-m)+rg*m
W=L(W,3);W/=W.sum(1,keepdims=True)
# mains et avant-bras : seuls les points proches de l'os en dépendent ; le reste retourne au bassin
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1)
SEUIL=dict(rivet=([.80,.84,1.0,1.06,1.14,1.19,1.25],[.272,.262,.25,.225,.22,.19,.185]))[n]
for s in 'DG':
    M=np.array(J['main'+s]);E_=np.array(J['avantbras'+s]);dm=seg(Q,M+[0,-.02,0],M+[0,-.15,.045]);da=np.minimum(seg(Q,E_,M),dm);sg=-1 if s=='D' else 1
    permis=(np.where(Q[:,1]<M[1],dm<.12,da<.135))&(Q[:,0]*sg>np.interp(Q[:,1],SEUIL[0],SEUIL[1]))&(Q[:,1]<E_[1]+.05);r=rouge if n=='rivet' else np.zeros(len(Q),bool);permis=(Q[:,0]*sg>np.interp(Q[:,1],SEUIL[0],SEUIL[1]))&(Q[:,1]>.79*M[1]/1.027)&(Q[:,1]<E_[1]+.05)
    reg=permis.copy();nb=0
    while reg.sum()!=nb:nb=reg.sum();reg=reg|((A@reg.astype(float))>0)&permis
    gl=L(reg.astype(float),2);print('bras',s,nb,'largeur',Q[reg][:,0].min().round(3),Q[reg][:,0].max().round(3),'z',Q[reg][:,2].min().round(3),Q[reg][:,2].max().round(3))
    dehors=(~reg)&(Q[:,1]<E_[1]+.02)
    for k in('main'+s,'avantbras'+s,'bras'+s):
        x=W[:,i[k]]*dehors;W[:,i[k]]-=x;W[:,i['bassin']]+=x
    m=reg&(Q[:,1]<M[1]-.01);W[m]=0;W[m,i['main'+s]]=1
    m=reg&(Q[:,1]>=M[1]-.01)&(Q[:,1]<E_[1]-.06);t=np.clip((Q[m,1]-M[1]+.01)/.05,0,1);W[m]=0;W[m,i['avantbras'+s]]=t;W[m,i['main'+s]]=1-t
W/=W.sum(1,keepdims=True);ix=np.argsort(-W,1)[:,:4];ww=np.take_along_axis(W,ix,1);ww/=ww.sum(1,keepdims=True)
fi=json.load(open(f'/home/claude/jeux_decombat/outils/fiches/{n}.json'))['os']
T=[(s+'0',v) for s,v in zip('pnuf',q((d['p'],d['n'],d['uv'],d['f'])))]+[('i0',ix[vi].astype(np.uint8).reshape(-1)),('w0',(ww[vi]*255).round().astype(np.uint8).reshape(-1))]
ecrit(n+'_3d',dict(os={k:dict(parent=fi[k][0],p=J[k]) for k in N},taille=float(d['p'][:,1].max())),T)
cv2.imwrite(O+n+'_3d_c.webp',cv2.imread(f'/tmp/{n}_c.png'),[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite(O+n+'_3d_r.webp',cv2.resize(cv2.imread(f'/tmp/{n}_r.png'),(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,84])
