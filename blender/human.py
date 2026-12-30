import bpy,os,sys,shutil,addon_utils
p=bpy.utils.user_resource('EXTENSIONS',path='user_default',create=True); print(p)
d=os.path.join(p,'mpfb')
if not os.path.exists(d): shutil.copytree('/home/claude/dl/mpfb_x',d)
try: print([r.module for r in bpy.context.preferences.extensions.repos])
except Exception as e: print(e)
bpy.ops.wm.read_factory_settings(use_empty=True)
m=addon_utils.enable('bl_ext.user_default.mpfb',default_set=True); print(m)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
md=TargetService.get_default_macro_info_dict(); print(md)
md.update(gender=1.0,age=0.5,muscle=0.62,weight=0.42,height=0.55,proportions=0.7)
md['race']=dict(asian=0.25,caucasian=0.5,african=0.25)
o=HumanService.create_human(macro_detail_dict=md)
print(o.dimensions,len(o.data.vertices),[g.name for g in o.vertex_groups if 'helper' in g.name or 'joint' not in g.name][:80],len(o.vertex_groups))
r=HumanService.add_builtin_rig(o,'cmu_mb'); print(r)
arm=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
for b in arm.data.bones: print(b.name,b.parent.name if b.parent else None,[round(v,3) for v in (arm.matrix_world@b.head_local)],[round(v,3) for v in (arm.matrix_world@b.tail_local)])
print([ (m.name,m.type) for m in o.modifiers], bpy.data.materials.keys())
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/human.blend')
