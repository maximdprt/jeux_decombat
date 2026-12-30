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
        F=d[f'f{i}'];c=d[f'p{i}'][F].mean(1)
        if a=='ar' and 'TT_checker' in n:                      # on enlève les verres : on vise vraiment à travers
            F=F[~(np.hypot(c[:,0]+.0002,c[:,1]-.0705)<.0118)]
        if a=='ar' and 'UpperReciever_0' in n:                 # et les organes de visée relevables, qui gênaient
            F=F[~((c[:,1]>.0315)&((c[:,2]>-.078)|(c[:,2]<-.425)))]
        for s,v in zip('pnuf',q((d[f'p{i}'],d[f'nn{i}'],d[f'uv{i}'],F))):T.append((f'{s}{i}',v))
    ecrit(a.replace('2',''),dict(p=P),T);print(P)
Z=np.load('/tmp/w/bras.npz');OS=json.load(open('/tmp/w/bras_os.json'));T=[]
for c in 'GD':
    w=Z[c+'_w'];ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww/=ww.sum(1,keepdims=True)
    for s,v in zip('pnuf',q((Z[c+'_p'],Z[c+'_n'],Z[c+'_uv'],Z[c+'_f']))):T.append((s+c,v))
    T+=[('i'+c,ix.astype(np.uint8).reshape(-1)),('w'+c,(ww*255).round().astype(np.uint8).reshape(-1))]
ecrit('bras',dict(os=OS,prises=json.load(open('/tmp/w/prises.json'))),T)
