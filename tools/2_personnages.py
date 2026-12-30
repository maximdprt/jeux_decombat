"""Blender (module bpy) : sculpte, rigge et exporte les 10 personnages depuis les vues détourées.
python3 2_personnages.py CUT SORTIE [Nom]"""
import sys,os,json,math,cv2,numpy as np,bpy
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
cut,out=sys.argv[1:3]; only=sys.argv[3:] ; os.makedirs(out,exist_ok=True)
H=1.80; G=8  # taille cible en m, pas de grille en px
# points d'articulation en % de l'image de face : epaule, coude, poignet, bout de main (G puis D ecran), bassin, genou, cheville
D=dict(ra=6.5,rl=7.5,hem=0,cloth=[])
J={
'Lumen':dict(a=[(37,18),(31,31),(26,43),(27,53)],b=[(62,18),(68,31),(71,43),(70,53)],hip=(42,58,50),kn=(37,61,65),an=(32,61,84),ra=11,hem=57),
'Nacre':dict(a=[(40,19),(32,32),(30,45),(30,53)],b=[(62,19),(68,32),(69,45),(69,53)],hip=(44,56,46),kn=(39,59,64),an=(34,62,86),ra=8.5),
'Iris':dict(a=[(38,20),(31,33),(27,44),(29,54)],b=[(58,20),(64,33),(68,45),(68,54)],hip=(42,57,46),kn=(35,57,64),an=(31,60,86),ra=5.5,cloth=[[(59,19),(67,20),(74,38),(97,88),(97,91),(64,91),(63,66),(66,56),(72,55),(72,45),(68,37),(63,27)]]),
'Sirocco':dict(a=[(36,20),(29,31),(25,43),(26,53)],b=[(64,20),(69,31),(72,43),(72,53)],hip=(42,58,48),kn=(33,57,65),an=(32,59,86),ra=6,rl=9,cloth=[[(66,10),(100,7),(100,37),(88,37),(77,26),(71,20),(66,17)]]),
'Sonar':dict(a=[(40,20),(33,34),(28,46),(29,55)],b=[(58,20),(64,34),(69,46),(69,55)],hip=(42,57,47),kn=(36,58,64),an=(32,59,84),ra=6),
'Rivet':dict(a=[(36,20),(27,32),(23,43),(24,54)],b=[(62,20),(70,32),(73,43),(73,54)],hip=(41,58,50),kn=(34,61,73),an=(31,61,84),ra=8,hem=69),
'Prisme':dict(a=[(38,20),(32,31),(29,44),(29,54)],b=[(62,20),(67,31),(71,44),(69,54)],hip=(42,57,50),kn=(38,58,66),an=(34,61,86),ra=6.2,hem=78),
'Mue':dict(a=[(38,20),(31,33),(27,44),(27,54)],b=[(61,20),(66,33),(68,44),(68,54)],hip=(43,57,47),kn=(37,57,65),an=(33,61,86),ra=6.5,cloth=[[(24,55),(33,57),(33,66),(28,80),(18,94),(8,86),(9,68)],[(63,52),(75,55),(90,80),(78,93),(66,72),(63,62)]]),
'Sourdine':dict(a=[(37,20),(31,33),(29,44),(29,54)],b=[(62,20),(69,33),(70,44),(72,54)],hip=(42,58,47),kn=(37,58,65),an=(33,61,86),ra=8),
'Trame':dict(a=[(38,20),(30,33),(27,45),(28,55)],b=[(62,20),(67,33),(70,45),(71,55)],hip=(42,59,48),kn=(36,58,66),an=(31,61,86),ra=6.2)}
HAIR={'Sonar':(.045,.62),'Nacre':(.03,.52),'Sourdine':(.05,.66)}

def seg(p,a,b):
    ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-(a+t[...,None]*ab),axis=-1),t
def poisson(m):
    idx=-np.ones(m.shape,int); ys,xs=np.nonzero(m); idx[ys,xs]=range(len(ys)); n=len(ys)
    r=[np.arange(n)];c=[np.arange(n)];v=[np.full(n,4.)]
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
        y=ys+dy;x=xs+dx;ok=(y>=0)&(x>=0)&(y<m.shape[0])&(x<m.shape[1]); j=np.where(ok,idx[np.clip(y,0,m.shape[0]-1),np.clip(x,0,m.shape[1]-1)],-1);k=j>=0
        r.append(np.nonzero(k)[0]);c.append(j[k]);v.append(np.full(k.sum(),-1.))
    h=spsolve(coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),shape=(n,n)).tocsr(),np.full(n,2.2))
    o=np.zeros(m.shape);o[ys,xs]=np.sqrt(np.maximum(h,0));return o
def style(im):
    f=im
    for _ in range(3): f=cv2.bilateralFilter(f,7,28,7)
    e=cv2.addWeighted(f,1.25,cv2.GaussianBlur(f,(0,0),6),-.25,0)
    h=cv2.cvtColor(e,cv2.COLOR_BGR2HSV).astype(float);h[...,1]=np.clip(h[...,1]*1.22,0,255);h[...,2]=np.clip(h[...,2]*1.04,0,255)
    return cv2.cvtColor(h.astype('uint8'),cv2.COLOR_HSV2BGR)
def fill(im,m):
    m=ndi.binary_erosion(m,iterations=3); _,(iy,ix)=ndi.distance_transform_edt(~m,return_indices=True); return im[iy,ix]

def build(n):
    k={**D,**J[n]}
    f=cv2.imread(f'{cut}/{n}_Face.png',-1); hh,ww=f.shape[:2]; fm=f[...,3]>110
    ys,xs=np.nonzero(fm); y0,y1=ys.min(),ys.max(); s=H/(y1-y0)
    cx=(k['hip'][0]+k['hip'][1])/200*ww
    b=cv2.flip(cv2.imread(f'{cut}/{n}_Dos.png',-1),1); bm=b[...,3]>110; yb,xb=np.nonzero(bm); sc=(y1-y0)/(yb.max()-yb.min())
    # recale le dos sur la face (tete et pieds, axe du torse)
    def axis(m,a,bb): r=[np.mean(np.nonzero(m[y])[0][[0,-1]]) for y in range(a,bb,6) if m[y].any()]; return np.median(r)
    hb=yb.max()-yb.min(); ax=axis(fm,y0+int(.02*(y1-y0)),y0+int(.08*(y1-y0))); axb=axis(bm,yb.min()+int(.02*hb),yb.min()+int(.08*hb))
    M=np.float32([[sc,0,ax-axb*sc],[0,sc,y0-yb.min()*sc]]); B=cv2.warpAffine(b,M,(ww,hh),flags=cv2.INTER_CUBIC); Bm=B[...,3]>110
    tex=np.hstack([fill(style(f[...,:3]),fm),fill(style(B[...,:3]),Bm)])
    # profils : seconde moitie de l'atlas, pour les flancs
    SD=[]
    for vw in('Vers-gauche','Vers-droite'):
        q=cv2.imread(f'{cut}/{n}_{vw}.png',-1); qm=q[...,3]>110; yq,xq=np.nonzero(qm); a0,a1_=yq.min(),yq.max(); cq=(xq.min()+xq.max())/2; r=(y1-y0)/(a1_-a0)
        Mq=np.float32([[r,0,ww/2-cq*r],[0,r,y0-a0*r]]); Q_=cv2.warpAffine(q,Mq,(ww,hh),flags=cv2.INTER_CUBIC); mq=Q_[...,3]>110
        ext_=np.zeros((hh,2)); 
        for y in range(hh):
            c_=np.nonzero(mq[y])[0]
            ext_[y]=(c_[0],c_[-1]) if len(c_) else ext_[y-1]
        SD.append((fill(style(Q_[...,:3]),mq),ext_))
    tex=np.vstack([tex,np.hstack([SD[0][0],SD[1][0]])])
    cv2.imwrite(f'{out}/{n}.webp',cv2.resize(tex,(1360,2040),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,82])
    sd=cv2.imread(f'{cut}/{n}_Vers-gauche.png',-1)[...,3]>110; yy,_=np.nonzero(sd); ss=H/(yy.max()-yy.min())
    # grille
    gh,gw=hh//G,ww//G; g=cv2.resize(fm.astype('uint8')*255,(gw,gh),interpolation=cv2.INTER_AREA)>120
    X,Y=np.meshgrid((np.arange(gw)+.5)*G,(np.arange(gh)+.5)*G); P=np.dstack([X,Y]).astype(float)
    pc=lambda q:np.array([q[0]/100*ww,q[1]/100*hh])
    A=[[pc(q) for q in k[c]] for c in'ab']
    L=[[pc((k['hip'][i],k['hip'][2])),pc((k['kn'][i],k['kn'][-1])),pc((k['an'][i],k['an'][-1])),pc((k['an'][i]-(1.5 if i==0 else -2.5),96))] for i in(0,1)]
    lab=np.zeros((gh,gw),int); lab[g]=1  # 1 torse 2/3 bras 4/5 jambes 6 tissu
    da=[np.min([seg(P,q[i],q[i+1])[0] for i in range(3)],0) for q in A]; dl=[np.min([seg(P,q[i],q[i+1])[0] for i in range(3)],0) for q in L]
    top=pc((0,k['hip'][2]+4))[1]
    core=np.interp(Y,[pc((0,14))[1],pc((0,22))[1],pc((0,36))[1],pc((0,43))[1],pc((0,50))[1]],[13.5,10.5,9.2,13.2,16.6])/100*ww
    for i in(0,1):
        side=(X<cx) if i==0 else (X>=cx); sx=(A[0][0][0]+A[1][0][0])/2
        am=g&(da[i]<k['ra']/100*ww)&(Y>pc((0,15.5))[1])&((np.abs(X-(sx+cx)/2)>core)|(da[i]<1.5/100*ww))&((X<sx) if i==0 else (X>=sx)); lab[am]=2+i
        lab[g&side&(Y>max(top,pc((0,k['hem']))[1]))&(dl[i]<k['rl']/100*ww)&(lab==1)]=4+i
    for i in(0,1): lab[g&((X<cx) if i==0 else (X>=cx))&(Y>pc((0,k['an'][-1]))[1])&(dl[i]<14/100*ww)&(lab==1)]=4+i
    for poly in k['cloth']:
        c=np.zeros((gh,gw),'uint8'); cv2.fillPoly(c,[np.int32([pc(q)/G for q in poly])],1); lab[(c>0)&g]=6
    V=[];F=[];UV=[];W=[]  # sommets, faces, uv par sommet, poids
    toM=lambda q:np.array([(q[0]-cx)*s,(y1-q[1])*s])
    sdw=np.zeros(gh);sdc=np.zeros(gh)
    for r in range(gh):
        v=(r+.5)*G; sy=int(yy.min()+(v-y0)*s/ss); 
        if 0<=sy<sd.shape[0] and sd[sy].any(): q=np.nonzero(sd[sy])[0]; sdw[r]=(q[-1]-q[0])*ss
    sdw=ndi.gaussian_filter1d(sdw,3)
    names=['bassin','torse','tete','brasG','avantG','mainG','brasD','avantD','mainD','cuisseG','tibiaG','piedG','cuisseD','tibiaD','piedD','tissu']
    BI={q:i for i,q in enumerate(names)}
    sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    nk=pc((0,13))[1]; ws=pc((0,37))[1]
    def part(code,mask,zs,zoff):
        mask=ndi.binary_fill_holes(ndi.binary_opening(mask,iterations=1)|(mask&ndi.binary_erosion(mask))) if code!=6 else mask
        l,c=ndi.label(mask)
        if c==0:return
        for t in range(1,c+1):
            if (l==t).sum()<14: mask=mask&(l!=t)
        z=poisson(mask)*G*s
        if code==1:
            lim=np.clip(sdw/2,.085,.175)[:,None]; mx=np.maximum(z.max(1,keepdims=True),1e-4); tgt=ndi.gaussian_filter1d(np.minimum(lim,mx*1.1),2,axis=0); z=z*tgt/np.maximum(ndi.gaussian_filter1d(mx,2,axis=0),1e-4)
        elif code==6: z=np.minimum(z*.25,.02)
        else: z=z*zs
        # sommets aux coins des cellules
        cm=np.zeros((gh+1,gw+1),bool); 
        for a in(0,1):
            for bb in(0,1): cm[a:gh+a,bb:gw+bb]|=mask
        inn=np.ones((gh+1,gw+1),bool); pm=np.pad(mask,1); inn=pm[:-1,:-1]&pm[1:,:-1]&pm[:-1,1:]&pm[1:,1:]
        zp=np.pad(z,1); zc=(zp[:-1,:-1]+zp[1:,:-1]+zp[:-1,1:]+zp[1:,1:])/4; zc[~inn]=0
        cy,cxx=np.nonzero(cm); px=cxx*G*1.; py=cy*G*1.
        pos={ (a,c):i for i,(a,c) in enumerate(zip(cy,cxx))}; bd=~inn[cy,cxx]
        # lissage du contour
        nb=[[pos.get((a+u,c+w)) for u,w in((0,1),(0,-1),(1,0),(-1,0))] for a,c in zip(cy,cxx)]
        for _ in range(3):
            qx,qy=px.copy(),py.copy()
            for i in np.nonzero(bd)[0]:
                m=[j for j in nb[i] if j is not None and bd[j]]
                if len(m)>=2: qx[i]=.4*px[i]+.6*np.mean(px[m]);qy[i]=.4*py[i]+.6*np.mean(py[m])
            px,py=qx,qy
        zz=zc[cy,cxx]; base=len(V); N=len(px); mp=[]; 
        q=np.stack([px,py],1); w=np.zeros((N,len(names)))
        if code==1:
            # legere avancee de la tete, poids verticaux
            t=sm((py-(ws-60))/120); w[:,BI['bassin']]=t; w[:,BI['torse']]=1-t
            h=sm((nk+25-py)/50)*(np.abs(px-ax)<.095*ww); w*=(1-h)[:,None]; w[:,BI['tete']]+=h
            lo=sm((py-pc((0,k['hip'][2]+2))[1])/200)*.62; sL=sm((cx+40-px)/80)
            w*=(1-lo)[:,None]; w[:,BI['cuisseG']]+=lo*sL; w[:,BI['cuisseD']]+=lo*(1-sL)
        elif code in(2,3):
            q3=A[code-2]; c='GD'[code-2]; ds=[seg(q,q3[i],q3[i+1]) for i in range(3)]; 
            e1=sm((py-(q3[1][1]-34))/68); e2=sm((py-(q3[2][1]-20))/40); sh=sm((py-(q3[0][1]-70))/110)
            w[:,BI['avant'+c]]=e1*(1-e2); w[:,BI['main'+c]]=e2; w[:,BI['bras'+c]]=(1-e1)*np.maximum(sh,.25); w[:,BI['torse']]+=(1-e1)*(1-np.maximum(sh,.25))
            w/=w.sum(1,keepdims=True)
        elif code in(4,5):
            q3=L[code-4]; c='GD'[code-4]; h=sm((q3[0][1]+60-py)/110); e1=sm((py-(q3[1][1]-45))/90); e2=sm((py-(q3[2][1]+5-18))/36)
            w[:,BI['bassin']]=h*.8; r=1-h*.8; w[:,BI['cuisse'+c]]=r*(1-e1); w[:,BI['tibia'+c]]=r*e1*(1-e2); w[:,BI['pied'+c]]=r*e1*e2
        else:
            r=np.clip(np.hypot(px-cx,(py-pc((0,18 if n!='Mue' else 50))[1]))/420,0,1); w[:,BI['tissu']]=r; w[:,BI['torse' if n!='Mue' else 'bassin']]=1-r
        off=np.full(N,zoff)
        if code in(4,5): off=off+sm((py-pc((0,87))[1])/60)*.045  # pied vers l'avant
        zf=1.0+ (sm((py-pc((0,87))[1])/60)*1.15 if code in(4,5) else 0)
        for sgn in(1,-1):
            idm=np.zeros(N,int)
            for i in range(N):
                idm[i]=len(V); V.append(((px[i]-cx)*s,-(off[i]+sgn*zz[i]*(zf[i] if np.ndim(zf) else zf)),(y1-py[i])*s)); UV.append(((px[i]/ww+(0 if sgn>0 else 1))/2,1-py[i]/hh)); W.append(w[i])
            mp.append(idm)
        for a,c in zip(*np.nonzero(mask)):
            v=[pos[(a,c)],pos[(a,c+1)],pos[(a+1,c+1)],pos[(a+1,c)]]
            F.append([mp[0][i] for i in v][::-1]); F.append([mp[1][i] for i in v])
    ext=lambda m,r:m|(ndi.binary_dilation(m,iterations=r)&g&(lab==1))
    part(1,(lab==1)|((lab==4)|(lab==5))&(Y<top+60),1,0)
    for c in(2,3): part(c,ext(lab==c,2),.95,.0)
    for c in(4,5): part(c,ext(lab==c,3) if not k['hem'] else ext(lab==c,6),1.05,0)
    part(6,ndi.binary_dilation(lab==6)&g,1,-.075)
    # tuyaux : queue de cheval / tresse (projection de la texture du dos)
    if n in HAIR:
        rad,ln=HAIR[n]; m=14; hx=0 if n!='Nacre' else -.0
        for i in range(m+1):
            t=i/m; zc=H-.10-ln*t; yb_=.075+.085*math.sin(t*2.6)-.02*t; rr=rad*(.75+.5*math.sin(min(1,t*1.3)*math.pi))*(1-.55*t**3)
            for j in range(8):
                an=j/8*2*math.pi; x=hx+(ax-cx)*s+rr*math.cos(an); V.append((x,yb_+rr*.8*math.sin(an),zc)); px=(ax+(x-(ax-cx)*s)/s*.8); py=y1-zc/s; UV.append(((px/ww+1)/2,1-py/hh)); w=np.zeros(16); tt=sm((t-.15)/.6); w[BI['tete']]=1-tt*.7; w[BI['torse']]=tt*.7; W.append(w)
                if i: b0=len(V)-1; a=b0-j+(j+1)%8; F.append([b0-8,b0,a,a-8])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,v)) for v in V],[],[list(map(int,q)) for q in F]); uv=me.uv_layers.new(name='UVMap')
    for lp in me.loops: uv.data[lp.index].uv=UV[lp.vertex_index]
    ob=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    W=np.array(W)
    for i,q in enumerate(names):
        vg=ob.vertex_groups.new(name=q)
        for v in np.nonzero(W[:,i]>.01)[0]: vg.add([int(v)],float(W[v,i]),'REPLACE')
    me.materials.append(bpy.data.materials.new(n))
    for p in me.polygons: p.use_smooth=True
    md=ob.modifiers.new('d','DECIMATE'); md.ratio=min(1,9000/max(1,len(F)*2)); md.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier='d')
    # UV finales : face/dos en haut de l'atlas, profils en bas pour les flancs de la tete, des bras et des jambes
    uvl=ob.data.uv_layers[0].data; gn={g.index:g.name for g in ob.vertex_groups}; me2=ob.data
    zmax={}
    for lp in me2.loops: u=uvl[lp.index].uv; uvl[lp.index].uv=(u[0],.5+u[1]/2)
    dom=[max(((g.weight,gn[g.group]) for g in v.groups),default=(0,'torse'))[1] for v in me2.vertices]
    rows={}
    for v in me2.vertices:
        kk=(dom[v.index][:4],int(v.co.z/.03)); lo_,hi_=rows.get(kk,(9,-9)); rows[kk]=(min(lo_,v.co.y),max(hi_,v.co.y))
    for p in me2.polygons:
        if abs(p.normal.x)<.66: continue
        d_=dom[p.vertices[0]]; 
        if d_[:4] not in('tete','bras','avan','main','cuis','tibi','pied'): continue
        zc_=p.center.z/H
        if d_[:4] in('cuis','tibi') and (zc_>.47 or (k['hem'] and zc_>.5)): continue
        sdv=0 if p.center.x>0 else 1; ims,ex=SD[sdv]
        for li in p.loop_indices:
            v=me2.vertices[me2.loops[li].vertex_index]; py=np.clip(y1-v.co.z/s,0,hh-1); e0,e1_=ex[int(py)]; fr=e0 if sdv==0 else e1_; dr=1 if sdv==0 else -1
            if d_[:4] in('bras','avan','main'): u=(e0+e1_)/2+dr*(v.co.y/s)
            else:
                wd=abs(e1_-e0); 
                if d_=='tete': wd=min(wd,.245/s)
                lo_,hi_=rows.get((d_[:4],int(v.co.z/.03)),(-.1,.1)); t_=(v.co.y-lo_)/max(hi_-lo_,.02); u=fr+dr*wd*(.03+.94*t_)
            uvl[li].uv=((u/ww+sdv)/2,.5-py/hh/2)
    ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); bpy.context.collection.objects.link(ro); bpy.context.view_layer.objects.active=ro; bpy.ops.object.mode_set(mode='EDIT')
    T=lambda q:(*toM(q)[:1],0,toM(q)[1]); jj={}
    def bone(q,h,t,p=None):
        e=ar.edit_bones.new(q); e.head=h; e.tail=t; 
        if p:e.parent=ar.edit_bones[p]
        jj[q]=[round(float(v),4) for v in (h[0],h[2],-h[1])]
    hipz=toM(pc((0,k['hip'][2])))[1]; wz=toM(pc((0,37)))[1]; nz=toM(pc((0,13)))[1]; mx=float((ax-cx)*s)
    bone('bassin',(0,0,hipz),(0,0,wz)); bone('torse',(0,0,wz),(mx,0,nz),'bassin'); bone('tete',(mx,0,nz),(mx,0,H),'torse')
    for i,c in enumerate('GD'):
        a=A[i]; bone('bras'+c,T(a[0]),T(a[1]),'torse'); bone('avant'+c,T(a[1]),T(a[2]),'bras'+c); bone('main'+c,T(a[2]),T(a[3]),'avant'+c)
        l=L[i]; bone('cuisse'+c,T(l[0]),T(l[1]),'bassin'); bone('tibia'+c,T(l[1]),T(l[2]),'cuisse'+c); f0=T(l[2]); bone('pied'+c,f0,(f0[0],-.15,.03),'tibia'+c)
    bone('tissu',(mx,.06,nz-.1 if n!='Mue' else hipz),(mx,.12,nz-.6 if n!='Mue' else hipz-.5),'torse' if n!='Mue' else 'bassin')
    bpy.ops.object.mode_set(mode='OBJECT'); ob.parent=ro; m=ob.modifiers.new('a','ARMATURE'); m.object=ro
    bpy.ops.export_scene.gltf(filepath=f'{out}/{n}.glb',export_format='GLB',export_materials='PLACEHOLDER',export_animations=False,export_yup=True,export_skins=True)
    print(n,'tris',len(ob.data.polygons),'lab',{i:int((lab==i).sum()) for i in range(1,7)}); 
    lc=np.array([[0,0,0],[90,90,90],[0,0,255],[0,160,255],[0,255,0],[255,200,0],[255,0,255]],'uint8')[lab]; cv2.imwrite(f'/tmp/v/lab_{n}.png',cv2.resize(lc,(256,384),interpolation=0))
    return jj
res={}
for n in (only or J): res[n]=build(n)
p=f'{out}/rigs.json'; old=json.load(open(p)) if os.path.exists(p) else {}; old.update(res); json.dump(old,open(p,'w'))
