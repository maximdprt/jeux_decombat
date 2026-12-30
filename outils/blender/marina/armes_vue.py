import bpy,math,sys
from mathutils import Vector,Matrix
R=[('kara',(-.35,-.06,-.06),(0,-.09,-.02),42),('chasse',(-.42,.06,-.05),(0,.05,0),42),('papillon',(-.40,.0,-.05),(0,0,0),40),('kunai',(-.40,-.08,-.05),(0,-.09,0),36),('pist',(-.42,.06,-.10),(0,-.05,-.05),36),('pompe',(-1.05,.10,-.10),(0,-.02,-.14),46),('sniper',(-1.35,.12,-.20),(0,-.01,-.26),46)]
for n,p,c,f in R:
    bpy.ops.wm.open_mainfile(filepath=f'/tmp/w/{n}.blend');S=bpy.context.scene;S.world=bpy.data.worlds.new('q');S.world.use_nodes=True;b=S.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.55,.75,1,1);b.inputs[1].default_value=.8
    l=bpy.data.lights.new('s','SUN');l.energy=4;l.color=(1,.9,.75);l.angle=.05;o=bpy.data.objects.new('s',l);o.rotation_euler=Vector((-.7,.9,.3)).to_track_quat('Z','Y').to_euler();S.collection.objects.link(o)
    if n=='papillon':
        bpy.data.objects['manche1'].rotation_euler=(.0,0,0);bpy.data.objects['manche1'].matrix_world=Matrix.Translation((0,0,-.0072))@Matrix.Rotation(.5,4,'X')@Matrix.Translation((0,0,.0072))
    S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=True;S.render.resolution_x=700;S.render.resolution_y=360;S.view_settings.view_transform='Standard';cam=bpy.data.cameras.new('c');cam.angle=math.radians(f);cam.clip_start=.01;co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);P=Vector(p);D=Vector(c)-P;z=-D.normalized();x=Vector((0,1,0)).cross(z).normalized();y=z.cross(x);M=Matrix((x,y,z)).transposed().to_4x4();M.translation=P;co.matrix_world=M;S.camera=co;S.render.filepath=f'/tmp/pr/k_{n}.png';bpy.ops.render.render(write_still=True)
