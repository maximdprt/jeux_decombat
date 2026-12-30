import pickle,numpy as np,cv2,os
from glb import glb
D=pickle.load(open('main_tex.pkl','rb')); O='/home/claude/jeux_decombat/public/assets/v2'; os.makedirs(O,exist_ok=True)
jt=[('avant',None,(0,0,D['LA']),(0,0,0,1)),('main','avant',(0,0,-D['LA']),(0,0,0,1))]
for b,(a,t) in D['JH'].items():
    d,i=b.rsplit('_',1); p='main' if i=='01' else f'{d}_0{int(i)-1}'; o=np.zeros(3) if i=='01' else D['JH'][p][0]; jt.append((b,p,a-o,(0,0,0,1)))
assert [j[0] for j in jt]==D['os']
M=[]
for g in('peau','tissu'):
    L=[m for m in D['m'] if (m['nom']=='peau')==(g=='peau')]; n=0;V=[];N=[];F=[];W=[];U=[]
    for m in L: V.append(m['V']);N.append(m['N']);F.append(m['F']+n);W.append(m['W']);U.append(m['uv']);n+=len(m['V'])
    M.append(dict(nom=g,V=np.vstack(V),N=np.vstack(N),F=np.vstack(F),W=np.vstack(W),uv=np.vstack(U),mat=g))
print('triangles',glb(f'{O}/bras_Lumen.glb',M,jt)); c,o,n=D['tex']
for k,i,q in(('c',c,88),('orm',o[...,::-1],84),('n',n,90)): cv2.imwrite(f'{O}/bras_Lumen_{k}.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])
import json; json.dump({b:[(t-a).tolist(),a.tolist()] for b,(a,t) in D['JH'].items()},open(f'{O}/doigts.json','w'))
os.system(f'ls -la {O}')
