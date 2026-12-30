exec(open('/tmp/prise.py').read().replace('/tmp/w/bras.npz','/tmp/w/bras_da.npz'))
D=bras('D');G=bras('G');RES={};I4=Matrix.Identity(4);V3=Vector
def garde(n,cote,M,rot):RES[n]=dict(cote=cote,m=[list(r) for r in M],rot={k:[q.x,q.y,q.z,q.w] for k,q in rot.items()})
def index_fixe(a,ouv=0):
    r={};j,d=dirs(D,'index');ax=[x.cross(V3((0,-1,0))).normalized() for x in d]
    for i,g in enumerate(a):r['index'+str(i)]=(Quaternion((0,1,0),math.radians(ouv)) if i==0 else Quaternion())@Quaternion(ax[i],math.radians(g))
    return r
def os_pos(M,n):return M[D['i'][n]]@V3((0,0,0))
def repere(x,y,o):x=x.normalized();y=(y-x*y.dot(x)).normalized();z=x.cross(y);M=Matrix((x,y,z)).transposed().to_4x4();M.translation=o;return M
def deplace(L,M):A=np.array(M);return [(d['p']@A[:3,:3].T+A[:3,3],d['f']) for d in L]
# karambit : anneau sur la phalange du milieu de l'index
IDX=(34,62,34);r=index_fixe(IDX,-3);M=fk(D,r,I4);a,b=os_pos(M,'index1'),os_pos(M,'index2');print('phalange',a[:],b[:]);dirp=(b-a).normalized();K=repere(-dirp,V3((-1,-.10,.16)),a.lerp(b,.52));ka=arme('kara');T=arbre(deplace(ka,K))
rot=fermer(D,I4,T,fixe={'index':IDX},ouv={'index':-3,'annulaire':-3,'auriculaire':-6},maxi=(84,104,70),pouce=((-24,-34,-10),30,26));garde('kara_D','D',K,rot);KA=(ka,K,rot)
def marteau(n,y,centre,vers,tr,pouce=((-30,-40,-8),30,20)):
    L=arme(n);K=repere(V3(tr).cross(V3(vers))*-1 if 0 else V3(vers).cross(V3(tr)*-1),V3(vers),(0,0,0));K.translation=V3(centre)-K.to_3x3()@V3((0,y,0));T=arbre(deplace(L,K));rot=fermer(D,I4,T,ouv={'index':0,'annulaire':-3,'auriculaire':-6},maxi=(88,104,70),pouce=pouce);garde(n+'_D','D',K,rot);return L,K,rot
CH=marteau('chasse',0,(.006,-.038,-.106),(-.90,.05,-.42),(-.42,-.10,.90));PA=marteau('papillon',-.060,(.006,-.034,-.106),(-.90,.05,-.42),(-.42,-.10,.90))
kv=arme('kunai');Kk=repere(V3((-.42,-.10,.90)).cross(V3((.90,-.05,.42)))*-1,V3((.90,-.05,.42)),(0,0,0));Kk.translation=V3((.006,-.034,-.106))-Kk.to_3x3()@V3((0,-.052,0));T=arbre(deplace(kv,Kk));rk=fermer(D,I4,T,ouv={'index':0,'annulaire':-3,'auriculaire':-6},maxi=(88,104,70),pouce=((-30,-40,-8),30,20));garde('kunai_D','D',Kk,rk);KU=(kv,Kk,rk)
# pistolet : main droite comme sur le fusil, main gauche par-dessus
pi=arme('pist');P0=json.load(open('/tmp/w/prises_da.json'));MD=Matrix(P0['re_D']['m']);rD={k:Quaternion((q[3],q[0],q[1],q[2])) for k,q in P0['re_D']['rot'].items()};garde('pist_D','D',MD,rD);sk=peau(D,fk(D,rD,MD));T2=arbre([(d['p'],d['f']) for d in pi]+[(sk,D['f'])]);MG=ancre(G,(-1,.05,.28),(.42,-.34,-1),(.006,-.022,-.082),(-.027,-.080,-.020));rG=fermer(G,MG,T2,ouv={'annulaire':4,'auriculaire':8},pouce=((-22,-8,-24),10,6));garde('pist_G','G',MG,rG)
P0.update(RES);json.dump(P0,open('/tmp/w/prises_da.json','w'))
s=open('/tmp/prises.py').read();bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;exec(s[s.index("def mesh(n,p,f"):s.index("OB='/tmp/lib")])
def scene(n,L,K,rot,W,off):
    for d,(p,f) in zip(L,deplace(L,W@K)):
        mesh(d['n'],p,f,d['uv'],f'/tmp/w/{n}_c.png',off,None,f'/tmp/w/{n}_r.png',None,None);bpy.data.meshes[-1]
    for me in bpy.data.meshes:me.polygons.foreach_set('use_smooth',[False]*len(me.polygons))
    mesh('main',peau(D,fk(D,rot,W)),D['f'],D['uv'],'/tmp/w/bras_iris_c.png',off,None,'/tmp/w/bras_iris_r.png',None,'/tmp/w/bras_da_n.png')
def poignet(dos,do,p):return cadre(D,V3(dos),V3(do),V3(p))
def poignet_(dos,do,p):
    do=V3(do).normalized();dos=V3(dos);dos=(dos-do*dos.dot(do)).normalized();z=-do;x=dos.cross(z);M=Matrix((x,dos,z)).transposed().to_4x4();M.translation=p;return M
for i,(n,t,W) in enumerate((('kara',KA,poignet_((.80,.60,.05),(-.42,.10,-1),(.150,-.135,-.225))),('chasse',CH,poignet_((.62,.75,.1),(-.35,.10,-1),(.155,-.165,-.225))),('papillon',PA,poignet_((.62,.75,.1),(-.35,.10,-1),(.155,-.165,-.225))),('kunai',KU,poignet_((.62,.75,.1),(-.35,.10,-1),(.155,-.165,-.225))))):scene(n,*t,W,(i*3,0,0))
for d in pi:mesh(d['n'],d['p'],d['f'],d['uv'],'/tmp/w/pist_c.png',(12,0,0),None,'/tmp/w/pist_r.png',None,None)
for B,r,M in((D,rD,MD),(G,rG,MG)):mesh('main',peau(B,fk(B,r,M)),B['f'],B['uv'],'/tmp/w/bras_iris_c.png',(12,0,0),None,'/tmp/w/bras_iris_r.png',None,'/tmp/w/bras_da_n.png')
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.55,.75,1,1);b.inputs[1].default_value=1
l=bpy.data.lights.new('s','SUN');l.energy=3.6;l.color=(1,.9,.76);l.angle=.05;so=bpy.data.objects.new('s',l);so.rotation_euler=Vector((-.6,-.5,1)).to_track_quat('Z','Y').to_euler();S.collection.objects.link(so)
S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=True;S.render.resolution_x=800;S.render.resolution_y=450;S.view_settings.view_transform='Standard'
VU=[((0,0,0),(0,0,-1),0,85),((-.35,.05,-.25),(.10,-.12,-.32),0,42),((0,0,0),(0,0,-1),3,85),((0,0,0),(0,0,-1),6,85),((0,0,0),(0,0,-1),9,85),((-.30,.16,.16),(0,-.05,-.06),12,48)]
exec(s[s.index("for i,(p,c,x,fo) in enumerate(VU)"):])
