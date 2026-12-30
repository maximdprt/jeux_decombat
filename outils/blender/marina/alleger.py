import bpy,sys,numpy as np
n,tri,haut=sys.argv[1],int(sys.argv[2]),float(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;bpy.ops.wm.ply_import(filepath=f'/tmp/{n}_a.ply');o=S.objects[0];bpy.context.view_layer.objects.active=o;o.select_set(True)
import bmesh
bm=bmesh.new();bm.from_mesh(o.data)
# garde les gros morceaux seulement
vu=set();L=[]
for v in bm.verts:
    if v.index in vu:continue
    p=[v];vu.add(v.index);c=[]
    while p:
        a=p.pop();c.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b.index not in vu:vu.add(b.index);p.append(b)
    L.append(c)
L.sort(key=len,reverse=True);print('morceaux',[len(c) for c in L[:8]])
g=[v for c in L[1:] if len(c)<len(L[0])*.01 for v in c];bmesh.ops.delete(bm,geom=g,context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
z=np.array([v.co for v in o.data.vertices]);lo,hi=z.min(0),z.max(0);s=haut/(hi[1]-lo[1]);cx=(z[z[:,1]<lo[1]+.1*(hi[1]-lo[1])][:,0].min()+z[z[:,1]<lo[1]+.1*(hi[1]-lo[1])][:,0].max())/2
for v in o.data.vertices:v.co=((v.co.x-cx)*s,(v.co.y-lo[1])*s,(v.co.z-(lo[2]+hi[2])/2)*s)
m=o.modifiers.new('d','DECIMATE');m.ratio=tri/len(o.data.polygons);m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.002,area_weight=.3);bpy.ops.uv.pack_islands(rotate=True,margin=.003);bpy.ops.object.mode_set(mode='OBJECT')
me=o.data;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.calc_loop_triangles();uv=me.uv_layers.active.data;key={};V=[];F=[]
for t in me.loop_triangles:
    r=[]
    for li in t.loops:
        k=(me.loops[li].vertex_index,round(uv[li].uv[0],5),round(uv[li].uv[1],5))
        if k not in key:key[k]=len(V);V.append(k)
        r.append(key[k])
    F.append(r)
vi=np.array([k[0] for k in V]);P=np.array([v.co for v in me.vertices]);Nn=np.array([v.normal for v in me.vertices]);np.savez(f'/tmp/{n}_uv.npz',p=P[vi],n=Nn[vi],uv=np.array([[k[1],k[2]] for k in V]),f=np.array(F),vi=vi);print('sommets',len(P),len(V),'triangles',len(F))
