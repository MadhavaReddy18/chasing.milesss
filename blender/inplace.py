# warm-up moves done on the spot. Runs inside char1.py: overrides T,Qc,Lc,vel. Facing -Y, left is +X.
IPC={'knee':('14_14',14.70,2.19,273),'bend':('86_02',11.10,2.40,273),'swing':('42_01',.5,.1,182)}[MOTION]
J,D=parse(f'/home/claude/dl/{IPC[0]}.bvh'); D=D[1:]; P,Q=fk(J,D); N=[j['n'] for j in J]
S=.888/sum(np.linalg.norm(J[N.index(b)]['o']) for b in('LeftLeg','LeftFoot')); hips=P[:,0]*S; T=IPC[3]
slerp=lambda a,b,w:(R.from_matrix(a)*R.from_rotvec((R.from_matrix(a).inv()*R.from_matrix(b)).as_rotvec()*w)).as_matrix()
def at(x):
    i=int(x); f=x-i; return np.array([slerp(Q[i,j],Q[i+1,j],f) for j in range(len(J))]),hips[i]*(1-f)+hips[i+1]*f
if MOTION=='swing': q0,h0=at(IPC[1]*120); Qc=np.repeat(q0[None],T,0); Lc=np.repeat(h0[None],T,0)
else:
    a0=IPC[1]*120; n=IPC[2]*120; F_=[at(a0+n*i/T) for i in range(T)]; Qc=np.array([f[0] for f in F_]); Lc=np.array([f[1] for f in F_])
    qe,he=at(a0+n); drift=he-Lc[0]; Lc=Lc-np.arange(T)[:,None]/T*drift
    dq=[(R.from_matrix(Qc[0,j])*R.from_matrix(qe[j]).inv()).as_rotvec() for j in range(len(J))]; print('seam deg max',np.degrees(max(np.linalg.norm(x) for x in dq)).round(1),'drift',drift.round(3))
    for i in range(T):          # spread the seam difference over the last 45%
        w=np.clip((i/T-.55)/.45,0,1); w=w*w*(3-2*w)
        for j in range(len(J)): Qc[i,j]=R.from_rotvec(dq[j]*w).as_matrix()@Qc[i,j]
l=Qc[:,0]@(C@np.array([1.,0,0])); l=l.mean(0); g=P[:,N.index('LeftUpLeg')]-P[:,N.index('RightUpLeg')]
i0=int(IPC[1]*120); l=g[i0:i0+max(2,int(IPC[2]*120))].mean(0); f=np.array([l[1],-l[0]]); yaw=np.arctan2(f[0],-f[1]); Ry=R.from_euler('z',-yaw).as_matrix(); print('yaw',np.degrees(yaw))
Qc=Ry@Qc; Lc=Lc@Ry.T; Lc[:,:2]-=Lc[:,:2].mean(0); vel=np.zeros(3)
UP=[j for j,q in enumerate(N) if not any(k in q for k in('UpLeg','Leg','Foot','Toe')) and j>0 and 'Hip' not in q and 'LHip' not in q]
LEGJ={sd:[N.index(sd+k) for k in('UpLeg','Leg','Foot','ToeBase')] for sd in('Left','Right')}
rx=lambda d:R.from_euler('x',d,degrees=True).as_matrix()     # +x turns the front (-Y) down
ph_=np.arange(T)/T*2*np.pi
spine=N.index('Spine1') if 'Spine1' in N else N.index('Spine')
def lean(i): u=Qc[i,spine]@(C@np.array([0,1.,0])); return np.degrees(np.arctan2(-u[1],u[2]))
if MOTION=='knee':
    L_0=np.array([lean(i) for i in range(T)]); print('chest lean',L_0.min().round(1),L_0.max().round(1))
    for i in range(T):
        c=rx(-(max(L_0[i]-4,0)*.6)); 
        for j in UP: Qc[i,j]=c@Qc[i,j]
if MOTION=='bend':               # small knee bends: about 10 cm, not a deep squat
    st=int(np.argmax(Lc[:,2])); q0=Qc[st].copy(); top=Lc[st].copy(); dep=top[2]-Lc[:,2]; k=.11/dep.max(); print('recorded depth',dep.max().round(3))
    for i in range(T):
        for j in range(len(J)): Qc[i,j]=slerp(q0[j],Qc[i,j],.5 if j in UP or j==0 else 1.)
        Lc[i]=[0,(Lc[i]-top)[1]*.35,top[2]-dep[i]*k]
if MOTION=='swing':              # right leg swings, left hand on the rail
    th=9+34*np.sin(ph_)          # + = forward
    L0=lean(0); print('stand lean',L0)
    al=lambda a,b:R.align_vectors(np.array(b)[None]/np.linalg.norm(b),np.array(a)[None]/np.linalg.norm(a))[0].as_matrix()
    d0=lambda j,ch:Qc[0,j]@(C@J[ch]['o'])
    q=LEGJ['Right']; B1=al(d0(q[0],q[1]),[-.035,0,-1]); B2=al(d0(q[1],q[2]),[-.0,0,-1]); Qc[:,q[0]]=B1@Qc[:,q[0]]; Qc[:,q[1]]=B2@Qc[:,q[1]]
    ra=[N.index('Right'+k) for k in('Arm','ForeArm','Hand')]; B3=al(d0(ra[0],ra[1]),[-.26,.10,-1]); B4=al(d0(ra[1],ra[2]),[-.20,-.42,-1])
    for i in range(T):
        for j in UP: Qc[i,j]=rx(-(L0-7.)-(13 if N[j] in('Neck','Neck1','Head') else 0))@Qc[i,j]
    d0=lambda j,ch:Qc[0,j]@(C@J[ch]['o']); B3=al(d0(ra[0],ra[1]),[-.26,.10,-1]); B4=al(d0(ra[1],ra[2]),[-.20,-.42,-1]); Qc[:,ra[0]]=B3@Qc[:,ra[0]]; Qc[:,ra[1]]=B4@Qc[:,ra[1]]; Qc[:,ra[2]]=B4@Qc[:,ra[2]]
    for i in range(T):
        u=rx(-1.0-.07*th[i]); 
        for j in UP: Qc[i,j]=u@Qc[i,j]
        kb=10+12*max(0,-np.sin(ph_[i]+.5))+6*max(0,np.sin(ph_[i])); q=LEGJ['Right']
        s_=np.eye(3)
        for a,j in enumerate(q): Qc[i,j]=s_@rx(-th[i]+(kb if a else 0)+(12 if a>1 else 0))@Qc[i,j]
        for j in (N.index('RightArm'),N.index('RightForeArm'),N.index('RightHand')): Qc[i,j]=rx(.45*(th[i]-8))@Qc[i,j]
        Lc[i]=Lc[i]*[0,0,1]+[.022,.008*np.sin(ph_[i]),-.012]
