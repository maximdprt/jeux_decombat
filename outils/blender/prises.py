import faulthandler;faulthandler.enable()
exec(open('/tmp/prise.py').read())
D=bras('D');G=bras('G');RES={}
def garde(n,B,M,rot):RES[n]=dict(cote='D' if B['s']>0 else 'G',m=[list(r) for r in M],rot={k:[q.x,q.y,q.z,q.w] for k,q in rot.items()})
# --- AR
ar=arme('ar');T=arbre([(d['p'],d['f']) for d in ar])
MD=ancre(D,(1,.10,.12),(-.10,-.36,-1),(-.012,-.021,-.072),(.012,-.066,.004))
rD=fermer(D,MD,T,fixe={'index':(30,34,14)},ouv={'index':-2,'annulaire':-6,'auriculaire':-10},pouce=((-26,-30,-14),34,26))
garde('ar_D',D,MD,rD)
MG=ancre(G,(-.42,-1,.10),(.62,-.10,-1),(0,-.022,-.080),(-.004,-.022,-.345))
rG=fermer(G,MG,T,ouv={'annulaire':5,'auriculaire':9},pouce=((-6,-52,0),10,8));garde('ar_G',G,MG,rG)
# --- pistolet
pi=arme('pistolet');T=arbre([(d['p'],d['f']) for d in pi])
MD2=ancre(D,(1,.10,.10),(-.08,-.20,-1),(-.012,-.021,-.072),(.013,.092,.122))
rD2=fermer(D,MD2,T,fixe={'index':(26,36,16)},ouv={'index':-2,'annulaire':-6,'auriculaire':-10},pouce=((-24,-12,-20),14,8));garde('pi_D',D,MD2,rD2)
sk=peau(D,fk(D,rD2,MD2));T2=arbre([(d['p'],d['f']) for d in pi]+[(sk,D['f'])])
MG2=ancre(G,(-1,.05,.28),(.42,-.34,-1),(.006,-.022,-.082),(-.024,.066,.098))
rG2=fermer(G,MG2,T2,ouv={'annulaire':4,'auriculaire':8},pouce=((-22,-8,-24),10,6));garde('pi_G',G,MG2,rG2)
# --- karambit : prise inversée, index dans l'anneau, lame sous le poing
ka=arme('karambit')
# repère du poing : la lame sort côté auriculaire. On tourne l'arme pour que l'anneau soit en haut et la lame en bas, tranchant vers l'avant
K=Matrix(((1,0,0),(0,0,1),(0,-1,0))).to_4x4()
for d in ka:d['p']=d['p']@np.array(K)[:3,:3].T;d['nn']=d['nn']@np.array(K)[:3,:3].T
print('karambit tourné',ka[0]['p'].min(0),ka[0]['p'].max(0))
T=arbre([(d['p'],d['f']) for d in ka])
MD3=ancre(D,(1,.0,.22),(-.12,.02,-1),(.004,-.022,-.092),(.006,-.004,-.026))
rD3=fermer(D,MD3,T,ouv={'index':-1,'annulaire':-4,'auriculaire':-8},maxi=(88,104,66),pouce=((-34,-36,-8),40,34));garde('ka_D',D,MD3,rD3)
np.savez('/tmp/w/karambit2.npz',noms=[d['n'] for d in ka],mats=[d['m'] for d in ka],**{f'{k}{i}':d[k] for i,d in enumerate(ka) for k in('p','nn','uv','f')})
json.dump(RES,open('/tmp/w/prises.json','w'))
# --- images de contrôle
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def mesh(n,p,f,uv,tex,off,nn=None,rough=None,metal=None,nrm=None):
    me=bpy.data.meshes.new(n);q=np.asarray(p)+np.array(off);me.from_pydata([(x,-z,y) for x,y,z in q],[],[tuple(int(a) for a in t) for t in f]);u=me.uv_layers.new();u.data.foreach_set('uv',np.asarray(uv)[np.asarray(f).reshape(-1)].astype(np.float32).reshape(-1))
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.update()
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    def im(fn,sp,col):
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(fn,check_existing=True);t.image.colorspace_settings.name='sRGB' if col else 'Non-Color';return t
    nt.links.new(im(tex,0,1).outputs[0],b.inputs['Base Color'])
    if rough:
        s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(im(rough,0,0).outputs[0],s.inputs[0]);nt.links.new(s.outputs[1],b.inputs['Roughness']);nt.links.new(s.outputs[2],b.inputs['Metallic']) if metal else None
    if nrm:
        k=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(im(nrm,0,0).outputs[0],k.inputs[1]);nt.links.new(k.outputs[0],b.inputs['Normal'])
    me.materials.append(m);o=bpy.data.objects.new(n,me);S.collection.objects.link(o)
OB='/tmp/lib/obj/t_';TX={'UpperReciever':('429b6ef8_0.jpeg','429b6ef8_1.png','429b6ef8_2.png'),'None.002':('429b6ef8_3.jpeg','429b6ef8_4.png','429b6ef8_5.png'),'None.003':('429b6ef8_6.jpeg','429b6ef8_7.png','429b6ef8_8.png'),'TT_checker_1024x1024_UV_GRID.001':('429b6ef8_9.jpeg','429b6ef8_10.png','429b6ef8_11.png'),'p229_Legion_lowpoly':('d95901bd_0.png','d95901bd_1.png','d95901bd_2.png'),'karambit':('dfd7606f_0.png','dfd7606f_1.png','dfd7606f_2.png')}
for off,L,mains in(((0,0,0),ar,[(D,rD,MD),(G,rG,MG)]),((3,0,0),pi,[(D,rD2,MD2),(G,rG2,MG2)]),((6,0,0),ka,[(D,rD3,MD3)])):
    for d in L:t=TX[d['m']];mesh(d['n'],d['p'],d['f'],d['uv'],OB+t[0],off,d['nn'],OB+t[1],1,OB+t[2])
    for B,r,M in mains:mesh('main',peau(B,fk(B,r,M)),B['f'],B['uv'],'/tmp/w/bras_c.png',off,None,'/tmp/w/bras_r.png',None,'/tmp/w/bras_n.png')
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;e=nt.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load('/tmp/lib/ph/hdri/kloofendal_overcast_1k.hdr');nt.links.new(e.outputs[0],nt.nodes['Background'].inputs[0])
nt.nodes['Background'].inputs[1].default_value=1.6
S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=True;S.render.resolution_x=800;S.render.resolution_y=450;S.view_settings.view_transform='AgX'
VU=[((-.55,.12,-.15),(0,-.02,-.17),0,42),((.5,.08,.05),(0,-.03,-.15),0,42),((-.10,.13,.36),(-.05,-.05,-.8),0,75),((-.42,.14,.05),(0,.08,.03),3,34),((.36,.14,.05),(0,.08,.03),3,34),((-.03,.27,.42),(-.03,.05,-.7),3,60),((-.36,.05,.02),(0,-.02,0),6,40),((.12,.06,-.40),(0,-.02,0),6,40),((.05,.20,.32),(0,-.03,-.3),6,60)]
for i,(p,c,x,fo) in enumerate(VU):
    if len(sys.argv)>1 and str(i) not in sys.argv[1:]:continue
    cam=bpy.data.cameras.new('c');cam.angle=math.radians(fo);cam.clip_start=.01;co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);P=Vector((p[0]+x,-p[2],p[1]));C=Vector((c[0]+x,-c[2],c[1]));co.location=P;co.rotation_euler=(P-C).to_track_quat('Z','Y').to_euler();S.camera=co;S.render.filepath=f'/tmp/pr/{i}.png';bpy.ops.render.render(write_still=True)
