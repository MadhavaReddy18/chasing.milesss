import bpy,numpy as np,time,sys
from mathutils import Vector,Matrix,Quaternion
src=open('char1.py').read().replace("filepath='human.blend'","filepath='char.blend'").replace("body=bpy.data.objects['Human']","body=bpy.data.objects['Body']").split("if __name__=='__main__':")[0]
exec(src)
sc=bpy.context.scene; sc.render.fps=120
CURL=dict(FingerBase=float(sys.argv[1]) if len(sys.argv)>1 else 0, HandFinger1=0)
def fingers(frame,k):
    for sd,s in (('Left',1),('Right',-1)):
        hb=arm.data.bones[sd+'Hand']; d=np.array(hb.vector.normalized()); th=arm.data.bones[sd[0]+'Thumb']; t=np.array((th.tail_local-hb.head_local).normalized())
        n=np.cross(d,t)*s; n/=np.linalg.norm(n); axis=t-d*(t@d); axis/=np.linalg.norm(axis)  # flex about the thumb-side axis
        for b,a in ((sd+'FingerBase',CURL['FingerBase']),(sd+'HandFinger1',CURL['HandFinger1']),(sd[0]+'Thumb',0)):
            rb=np.array(arm.data.bones[b].matrix_local)[:3,:3]; ax=rb.T@(axis if 'Thumb' not in b else d)
            pb=arm.pose.bones[b]; pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=Quaternion(Vector(ax),np.radians(a*k)*s*SGN); pb.keyframe_insert('rotation_quaternion',frame=frame)
SGN=-1
# natural wrist + fingers follow the hand
for sd in('Left','Right'):
    for b in (sd+'Hand',sd+'FingerBase',sd[0]+'Thumb'):
        pass
_N=N
HOLD=[b for b in N if 'Hand' in b or 'Finger' in b or 'Thumb' in b]
_orig=pose_at
def pose2(i,frame,blend=1.):
    global N
    keep=N; PM=None
    N=[('~'+n if n in HOLD else n) for n in _N]
    _orig(i,frame,blend); N=keep; fingers(frame,blend)
if __name__=='__main__':
    PRE=40; tot=PRE+3*T
    for f in range(0,PRE+1): k=min(1,f/34); pose2(0,f,k*k*(3-2*k))
    for f in range(1,3*T+1): pose2(f,PRE+f)
    sc.frame_start=0; sc.frame_end=tot
    col=bpy.data.objects['Collide']; m=col.modifiers.new('c','COLLISION'); col.collision.thickness_outer=.004; col.collision.cloth_friction=8; col.collision.damping=.5
    def cloth(ob,shrink,q=6,bend=.03):
        c=ob.modifiers.new('cloth','CLOTH'); s=c.settings; s.quality=q; s.mass=.16; s.air_damping=1.5; s.tension_stiffness=s.compression_stiffness=12; s.shear_stiffness=6; s.bending_stiffness=bend; s.tension_damping=s.compression_damping=6; s.shear_damping=4; s.bending_damping=.4
        s.vertex_group_mass='pin'; s.pin_stiffness=1; s.shrink_min=shrink; c.collision_settings.distance_min=.003; c.collision_settings.collision_quality=2; c.collision_settings.use_self_collision=False
        c.point_cache.frame_start=0; c.point_cache.frame_end=tot; return c
    sh_=bpy.data.objects['Shorts']; cloth(sh_,-.02,bend=.15); k=sh_.modifiers.new('c','COLLISION'); sh_.collision.thickness_outer=.004; sh_.collision.cloth_friction=4
    cloth(bpy.data.objects['Shirt'],-.03)
    if MOTION=='knee':          # high knees push the shorts up: hold them softly to the thigh so they fall back
        g_=sh_.vertex_groups['pin']
        for v_ in sh_.data.vertices:
            w_=0.
            for q_ in v_.groups:
                if q_.group==g_.index: w_=q_.weight
            g_.add([v_.index],max(w_,.55),'REPLACE')
    w=bpy.data.objects.new('wind',None); sc.collection.objects.link(w); w.location=(0,-3,1); w.rotation_euler=(-np.pi/2,0,0)
    bpy.context.view_layer.objects.active=w; bpy.context.view_layer.update()
    try:
        with bpy.context.temp_override(object=w,active_object=w): bpy.ops.object.forcefield_toggle()
        w.field.type='WIND'; w.field.strength=dict(jog=9,walk=3.5,stroll=2,run=12).get(MOTION,1.2); w.field.noise=2.5; w.field.flow=0
    except Exception as ex: print('wind',ex)
    names=[x.name for x in sc.objects if x.type=='MESH' and x.name!='Collide' and x.name!='pc']
    
    for q_ in ('Body','Shirt','Shorts'): bm=bpy.data.objects[q_].modifiers.new('ss','SUBSURF'); bm.levels=1
    
    arm.data.pose_position='REST'
    for q_ in sc.objects:
        for m_ in getattr(q_,'modifiers',[]):
            if m_.type in('CLOTH','COLLISION'): m_.show_viewport=False
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); rs_={}
    for n in names:
        me=bpy.data.objects[n].evaluated_get(dg).data; a=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',a); rs_[n]=a.reshape(-1,3)
    np.savez('rest.npz',**rs_); arm.data.pose_position='POSE'
    for q_ in sc.objects:
        for m_ in getattr(q_,'modifiers',[]):
            if m_.type in('CLOTH','COLLISION'): m_.show_viewport=True
    out={n:[] for n in names}; heads=[]; fore=[]; t0=time.time()
    for f in range(0,tot+1):
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
        if f>=PRE+T:
            for n in names:
                e=bpy.data.objects[n].evaluated_get(dg); me=e.data; a=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',a); out[n].append(a.reshape(-1,3))
            heads.append(np.array(arm.pose.bones['Head'].matrix)); fore.append(np.array(arm.pose.bones['LeftForeArm'].matrix))
        if f%20==0: print(f,round(time.time()-t0,1),flush=True)
    K=len(out['Body'])-1  # 2T
    cyc={}
    def loop(A):
        A=np.array(A); r=A[T:2*T].copy(); W_=26
        for i in range(T-W_,T):
            w=(i-(T-W_)+1)/W_; w=w*w*(3-2*w); r[i]=A[T+i]*(1-w)+A[i]*w
        return r
    for n in names: cyc[n]=loop(out[n]).astype('f')
    cyc['_head']=np.array(heads)[T:2*T]; cyc['_fore']=np.array(fore)[T:2*T]
    np.savez(f'cycle_{MOTION}.npz',**cyc)
    # topology after subdivision
    dg=bpy.context.evaluated_depsgraph_get()
    for n in names:
        o_=bpy.data.objects[n]; me=bpy.data.meshes.new_from_object(o_.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); vg=[g.name for g in o_.vertex_groups]
        o_.modifiers.clear(); o_.data=me
    for x in ('Collide','wind'): bpy.data.objects.remove(bpy.data.objects[x])
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest_head=np.array(arm.data.bones['Head'].matrix_local); np.save('rest_head.npy',rest_head); np.save('rest_fore.npy',np.array(arm.data.bones['LeftForeArm'].matrix_local))
    bpy.ops.wm.save_as_mainfile(filepath='char_baked.blend')
    SKIP=1; exec(open('prev.py').read()); rows=[]
    for i in ([int(T*q/5) for q in range(5)] if INPLACE else (0,18,36,54,72)):
        for n in names:
            me=bpy.data.objects[n].data; me.vertices.foreach_set('co',cyc[n][i].ravel()); me.update()
        prev([((3,1,.95),(0,0,.95),1.95),((1.4,3,1.2),(0,0,.95),1.95)],f'/tmp/c{i}.png',res=(380,640),spp=8); rows.append(cv2.imread(f'/tmp/c{i}.png'))
    cv2.imwrite(f'cyc_{MOTION}.jpg',np.hstack(rows))
