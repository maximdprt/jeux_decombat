import bpy,numpy as np,gzip,json,cv2,scipy.ndimage as nd
bpy.ops.wm.open_mainfile(filepath='/tmp/mar/marina_lm.blend');Lm=np.load('/tmp/mar/lum.npz');D='/home/claude/jeux_decombat/public/marina/';H={'m':[]};B=b''
import os;os.makedirs(D,exist_ok=True)
def ajoute(a):
    global B
    while len(B)%4:B+=b'\0'
    o=len(B);B+=a.tobytes();return o
LU=np.load('/tmp/mar/lm.npy');kk=LU.sum(2)>0;gg=np.log1p(LU*4).astype(np.float32);gg=cv2.bilateralFilter(gg,5,.5,2);gg=cv2.bilateralFilter(gg,17,.22,6);bb=np.expm1(gg)/4;ii=nd.distance_transform_edt(~kk,return_distances=False,return_indices=True);LU=bb[ii[0],ii[1]]
def lire(o):
    me=o.data;n=len(me.loops);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);vi=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',vi);p=co[vi][:,[0,2,1]]*[1,1,-1];no=np.empty(n*3,np.float32);me.corner_normals.foreach_get('vector',no);return p,no.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
from scipy.spatial import cKDTree
DP=[];DL=[]                                                      # points bien éclairés, qui servent à corriger les coins enfouis
for o in bpy.context.scene.objects:
    if 'm' not in o or o['m'] in('feuille','loin','verre'):continue
    p,no=lire(o)
    if o['lm']:
        me=o.data;u=np.empty(len(p)*2,np.float32);me.uv_layers['lm'].data.foreach_get('uv',u);u=u.reshape(-1,2);lt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',lt);f=np.repeat(np.arange(len(lt)),lt);mo=lambda a:np.stack([np.bincount(f,a[:,i])/lt for i in range(a.shape[1])],1);pc,nc,uc=mo(p),mo(no),mo(u)
        for w in(0,.5):
            pp=p*(1-w)+pc[f]*w;uu=u*(1-w)+uc[f]*w
            if w==0:pp,uu,nn=pc,uc,nc
            else:nn=no
            l=LU[np.clip(((1-uu[:,1])*2048).astype(int),0,2047),np.clip((uu[:,0]*2048).astype(int),0,2047)];DP.append(np.concatenate([pp,nn*1.6],1));DL.append(l)
    else:l=Lm[o.name];DP.append(np.concatenate([p,no*1.6],1)[::3]);DL.append(l[::3])
DP=np.concatenate(DP);DL=np.concatenate(DL);ok=DL.mean(1)>.10;DP,DL=DP[ok],DL[ok];ARB=cKDTree(DP);print('repères de lumière',len(DP))
for o in bpy.context.scene.objects:
    if 'm' not in o:continue
    me=o.data;me.calc_loop_triangles();n=len(me.loops);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);vi=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',vi);p=co[vi][:,[0,2,1]]*[1,1,-1]
    no=np.empty(n*3,np.float32);me.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
    def uv(k):x=np.empty(n*2,np.float32);me.uv_layers[k].data.foreach_get('uv',x);return x.reshape(-1,2)
    ca=me.color_attributes['Col'];c=np.empty(n*4,np.float32);ca.data.foreach_get('color',c);c=c.reshape(-1,4)[:,:3];m=o['m']
    if m=='feuille':v=(c[:,1]>c[:,0])&(c[:,1]>c[:,2]);c=c.copy();c[v]=c[v]*np.array([1.75,1.22,.62])
    lo=p.min(0);et=np.maximum(p.max(0)-lo,1e-6);A=[('position',np.round((p-lo)/et*65535).astype(np.uint16)),('color',np.round(np.sqrt(np.clip(c,0,1))*255).astype(np.uint8))]
    if m!='loin':A.append(('normal',np.round(no*127).astype(np.int8)))
    if m in('pave','pierre','peint'):A.append(('uv',uv('UVMap').astype(np.float16)))
    if o['lm']:u=uv('lm').copy();u[:,1]=1-u[:,1];A.append(('uv1',np.round(np.clip(u,0,1)*65535).astype(np.uint16)))
    elif o.name in Lm.files:
        l=Lm[o.name].copy();tri=np.empty(len(me.polygons)*1,np.int32);me.polygons.foreach_get('loop_total',tri);fa=np.repeat(np.arange(len(tri)),tri)
        # moyenne des coins qui partagent la même position et la même normale
        k=np.concatenate([np.round(p*200).astype(np.int64),np.round(no*6).astype(np.int64)],1) if m!='feuille' else np.stack([fa],1);_,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel();q=np.bincount(inv).astype(np.float32);l=np.stack([np.bincount(inv,l[:,i])/q for i in range(3)],1)[inv]
        if m!='feuille':
            som=l.mean(1)<.10;_,j=ARB.query(np.concatenate([p[som],no[som]*1.6],1),k=6);l[som]=DL[j].mean(1)*.86;print('coins corrigés',som.mean().round(3))
        A.append(('lum',np.round(np.sqrt(np.clip(l/2,0,1))*255).astype(np.uint8)))
    tl=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',tl)
    br=np.concatenate([np.ascontiguousarray(a).view(np.uint8).reshape(n,-1) for _,a in A],1);br=np.concatenate([br,np.zeros((n,-br.shape[1]%8),np.uint8)],1);u,ix,inv=np.unique(br.view([('',np.uint8)]*br.shape[1]).ravel(),return_index=True,return_inverse=True);idx=inv.ravel()[tl]
    # ordre d'apparition, plus compact et plus rapide à dessiner
    un,fi=np.unique(idx,return_index=True);ordre=un[np.argsort(fi)];ren=np.empty(len(u),np.int64);ren[ordre]=np.arange(len(ordre));idx=ren[idx].astype(np.uint32);ix=ix[ordre]
    e=dict(n=o.name,m=m,lm=int(o['lm']),lo=lo.tolist(),et=et.tolist(),nv=len(ix),ni=len(idx),i=ajoute(idx),a={})
    for k,a in A:
        a=a[ix]
        if a.dtype!=np.float16 and a.shape[1]==3:a=np.concatenate([a,np.zeros((len(a),1),a.dtype)],1)
        e['a'][k]=[ajoute(np.ascontiguousarray(a)),str(a.dtype),a.shape[1]]
    H['m'].append(e);print(o.name,len(ix),len(idx)//3)
h=json.dumps(H).encode();h+=b' '*(-len(h)%4);z=gzip.compress(np.uint32(len(h)).tobytes()+h+B,9);open(D+'decor.bin','wb').write(z);print('décor',len(z)//1024,'Ko')
b=LU;c=np.sqrt(np.clip(b/2,0,1));cv2.imwrite(D+'lumiere.webp',(c[...,::-1]*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,92])
for n,q in(('pave',90),('pierre',88),('stuc',80),('ciel',90)):cv2.imwrite(D+n+'.webp',cv2.imread(f'/tmp/mar/{n}.png'),[cv2.IMWRITE_WEBP_QUALITY,q])
os.system('ls -la '+D)
