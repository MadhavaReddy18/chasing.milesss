import bpy,numpy as np,sys
from mathutils import Matrix,Vector
from bvh import *
from scipy.spatial.transform import Rotation as R
bpy.ops.wm.open_mainfile(filepath='human.blend')
arm=bpy.data.objects['Human.rig']; body=bpy.data.objects['Human']
print(arm.matrix_world, body.matrix_world, body.parent)
import os
MOTION=os.environ.get('MOTION','jog'); CLIP={'jog':('02_03',40,91),'walk':('08_01',67,121),'stroll':('02_01',100,133),'run':('09_08',31,91),'over':('02_03',40,91),'quick':('02_03',40,91),'mid':('02_03',40,91),'heel':('02_03',40,91),'me':('02_03',40,91)}.get(MOTION,('08_01',67,121)); INPLACE=MOTION in('knee','bend','swing')
J,D=parse(f'/home/claude/dl/{CLIP[0]}.bvh'); D=D[1:]; P,Q=fk(J,D); N=[j['n'] for j in J]
T0,T=CLIP[1:]; _l=sum(np.linalg.norm(J[N.index(b)]['o']) for b in ('LeftLeg','LeftFoot')); S=.888/_l; print('leg units',_l)
# loop: phase i in [0,T): blend(frame T0+i , frame T0+i-T or +T) near the seam
W=30
def qi(a): return R.from_matrix(a)
hips=P[:,0]*S; vel=(hips[T0+T]-hips[T0])/T   # m per mocap frame
loc=hips-np.arange(len(hips))[:,None]*vel
loc=loc-loc[T0:T0+T].mean(0)
Qc=np.zeros((T,len(J),3,3)); Lc=np.zeros((T,3))
for i in range(T):
    w=np.clip((i-(T-W))/W,0,1); w=w*w*(3-2*w)     # approaching the seam, fade to the pre-roll
    a=T0+i; b=T0+i-T
    if w>0:
        for j in range(len(J)):
            r0=R.from_matrix(Q[a,j]); r1=R.from_matrix(Q[b,j]); Qc[i,j]=(r0*R.from_rotvec((r0.inv()*r1).as_rotvec()*w)).as_matrix()
        Lc[i]=loc[a]*(1-w)+loc[b]*w
    else: Qc[i]=Q[a]; Lc[i]=loc[a]
# yaw so that travel is exactly -Y
yaw=np.arctan2(vel[0],-vel[1]); Ry=R.from_euler('z',-yaw).as_matrix(); print('yaw',np.degrees(yaw),'speed',np.linalg.norm(vel[:2])*120)
Qc=Ry@Qc; Lc=Lc@Ry.T
def align(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); s=np.linalg.norm(v); c=a@b
    return np.eye(3) if s<1e-6 else R.from_rotvec(v/s*np.arctan2(s,c)).as_matrix()
A={}
for b in arm.data.bones:
    n=b.name; A[n]=np.eye(3)
    if n in N and any(k in n for k in ('UpLeg','Leg','Foot','Arm','Hand','Toe','Finger')):
        i=N.index(n); ch=[j for j in J if j['p']==i and np.linalg.norm(j['o'])>0.05]
        o=C@(ch[0]['o'] if ch else J[i].get('e',np.array([0,0,1.])))
        t=np.array(b.tail_local-b.head_local)
        A[n]=align(t,o)
order=[b for b in arm.data.bones]  # parents first
order.sort(key=lambda b:len(b.parent_recursive))
rest={b.name:np.array(b.matrix_local) for b in order}
# landing variants of the jog: k scales the step length, d moves the landing forward (m), p tips the toes (+down) at landing, n frames
VAR={'over':dict(k=1.26,d=.13,p=-15,n=91),'quick':dict(k=.84,d=.0,p=3,n=83),'mid':dict(k=1.,d=-.01,p=9,n=91),'heel':dict(k=1.02,d=.01,p=-13,n=91),'me':dict(k=.92,d=.0,p=2,n=81)}.get(MOTION)
if VAR:
    if VAR['n']!=T:
        n_=VAR['n']; q_=np.zeros((n_,)+Qc.shape[1:]); l_=np.zeros((n_,3))
        for i in range(n_):
            x=i*T/n_; a=int(x); b=(a+1)%T; f_=x-a; l_[i]=Lc[a]*(1-f_)+Lc[b]*f_
            for j in range(len(J)): r0=R.from_matrix(Qc[a,j]); q_[i,j]=(r0*R.from_rotvec((r0.inv()*R.from_matrix(Qc[b,j])).as_rotvec()*f_)).as_matrix()
        Qc,Lc=q_,l_; vel=vel*T/n_; T=n_
    if MOTION in('quick','me'): Lc[:,2]=Lc[:,2].mean()+(Lc[:,2]-Lc[:,2].mean())*.75
if INPLACE: exec(open('inplace.py').read())
exec(open('plant0.py' if INPLACE else 'plant.py').read())
if VAR: vel=vel*VAR['k']
def pose_at(i,frame,blend=1.0):
    i=i%T; PM={}
    for b in order:
        n=b.name; want=FIX[n][i] if n in FIX else Qc[i,N.index(n)]@A[n]@rest[n][:3,:3] if n in N else (PM[b.parent.name]@np.linalg.inv(rest[b.parent.name])@rest[n])[:3,:3]
        if blend<1:
            r1=R.from_matrix(want); r0=R.from_matrix(rest[n][:3,:3]); want=(r0*R.from_rotvec((r0.inv()*r1).as_rotvec()*blend)).as_matrix()
        base=PM[b.parent.name]@np.linalg.inv(rest[b.parent.name])@rest[n] if b.parent else rest[n]
        m=np.eye(4); m[:3,:3]=want; m[:3,3]=base[:3,3]
        if not b.parent: m[:3,3]=rest[n][:3,3]+(Lc[i]+ROOT)*blend
        PM[n]=m; loc_=np.linalg.inv(base)@m; pb=arm.pose.bones[n]; pb.rotation_mode='QUATERNION'
        M=Matrix(loc_.tolist()); q=M.to_quaternion()
        if pb.get('lq') is not None and q.dot(__import__('mathutils').Quaternion(pb['lq']))<0: q.negate()
        pb['lq']=list(q); pb.rotation_quaternion=q; pb.location=M.to_translation()
        pb.keyframe_insert('rotation_quaternion',frame=frame)
        if not b.parent: pb.keyframe_insert('location',frame=frame)
    return PM
np.savez(f'motion_{MOTION}.npz',Qc=Qc,Lc=Lc,v=np.linalg.norm(vel[:2])*120,T=T)
if __name__=='__main__':
    sc=bpy.context.scene; sc.render.fps=120
    for i in range(T): pose_at(i,i+1)
    sc.render.engine='BLENDER_WORKBENCH' 
    sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.render.resolution_x=300; sc.render.resolution_y=420
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=2.1
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.6
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=3; l.rotation_euler=(.6,.5,0); sc.collection.objects.link(l)
    import cv2; rows=[]
    for (loc_,rot) in (((5,0,.95),(np.pi/2,0,np.pi/2)),((0,5,.95),(np.pi/2,0,np.pi))):
        r=[]
        for f in [1+int(T*q/6) for q in range(6)] if INPLACE else (1,16,31,46,61,76):
            sc.frame_set(f); cam.location=loc_; cam.rotation_euler=rot; sc.render.filepath='/tmp/p.png'; bpy.ops.render.render(write_still=True); r.append(cv2.imread('/tmp/p.png'))
        rows.append(np.hstack(r))
    cv2.imwrite(f'pose_{MOTION}.jpg',np.vstack(rows))
