import numpy as np,json,struct,cv2,os
O='/home/claude/jeux_decombat/public/armes/';os.makedirs(O,exist_ok=True)
def ecrit(nom,entete,tabs):
    buf=b'';e=[]
    for n,a in tabs:
        while len(buf)%4:buf+=b'\0'
        e.append([n,str(a.dtype),len(buf),a.size]);buf+=a.tobytes()
    entete['t']=e;j=json.dumps(entete,separators=(',',':')).encode();j+=b' '*((4-len(j)%4)%4);open(O+nom+'.bin','wb').write(struct.pack('<I',len(j))+j+buf);print(nom,(len(buf)+len(j))//1024,'Ko')
def q(d):return [d[0].astype(np.float32).reshape(-1),(np.clip(d[1],-1,1)*127).round().astype(np.int8).reshape(-1),d[2].astype(np.float32).reshape(-1),d[3].astype(np.uint16 if len(d[0])<65536 else np.uint32).reshape(-1)]

for a in('reyn','pist','pompe','sniper','kara','chasse','papillon','kunai'):
    d=np.load(f'/tmp/w/{a}.npz');T=[];P=[]
    for i,n in enumerate(d['noms']):
        P.append(dict(g=str(n),m=0))
        for s,v in zip('pnuf',q((d[f'p{i}'],d[f'nn{i}'],d[f'uv{i}'],d[f'f{i}']))):T.append((f'{s}{i}',v))
    ecrit(a,dict(p=P),T)
Z=np.load('/tmp/w/bras_da.npz');OS=json.load(open('/tmp/w/bras_os.json'));T=[]
for c in 'GD':
    w=Z[c+'_w'];ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww/=ww.sum(1,keepdims=True)
    for s,v in zip('pnuf',q((Z[c+'_p'],Z[c+'_n'],Z[c+'_uv'],Z[c+'_f']))):T.append((s+c,v))
    T+=[('i'+c,ix.astype(np.uint8).reshape(-1)),('w'+c,(ww*255).round().astype(np.uint8).reshape(-1))]
ecrit('bras_da',dict(os=OS,prises=json.load(open('/tmp/w/prises_da.json'))),T)

W=lambda n,s,t,k:cv2.imwrite(O+n+'.webp',cv2.resize(cv2.imread('/tmp/w/'+s+'.png'),(t,t),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,k])
W('reyn_c','reyn_c',2048,90);W('reyn_r','reyn_r',1024,82)
for a in('pist','pompe','sniper','kara','chasse','papillon','kunai'):W(a+'_c',a+'_c',1024,90);W(a+'_r',a+'_r',512,82)
W('bras_da_n','bras_da_n',1024,88)
for n in('iris','reyn','rivet'):W(f'bras_{n}_c',f'bras_{n}_c',2048,88);W(f'bras_{n}_r',f'bras_{n}_r',1024,80)
