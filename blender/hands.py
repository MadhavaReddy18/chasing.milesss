# relaxed runner's hand: curl the fingers with the detailed MakeHuman rig, keep only the resulting hand vertices
import bpy,numpy as np,addon_utils
from mathutils import Matrix,Vector
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
src=open('t1.py').read(); a=src.index('md=TargetService'); b=src.index('r=HumanService.add_builtin_rig'); exec(src[a:b])
HumanService.add_builtin_rig(o,'default'); arm=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
o.modifiers['Hide helpers'].show_viewport=False; bpy.context.view_layer.update()
def ev():
    dg=bpy.context.evaluated_depsgraph_get(); m=o.evaluated_get(dg).to_mesh(); return np.array([v.co[:] for v in m.vertices])
V0=ev(); B=arm.data.bones
for sd,s in (('L',1),('R',-1)):
    k=B['metacarpal2.'+sd]; d=np.array((B['finger3-1.'+sd].head_local-B['wrist.'+sd].head_local).normalized()); side=np.array((B['finger2-1.'+sd].head_local-B['finger5-1.'+sd].head_local).normalized()); side-=d*(side@d); side/=np.linalg.norm(side)
    for f in range(2,6):
        for j,ang in enumerate((38+4*(f-2),52+3*(f-2),34)):
            b=B[f'finger{f}-{j+1}.{sd}']; ax=np.array(b.matrix_local)[:3,:3].T@side; pb=arm.pose.bones[b.name]; pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=Matrix.Rotation(np.radians(-ang*s),4,Vector(ax)).to_quaternion()
    nrm=np.cross(d,side); t0=np.array((B['finger1-3.'+sd].tail_local-B['finger1-1.'+sd].head_local).normalized())
    from scipy.spatial.transform import Rotation as Ro
    best=min((-1,1),key=lambda g:-(Ro.from_rotvec(nrm/np.linalg.norm(nrm)*g*.5).apply(t0)@d)); palm=np.cross(side,d)*s; 
    base=Ro.from_rotvec(nrm/np.linalg.norm(nrm)*best*np.radians(34))
    for j in range(3):
        b=B[f'finger1-{j+1}.{sd}']; L=np.array(b.matrix_local)[:3,:3]; pb=arm.pose.bones[b.name]; pb.rotation_mode='QUATERNION'
        if j==0: r=Ro.from_rotvec(d*np.radians(-28*s))*base
        else: r=Ro.from_rotvec(side/np.linalg.norm(side)*0+(nrm/np.linalg.norm(nrm))*best*np.radians((0,16,24)[j]))
        pb.rotation_quaternion=Matrix((L.T@r.as_matrix()@L).tolist()).to_quaternion()
bpy.context.view_layer.update(); V1=ev(); mv=np.linalg.norm(V1-V0,axis=1); print('moved',(mv>1e-4).sum(),mv.max())
np.savez('hands.npz',V=V1,moved=mv>1e-5)
me=bpy.data.meshes.new('x'); body={v.index for v in o.data.vertices if any(o.vertex_groups[g.group].name=='body' for g in v.groups)}
me.from_pydata([tuple(v) for v in V1],[],[tuple(p.vertices) for p in o.data.polygons if all(i in body for i in p.vertices)]); q=bpy.data.objects.new('x',me); bpy.context.collection.objects.link(q); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o.hide_render=True
SKIP=1; exec(open('prev.py').read()); h=np.array(B['finger3-1.L'].head_local)
prev([(tuple(h+np.array(x)),tuple(h),.28) for x in ((1,0,.1),(-1,0,.1),(0,-1,.2),(0,1,.2))],'hands.jpg',res=(420,420),spp=8)
