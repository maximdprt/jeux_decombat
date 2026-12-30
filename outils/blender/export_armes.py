import numpy as np,json,struct,cv2,os
O='/home/claude/jeux_decombat/public/armes/';os.makedirs(O,exist_ok=True)
def ecrit(nom,entete,tabs):
    buf=b'';e=[]
    for n,a in tabs:
        while len(buf)%4:buf+=b'\0'
        e.append([n,str(a.dtype),len(buf),a.size]);buf+=a.tobytes()
    entete['t']=e;j=json.dumps(entete,separators=(',',':')).encode();j+=b' '*((4-len(j)%4)%4);open(O+nom+'.bin','wb').write(struct.pack('<I',len(j))+j+buf);print(nom,(len(buf)+len(j))//1024,'Ko')
def q(d):return [d[0].astype(np.float32).reshape(-1),(np.clip(d[1],-1,1)*127).round().astype(np.int8).reshape(-1),d[2].astype(np.float32).reshape(-1),d[3].astype(np.uint16 if len(d[0])<65536 else np.uint32).reshape(-1)]
GR={'ar':{'corps':['UpperReciever_0','None.002'],'chargeur':['None.003'],'viseur':['TT_checker']},'pistolet':{'corps':['frame','catch_','decocking','slidecatch','barrel'],'culasse':['slide_p229','Lslide'],'detente':['trigger'],'marteau':['hammer'],'chargeur':['L_mag','rounds']},'karambit2':{'corps':['karambit']}}
MT={'UpperReciever':0,'None.002':1,'None.003':2,'TT_checker_1024x1024_UV_GRID.001':3}
for a,g in GR.items():
    d=np.load(f'/tmp/w/{a}.npz');P=[];T=[]
    for i,n in enumerate(d['noms']):
        n=str(n);gr=next((k for k,l in g.items() if any(x in n for x in l) and not(k=='corps' and 'Lslide' in n)),'corps');P.append(dict(g=gr,m=MT.get(str(d['mats'][i]),0)))
        for s,v in zip('pnuf',q((d[f'p{i}'],d[f'nn{i}'],d[f'uv{i}'],d[f'f{i}']))):T.append((f'{s}{i}',v))
    ecrit(a.replace('2',''),dict(p=P),T);print(P)
Z=np.load('/tmp/w/bras.npz');OS=json.load(open('/tmp/w/bras_os.json'));T=[]
for c in 'GD':
    w=Z[c+'_w'];ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww/=ww.sum(1,keepdims=True)
    for s,v in zip('pnuf',q((Z[c+'_p'],Z[c+'_n'],Z[c+'_uv'],Z[c+'_f']))):T.append((s+c,v))
    T+=[('i'+c,ix.astype(np.uint8).reshape(-1)),('w'+c,(ww*255).round().astype(np.uint8).reshape(-1))]
ecrit('bras',dict(os=OS,prises=json.load(open('/tmp/w/prises.json'))),T)
def tex(src,dst,t,q=86,f=None):
    i=cv2.imread(src,cv2.IMREAD_COLOR);i=cv2.resize(i,(t,t),interpolation=cv2.INTER_AREA);i=f(i) if f else i;cv2.imwrite(O+dst+'.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])
for s,k in (('c','c'),('n','n'),('r','r')):tex(f'/tmp/w/bras_{s}.png',f'bras_{k}',2048 if s!='r' else 1024,84)
B='/tmp/lib/obj/t_'
for i in range(4):
    for k,s in ((0,'c'),(1,'r'),(2,'n')):
        f=B+f'429b6ef8_{i*3+k}.'+('jpeg' if k==0 else 'png');tex(f,f'ar{i}_{s}',1024 if i<2 else 512)
for n,u in(('pistolet','d95901bd'),('karambit','dfd7606f')):
    for k,s in((0,'c'),(1,'r'),(2,'n')):tex(B+f'{u}_{k}.png',f'{n}0_{s}',1024 if n=='pistolet' else 512)
