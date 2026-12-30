"""Blender : 22 skins d'armes en volume depuis les PNG, et mains gantées. python3 3_armes_mains.py REYN/Skins SORTIE"""
import sys,os,glob,json,math,cv2,numpy as np,bpy
from scipy import ndimage as ndi
from skimage import measure
from PIL import Image
from rembg import new_session,remove
src,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
import importlib.util
code=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'2_personnages.py')).read()
ns={'np':np,'ndi':ndi,'cv2':cv2}; exec("from scipy.sparse import coo_matrix\nfrom scipy.sparse.linalg import spsolve\n"+code[code.index('def poisson'):code.index('def build')],ns)
poisson,style,fill=ns['poisson'],ns['style'],ns['fill']
# longueur m, demi-epaisseur max m, poignee (x,y en fraction du cadre), bouche (x,y)
S={'Fusil':(.98,.034,(.775,.70),(.03,.47)),'Pistolet':(.29,.017,(.79,.62),(.01,.20)),'Pompe':(.80,.055,(.93,.52),(.01,.5)),'Sniper':(1.38,.036,(.765,.74),(.0,.55)),'Couteaux':(.46,.014,(.83,.45),(.02,.5))}
def export(name,V,F,UV,ratio,path):
    bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new(name); me.from_pydata(V,[],F)
    if UV is not None:
        u=me.uv_layers.new(name='UVMap')
        for lp in me.loops:u.data[lp.index].uv=UV[lp.vertex_index]
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    for p in me.polygons:p.use_smooth=True
    me.materials.append(bpy.data.materials.new(name))
    m=ob.modifiers.new('d','DECIMATE');m.ratio=ratio; bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_materials='PLACEHOLDER',export_yup=False,export_animations=False); return len(ob.data.polygons)
info={}; ses=new_session('isnet-general-use')
for f in sorted(glob.glob(src+'/*.png')):
    n=os.path.basename(f)[:-4]; t=n.split('_')[0]; L,T,gp,mz=S[t]
    im=cv2.imread(f,-1); a=im[...,3]; h,w=a.shape
    comp=(im[...,:3]*(a[...,None]/255)+np.array([128,128,128])*(1-a[...,None]/255)).astype('uint8')
    pad=60; cp=cv2.copyMakeBorder(comp,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=(128,128,128)); m=np.array(remove(Image.fromarray(cp[...,::-1]),session=ses,only_mask=True))[pad:-pad,pad:-pad]>120
    m&=a>90
    if m.mean()<.08: m=a>200
    l,k=ndi.label(m); sz=ndi.sum(m,l,range(1,k+1)); m=np.isin(l,[i+1 for i,s in enumerate(sz) if s>(150 if t!='Pompe' else 700)])
    G=3 if t=='Couteaux' else 4
    gh,gw=h//G+2,w//G+2; g=np.zeros((gh,gw),bool); r=cv2.resize(m.astype('uint8')*255,(gw-2,gh-2),interpolation=cv2.INTER_AREA)>115; g[1:-1,1:-1]=r; g=ndi.binary_fill_holes(g) if t=='Couteaux' else g
    s=L/w; z=poisson(g)*G*s; z=np.where(g,T*(1-np.exp(-z*1.15/T)),0)
    # relief : la luminance creuse et souligne les details peints
    lum=cv2.resize(cv2.cvtColor(comp,cv2.COLOR_BGR2GRAY),(gw-2,gh-2),interpolation=cv2.INTER_AREA).astype(float)/255; rl=np.zeros((gh,gw)); rl[1:-1,1:-1]=ndi.gaussian_filter(lum,.8)-ndi.gaussian_filter(lum,6); z=np.where(g,np.maximum(z+rl*T*.5*np.minimum(1,z/(T*.5)),.0008),0)
    cm=np.zeros((gh+1,gw+1),bool)
    for i in(0,1):
        for j in(0,1): cm[i:gh+i,j:gw+j]|=g
    p=np.pad(g,1); inn=p[:-1,:-1]&p[1:,:-1]&p[:-1,1:]&p[1:,1:]; q=np.pad(z,1); zc=(q[:-1,:-1]+q[1:,:-1]+q[:-1,1:]+q[1:,1:])/4; zc[~inn]=0
    cy,cx=np.nonzero(cm); pos={(i,j):k for k,(i,j) in enumerate(zip(cy,cx))}; px=(cx-1.)*G;py=(cy-1.)*G; bd=~inn[cy,cx]
    nb=[[pos[c] for c in((i,j+1),(i,j-1),(i+1,j),(i-1,j)) if c in pos] for i,j in zip(cy,cx)]
    for _ in range(3):
        qx,qy=px.copy(),py.copy()
        for i in np.nonzero(bd)[0]:
            b=[j for j in nb[i] if bd[j]]
            if len(b)>1:qx[i]=.4*px[i]+.6*px[b].mean();qy[i]=.4*py[i]+.6*py[b].mean()
        px,py=qx,qy
    V=[];UV=[];zz=zc[cy,cx]
    for sg in(1,-1):
        for i in range(len(px)): V.append((float(sg*zz[i]),float((gp[1]*h-py[i])*s),float((px[i]-gp[0]*w)*s))); UV.append((float(px[i]/w),float(1-py[i]/h)))
    N=len(px);F=[]
    for i,j in zip(*np.nonzero(g)):
        v=[pos[(i,j)],pos[(i,j+1)],pos[(i+1,j+1)],pos[(i+1,j)]]; F.append(v); F.append([N+x for x in v][::-1])
    # export_yup False : axes three directement
    c=export(n,V,F,UV,min(1,(5200 if t!='Couteaux' else 3000)/(len(F)*2)),f'{out}/{n}.glb')
    tex=fill(style(comp),m); cv2.imwrite(f'{out}/{n}.webp',tex,[cv2.IMWRITE_WEBP_QUALITY,86])
    info[n]=dict(muzzle=[0,round((gp[1]-mz[1])*h*s,3),round((mz[0]-gp[0])*L,3)],len=L,h=round(h*s,3)); print(n,c,info[n]['muzzle'])
json.dump(info,open(out+'/armes.json','w'))
# ---- mains : union lisse de capsules -> marching cubes
def hand(curls,thumb,spread):
    caps=[]; A=np.array
    def cap(a,b,r1,r2):caps.append((A(a,float),A(b,float),r1,r2))
    f=A([0,0,-1.]);p=A([-1.,0,0]); 
    for i in range(4):
        y=.030-.020*i; b=A([.0,y,-.095+.004*abs(i-1)]); cap((.002,y*.75,-.012),b,.0135,.0125)
        ang=0; pos=b; yv=spread*(1.5-i)*.35
        ln=[(.044,.028,.022),(.048,.031,.024),(.045,.029,.023),(.035,.022,.02)][i]
        for j in range(3):
            ang+=math.radians(curls[i][j]); d=f*math.cos(ang)+p*math.sin(ang); d=d+A([0,yv,0]); d/=np.linalg.norm(d); e=pos+d*ln[j]; r=[.0112,.0102,.0092][j]*(1 if i<3 else .88); cap(pos,e,r,r*.93); pos=e
    t0=A([-.012,.026,-.028]); t1=t0+A(thumb[0]); t2=t1+A(thumb[1]); t3=t2+A(thumb[2]); cap(t0,t1,.017,.0135);cap(t1,t2,.0135,.0115);cap(t2,t3,.0115,.0098)
    cap((.001,.0,.0),(.0,.0,.06),.030,.029); cap((.0,.0,.05),(0,0,.075),.034,.034)
    cap((.012,.028,-.092),(.012,-.026,-.09),.0085,.0085) # coque de protection sur les jointures
    st=.0032; lo=A([-.12,-.07,-.215]);hi=A([.05,.10,.1]); ax=[np.arange(lo[i],hi[i],st) for i in range(3)]; X=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=None
    for a,b,r1,r2 in caps:
        ab=b-a;t=np.clip(((X-a)@ab)/(ab@ab),0,1);d=np.linalg.norm(X-(a+t[...,None]*ab),axis=-1)-(r1+(r2-r1)*t)
        if D is None:D=d
        else:
            k=.0065;h=np.clip(.5+.5*(D-d)/k,0,1);D=D*(1-h)+d*h-k*h*(1-h)
    v,fc,_,_=measure.marching_cubes(D,0,spacing=(st,)*3); v+=lo; return v,fc
G_=[(62,72,40)]*4
P={'main_prise':([(38,50,30),(66,74,42),(68,74,42),(70,74,42)],[(-.026,.012,-.030),(-.012,.004,-.028),(-.002,-.004,-.022)],0),
'main_ouverte':([(10,12,10),(6,10,8),(8,12,10),(14,14,12)],[(-.012,.034,-.022),(-.004,.022,-.026),(.002,.012,-.022)],.5),
'main_doigt':([(4,4,3),(8,6,4),(80,86,50),(82,86,50)],[(-.03,.006,-.032),(-.016,-.012,-.022),(-.004,-.014,-.014)],.12),
'main_poing':([(84,88,52)]*4,[(-.034,.004,-.034),(-.018,-.018,-.024),(.002,-.016,-.012)],0),
'main_cadre':([(2,3,2),(82,86,50),(84,86,50),(86,86,50)],[(-.006,.046,-.012),(-.001,.034,-.004),(0,.026,-.002)],0)}
for n,a in P.items():
    v,f=hand(*a); f=f[:,::-1]; print(n,export(n,v.tolist(),f.tolist(),None,min(1,2600/len(f)),f'{out}/{n}.glb'))
