"""Écriture GLB minimale : géométries, os, points d'attache. Les textures sont servies à part en webp."""
import json,struct,numpy as np
def glb(path,meshes,joints=None,noeuds=None):
    """meshes: dict(nom,V,N,F,uv,W?,parent?,mat) ; joints: liste (nom,parent,pos locale,quat xyzw)"""
    B=bytearray();acc=[];bv=[]
    def add(a,t,target=None,mm=False,norm=False):
        a=np.ascontiguousarray(a); ct={'float32':5126,'uint32':5125,'uint16':5123,'uint8':5121,'int8':5120,'int16':5122}[a.dtype.name]
        while len(B)%4: B.append(0)
        v=dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes); 
        if target: v['target']=target
        B.extend(a.tobytes()); bv.append(v); d=dict(bufferView=len(bv)-1,componentType=ct,count=len(a),type=t)
        if norm: d['normalized']=True
        if mm: d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        acc.append(d); return len(acc)-1
    nodes=[];roots=[];skin=None;G=dict(asset=dict(version='2.0',generator='REYN v2'),scene=0)
    if joints:
        ids={}; IB=[];mats={}
        for n,p,t,q in joints:
            ids[n]=len(nodes); nodes.append(dict(name=n,translation=[float(x) for x in t],rotation=[float(x) for x in q])); x,y,z,w=q; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); M=np.eye(4);M[:3,:3]=R;M[:3,3]=t; M=mats[p]@M if p else M; mats[n]=M; IB.append(np.linalg.inv(M).T.ravel())
            if p: nodes[ids[p]].setdefault('children',[]).append(ids[n])
            else: roots.append(ids[n])
        skin=dict(joints=list(ids.values()),inverseBindMatrices=add(np.array(IB,np.float32),'MAT4'),skeleton=roots[0]); G['skins']=[skin]
    MA=[];ms=[]
    for m in meshes:
        if m['mat'] not in MA: MA.append(m['mat'])
        at=dict(POSITION=add(m['V'].astype(np.float32),'VEC3',34962,True)); 
        N=np.nan_to_num(m['N']).astype(float); ln=np.linalg.norm(N,axis=1); N[ln<1e-12]=[0,1,0]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; at['NORMAL']=add(N.astype(np.float32),'VEC3',34962)
        if m.get('uv') is not None: at['TEXCOORD_0']=add(m['uv'].astype(np.float32),'VEC2',34962)
        if m.get('W') is not None:
            W=m['W']; i=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,i,1); w/=w.sum(1)[:,None]; i[w<=0]=0; at['JOINTS_0']=add(i.astype(np.uint8),'VEC4',34962); at['WEIGHTS_0']=add(w.astype(np.float32),'VEC4',34962)
        F=np.asarray(m['F']).ravel(); F=F.astype(np.uint16 if len(m['V'])<65535 else np.uint32); pr=dict(attributes=at,indices=add(F,'SCALAR',34963),material=MA.index(m['mat'])); ms.append(dict(name=m['nom'],primitives=[pr])); n=dict(name=m['nom'],mesh=len(ms)-1)
        if m.get('W') is not None: n['skin']=0
        if m.get('t') is not None: n['translation']=[float(x) for x in m['t']]
        nodes.append(n); roots.append(len(nodes)-1)
    for k,t in (noeuds or {}).items(): nodes.append(dict(name=k,translation=[float(x) for x in t])); roots.append(len(nodes)-1)
    G.update(nodes=nodes,scenes=[dict(nodes=roots)],meshes=ms,accessors=acc,bufferViews=bv,materials=[dict(name=x) for x in MA],buffers=[dict(byteLength=len(B))])
    while len(B)%4: B.append(0)
    j=json.dumps(G,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    with open(path,'wb') as f: f.write(struct.pack('<III',0x46546C67,2,12+8+len(j)+8+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x4E4942)+bytes(B))
    return sum(len(m['F']) for m in meshes)
