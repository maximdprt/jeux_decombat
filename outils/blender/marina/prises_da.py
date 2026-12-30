import faulthandler;faulthandler.enable()
exec(open('/tmp/prise.py').read().replace('/tmp/w/bras.npz','/tmp/w/bras_da.npz'))
D=bras('D');G=bras('G');RES={}
def garde(n,B,M,rot):RES[n]=dict(cote='D' if B['s']>0 else 'G',m=[list(r) for r in M],rot={k:[q.x,q.y,q.z,q.w] for k,q in rot.items()})
# --- AR
ar=arme('reyn');T=arbre([(d['p'],d['f']) for d in ar])
MD=ancre(D,(1,.10,.12),(-.10,-.36,-1),(-.012,-.021,-.072),(.012,-.066,.004))
rD=fermer(D,MD,T,fixe={'index':(30,34,14)},ouv={'index':-2,'annulaire':-6,'auriculaire':-10},pouce=((-26,-30,-14),34,26))
garde('re_D',D,MD,rD)
MG=ancre(G,(-.42,-1,.10),(.62,-.10,-1),(0,-.022,-.080),(-.004,-.022,-.345))
rG=fermer(G,MG,T,ouv={'annulaire':5,'auriculaire':9},pouce=((-6,-52,0),10,8));garde('re_G',G,MG,rG)

P0=json.load(open('/tmp/w/prises.json'));P0.update(RES);json.dump(P0,open('/tmp/w/prises_da.json','w'))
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

for d in ar:mesh(d['n'],d['p'],d['f'],d['uv'],'/tmp/w/reyn_c.png',(0,0,0),d['nn'],'/tmp/w/reyn_r.png',None,None)
for me in bpy.data.meshes:me.polygons.foreach_set('use_smooth',[False]*len(me.polygons))
for B,r,M in((D,rD,MD),(G,rG,MG)):mesh('main',peau(B,fk(B,r,M)),B['f'],B['uv'],'/tmp/w/bras_iris_c.png',(0,0,0),None,'/tmp/w/bras_iris_r.png',None,'/tmp/w/bras_da_n.png')
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.55,.75,1,1);b.inputs[1].default_value=.9
l=bpy.data.lights.new('s','SUN');l.energy=3.6;l.color=(1,.9,.76);l.angle=.05;so=bpy.data.objects.new('s',l);so.rotation_euler=Vector((-.6,-.5,1)).to_track_quat('Z','Y').to_euler();S.collection.objects.link(so)
S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;S.render.resolution_x=800;S.render.resolution_y=450;S.view_settings.view_transform='Standard'
VU=[((-.55,.12,-.15),(0,-.02,-.17),0,42),((.5,.08,.05),(0,-.03,-.15),0,42),((-.10,.16,.26),(-.03,-.03,-.6),0,72),((-.30,.25,-.05),(-.03,-.04,-.33),0,40)]
for i,(p,c,x,fo) in enumerate(VU):
    if len(sys.argv)>1 and str(i) not in sys.argv[1:]:continue
    cam=bpy.data.cameras.new('c');cam.angle=math.radians(fo);cam.clip_start=.01;co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);P=Vector((p[0]+x,-p[2],p[1]));C=Vector((c[0]+x,-c[2],c[1]));co.location=P;co.rotation_euler=(P-C).to_track_quat('Z','Y').to_euler();S.camera=co;S.render.filepath=f'/tmp/pr/{i}.png';bpy.ops.render.render(write_still=True)
