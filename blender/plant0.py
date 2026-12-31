# foot locking for moves on the spot: the standing foot stays flat and still, legs follow with IK
from scipy.spatial.transform import Rotation as Ro_
exec(open('plant.py').read().split('def plant():')[0])
def plant0():
    G0=[_glob(i) for i in range(T)]; fix={}; info={}
    STAND={'knee':None,'bend':('Left','Right'),'swing':('Left',)}[MOTION]; FREE={'swing':('Right',)}.get(MOTION,())
    for sd,s in(('Left',1),('Right',-1)):
        o=bpy.data.objects['Outsole_'+sd[0]]; P0=np.array([v.co[:] for v in o.data.vertices]); tw=np.clip((-.135-P0[:,1])/.05,0,1); tw=tw*tw*(3-2*tw)
        F,To=sd+'Foot',sd+'ToeBase'; rF,rT=rest[F],rest[To]; h=np.c_[P0,np.ones(len(P0))]
        def sole(MF,MT,h=h,rF=rF,rT=rT,tw=tw): return (h@(MF@np.linalg.inv(rF)).T)[:,:3]*(1-tw[:,None])+(h@(MT@np.linalg.inv(rT)).T)[:,:3]*tw[:,None]
        D_=np.array([G0[i][F][:3,:3]@rF[:3,:3].T for i in range(T)]); an=np.array([G0[i][F][:3,3] for i in range(T)])
        if STAND is None: 
            z=an[:,2]-np.percentile(an[:,2],8); con=z<.022
        else: con=np.full(T,sd in STAND)
        a0,ln=0,0
        for a in range(T):
            n_=0
            while n_<T and con[(a+n_)%T]: n_+=1
            if n_>ln: a0,ln=a,n_
        w=np.zeros(T)
        if ln==T: w[:]=1
        elif ln:
            B=16
            for x in range(-B,ln+B): w[(a0+x)%T]=max(w[(a0+x)%T],sm((x+B)/B) if x<0 else 1 if x<ln else 1-sm((x-ln+1)/B))
        mid=[(a0+int(ln*q))%T for q in np.linspace(.2,.8,9)] if ln else [int(T*.0)]
        Db=Ro_.from_matrix(D_[mid]).mean().as_matrix(); ty=np.radians(7*s); Z=Ro_.from_euler('z',ty).as_matrix()
        if sd in FREE: Db=np.eye(3); Z=np.eye(3); q_=Qc[0,LEGJ[sd][2]]; 
        Dn=D_@Db.T@Z; Rf=np.zeros((T,3,3)); Rt=np.zeros((T,3,3)); flat=Z
        for i in range(T):
            r0=Ro_.from_matrix(Dn[i]); d=(r0*Ro_.from_rotvec((r0.inv()*Ro_.from_matrix(flat)).as_rotvec()*w[i])).as_matrix(); pf=Ro_.from_matrix(d).as_euler('ZXY',degrees=True)[1]; bend=np.clip(pf,0,30)*w[i]
            Rf[i]=d@rF[:3,:3]; Rt[i]=d@Ro_.from_euler('x',-bend,degrees=True).as_matrix()@rT[:3,:3]
        info[sd]=dict(a0=a0,ln=ln,w=w,Rf=Rf,Rt=Rt,sole=sole,an=an); print(sd,'stance',a0,ln,'of',T)
    def low(sd,i,ank):
        I=info[sd]; F,To=sd+'Foot',sd+'ToeBase'; MF=np.eye(4); MF[:3,:3]=I['Rf'][i]; MF[:3,3]=ank; MT=MF@np.linalg.inv(rest[F])@rest[To]; MT[:3,:3]=I['Rt'][i]; return I['sole'](MF,MT)[:,2].min()
    # height of the ankle when the shoe is flat on the ground
    hz={sd:-low(sd,(info[sd]['a0']+info[sd]['ln']//2)%T,np.zeros(3)) for sd in info if info[sd]['ln']}
    sup=np.mean([info[sd]['an'][(info[sd]['a0']+np.arange(info[sd]['ln']))%T,2].mean()-hz[sd] for sd in hz]) if MOTION!='bend' else np.mean([info[sd]['an'][int(np.argmax(Lc[:,2])),2]-hz[sd] for sd in hz])
    root=np.array([0,0,-sup+(.03 if MOTION=='swing' else 0)]); tgt={}
    for sd in info:
        I=info[sd]; an=I['an']+root; t_=an.copy()
        if I['ln']:
            ids=(I['a0']+np.arange(I['ln']))%T; c=an[ids].mean(0); 
            if MOTION=='bend': c[0]=np.sign(c[0])*max(abs(c[0]),.135); c[1]=np.mean([(info[q]['an'][:,1]).mean() for q in info])+(.0)
            if MOTION=='swing': c[0]=.045; c[1]=(info[sd]['an'][:,1]).mean()*0+.055
            c[2]=hz[sd]-.0008; off=c-an; 
            for i in range(T): t_[i]=an[i]+off[i]*I['w'][i]
        for i in range(T):
            if I['w'][i]<1: l_=low(sd,i,t_[i]); t_[i,2]+=max(0,(.022 if sd in FREE else .035*min(1,3*(1-I['w'][i])))*(1 if sd not in FREE else 1-I['w'][i])-l_)
        if I['ln']<T: t_=np.stack([_circ(t_[:,k],7. if sd in FREE else 1.6) for k in range(3)],1)
        tgt[sd]=t_
    need=np.zeros(T)
    for i in range(T):
        g=_glob(i,root=root)
        for sd in info:
            hip,kn,an=[g[sd+k][:3,3] for k in('UpLeg','Leg','Foot')]; mx=(np.linalg.norm(kn-hip)+np.linalg.norm(an-kn))*.996; r=tgt[sd][i]-hip; hr=r[0]**2+r[1]**2
            if info[sd]['w'][i]>.02: need[i]=max(need[i],(-r[2]-np.sqrt(max(mx*mx-hr,1e-6)))*min(1,info[sd]['w'][i]*3))
    if MOTION!='knee': need[:]=need.max()
    else: need=np.maximum(_circ(np.array([max(need[(i+k)%T] for k in range(-10,11)) for i in range(T)]),6),need)
    print('hips lowered mm',(need.min()*1000).round(1),(need.max()*1000).round(1)); Lc[:,2]-=need
    for sd in info:
        U,L_,F,To=[sd+k for k in('UpLeg','Leg','Foot','ToeBase')]; fu=np.zeros((T,3,3)); fl=np.zeros((T,3,3)); er=0
        for i in range(T):
            g=_glob(i,root=root); hip=g[U][:3,3]; kn=g[L_][:3,3]; an=g[F][:3,3]; tg=tgt[sd][i]; l1=np.linalg.norm(kn-hip); l2=np.linalg.norm(an-kn)
            ax=tg-hip; dd=np.linalg.norm(ax); dist=min(dd,(l1+l2)*.9985); er=max(er,(dd-dist)*1000); ax/=dd; side=kn-hip-ax*((kn-hip)@ax); fw=np.array([.12*(1 if sd=='Left' else -1),-1.,0]); fw-=ax*(fw@ax); fw/=np.linalg.norm(fw)
            side=side+fw*.03*info[sd]['w'][i]+(fw*.12 if MOTION=='bend' else 0); side/=np.linalg.norm(side)
            c=np.clip((l1*l1+dist*dist-l2*l2)/(2*l1*dist),-1,1); k2=hip+ax*l1*c+side*l1*np.sqrt(max(0,1-c*c)); a2=hip+ax*dist
            fu[i]=align(kn-hip,k2-hip)@g[U][:3,:3]; fl[i]=align(an-kn,a2-k2)@g[L_][:3,:3]
        fix[U]=fu; fix[L_]=fl; fix[F]=info[sd]['Rf']; fix[To]=info[sd]['Rt']; print(sd,'short of target mm',round(er,1))
    if MOTION=='swing':          # left hand rests on the rail
        arm_={k:np.zeros((T,3,3)) for k in('LeftArm','LeftForeArm')}
        for i in range(T):
            g=_glob(i,fix,root); s0,e0,h0=[g['Left'+k][:3,3] for k in('Arm','ForeArm','Hand')]; tg=np.array([.47,-.10,1.045]); l1=np.linalg.norm(e0-s0); l2=np.linalg.norm(h0-e0)
            ax=tg-s0; dd=np.linalg.norm(ax); dist=min(dd,(l1+l2)*.99); ax/=dd; side=np.array([.55,.8,-.1]); side-=ax*(side@ax); side/=np.linalg.norm(side); c=np.clip((l1*l1+dist*dist-l2*l2)/(2*l1*dist),-1,1)
            e2=s0+ax*l1*c+side*l1*np.sqrt(1-c*c); h2=s0+ax*dist
            for k,m in(('LeftArm',align(e0-s0,e2-s0)),('LeftForeArm',align(h0-e0,h2-e2))): arm_[k][i]=m@g[k][:3,:3]
        fix.update(arm_)
        print('rail hand gap mm',round((dd-dist)*1000,1))
    return fix,root
FIX,ROOT=plant0()
