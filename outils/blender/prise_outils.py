# Pose les mains sur les armes : on place le poignet, puis chaque doigt se ferme jusqu'à toucher l'arme.
import bpy,numpy as np,json,sys,math
from mathutils import Vector,Matrix,Quaternion,Euler
from mathutils.bvhtree import BVHTree
Z=np.load('/tmp/w/bras.npz');OS=json.load(open('/tmp/w/bras_os.json'))
DO=['pouce','index','majeur','annulaire','auriculaire']
def bras(n):return dict(p=Z[n+'_p'],n=Z[n+'_n'],uv=Z[n+'_uv'],w=Z[n+'_w'],f=Z[n+'_f'],os=OS[n],i={o[0]:k for k,o in enumerate(OS[n])},s=1 if n=='D' else -1)
def fk(B,rot,Mm):
    """matrices monde des os ; Mm : pose du poignet"""
    M=[None]*len(B['os'])
    for k,(n,p,pa) in enumerate(B['os']):
        if k<2:M[k]=Mm@Matrix.Translation(p);continue
        q=rot.get(n,Quaternion()).to_matrix().to_4x4()
        M[k]=(Mm if k==2 else M[pa]@Matrix.Translation(Vector(p)-Vector(B['os'][pa][1])))@q
    return M
def peau(B,M,sel=None):
    P=B['p'] if sel is None else B['p'][sel];W=B['w'] if sel is None else B['w'][sel];o=np.zeros_like(P)
    for k,(n,p,_) in enumerate(B['os']):
        w=W[:,k]
        if w.max()<=0:continue
        A=np.array(M[k]);o+=w[:,None]*((P-np.array(p))@A[:3,:3].T+A[:3,3])
    return o
def dirs(B,f):
    n=4 if f!='pouce' else 3;j=[Vector(B['os'][B['i'][f+str(i)]][1]) for i in range(n)];d=[(j[i+1]-j[i]).normalized() for i in range(n-1)];return j,d+[d[-1]]
def dans(T,pts,prof):
    c=0
    for p in pts:
        r=T.find_nearest(Vector(p),.02)
        if r[0] is not None and (Vector(p)-r[0]).dot(r[1])<-prof:c+=1
    return c
def fermer(B,Mm,T,fixe={},ouv={},maxi=(82,100,62),prof=.0008,pouce=None):
    rot={};s=B['s'];rng=np.random.default_rng(1)
    for f in ['index','majeur','annulaire','auriculaire']:
        j,d=dirs(B,f);ax=[x.cross(Vector((0,-1,0))).normalized() for x in d];ec=ouv.get(f,0)
        base=Quaternion((0,1,0),math.radians(ec))
        if f in fixe:
            for i,a in enumerate(fixe[f]):rot[f+str(i)]=(base if i==0 else Quaternion())@Quaternion(ax[i],math.radians(a))
            continue
        ang=[0,0,0]
        os=[B['i'][f+str(i)] for i in range(4)];sel=[np.where(B['w'][:,os[i]]+(B['w'][:,os[3]] if i==2 else 0)>.6)[0] for i in range(3)]
        def met():
            for i in range(3):rot[f+str(i)]=(base if i==0 else Quaternion())@Quaternion(ax[i],math.radians(ang[i]))
        # on ferme d'abord ensemble, puis chaque phalange continue tant qu'elle ne touche pas
        libre=[True]*3
        while any(libre):
            for i in range(3):
                if not libre[i]:continue
                ang[i]+=3*(1,1.15,.7)[i];met();M=fk(B,rot,Mm)
                t=False
                for k in range(i,3):
                    q=sel[k];q=q if len(q)<160 else rng.choice(q,160,replace=False)
                    if dans(T,peau(B,M,q),prof)>2:t=True;break
                if t or ang[i]>maxi[i]:
                    ang[i]-=3*(1,1.15,.7)[i];met();libre[i]=False
        met();print(f,[round(a) for a in ang])
    if pouce:
        j,d=dirs(B,'pouce');(ry,rz,rx),c1,c2=pouce
        rot['pouce0']=Euler((math.radians(rx),math.radians(ry*s),math.radians(rz*s)),'YXZ').to_quaternion()
        ax=[x.cross(Vector((s*1,-.35,-.25)).normalized()).normalized() for x in d]
        for n,a,i in(('pouce1',c1,1),('pouce2',c2,2)):rot[n]=Quaternion(ax[i],math.radians(a))
    return rot
def arme(n):
    d=np.load(f'/tmp/w/{n}.npz');return [dict(n=str(d['noms'][i]),m=str(d['mats'][i]),p=d[f'p{i}'],nn=d[f'nn{i}'],uv=d[f'uv{i}'],f=d[f'f{i}']) for i in range(len(d['noms']))]
def arbre(L):
    V=[];F=[]
    for p,f in L:F+=[tuple(int(x)+len(V) for x in t) for t in f];V+=[tuple(x) for x in p]
    return BVHTree.FromPolygons(V,F)
def mat(e,p):
    M=Euler([math.radians(a) for a in e],'YXZ').to_matrix().to_4x4();M.translation=p;return M
def base(col3):
    M=Matrix(col3).transposed().to_4x4();return M
def pose(axes,p,tan=(0,0,0)):
    """axes : où vont le côté pouce, le dos de la main et les doigts, dans le repère de l'arme"""
    pc,dos,do=[Vector(a).normalized() for a in axes];do=do.normalized();dos=(dos-do*dos.dot(do)).normalized();return dos,do
def cadre(B,dos,do,p):
    do=Vector(do).normalized();dos=Vector(dos);dos=(dos-do*dos.dot(do)).normalized();z=-do;y=dos;x=y.cross(z)
    M=Matrix((x,y,z)).transposed().to_4x4();M.translation=p;return M
def ancre(B,dos,do,pt,monde):
    """place la main pour que son point pt (repère main) tombe sur monde"""
    M=cadre(B,dos,do,(0,0,0));M.translation=Vector(monde)-M.to_3x3()@Vector(pt);return M
