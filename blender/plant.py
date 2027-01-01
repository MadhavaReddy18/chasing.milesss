# foot planting: heel strike -> flat -> toe-off, with leg IK. Runs inside char1.py's namespace after pose_at's data exists.
def _glob(i,fix=None,root=None):
    PM={}
    for b in order:
        n=b.name; base=PM[b.parent.name]@np.linalg.inv(rest[b.parent.name])@rest[n] if b.parent else rest[n]
        if fix is not None and n in fix: want=fix[n][i]
        elif n in N: want=Qc[i,N.index(n)]@A[n]@rest[n][:3,:3]
        else: want=base[:3,:3]
        m=np.eye(4); m[:3,:3]=want; m[:3,3]=base[:3,3]
        if not b.parent: m[:3,3]=rest[n][:3,3]+Lc[i]+(root if root is not None else 0)
        PM[n]=m
    return PM
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def _circ(a,s):
    k=np.exp(-.5*(np.arange(-3*int(np.ceil(s)),3*int(np.ceil(s))+1)/s)**2); k/=k.sum(); m=len(k)//2; return np.convolve(np.concatenate([a[-m:],a,a[:m]]),k,'valid')
def plant():
    G0=[_glob(i) for i in range(T)]; fix={}; info={}; v1=np.linalg.norm(vel[:2])
    for sd,s in (('Left',1),('Right',-1)):
        o=bpy.data.objects['Outsole_'+sd[0]]; P0=np.array([v.co[:] for v in o.data.vertices]); tw=np.clip((-.135-P0[:,1])/.05,0,1); tw=tw*tw*(3-2*tw)
        F,To=sd+'Foot',sd+'ToeBase'; rF,rT=rest[F],rest[To]; h=np.c_[P0,np.ones(len(P0))]
        def sole(MF,MT,h=h,rF=rF,rT=rT,tw=tw): return (h@(MF@np.linalg.inv(rF)).T)[:,:3]*(1-tw[:,None])+(h@(MT@np.linalg.inv(rT)).T)[:,:3]*tw[:,None]
        D=np.array([G0[i][F][:3,:3]@rF[:3,:3].T for i in range(T)]); S0=np.array([sole(G0[i][F],G0[i][To]) for i in range(T)])
        heel=P0[:,1]>P0[:,1].max()-.07; ball=(P0[:,1]<-.12)&(P0[:,1]>-.17); low=S0[:,:,2].min(1); g=np.percentile(low,6)
        sl=lambda k:np.abs((np.roll(S0[:,k,1].mean(1),-1)-S0[:,k,1].mean(1))-v1)*1000
        ok=(np.minimum(sl(heel),sl(ball))<6.5)&(low-g<.06)
        # longest circular run
        best=(0,0); 
        for a in range(T):
            n_=0
            while n_<T and ok[(a+n_)%T]: n_+=1
            if n_>best[1]: best=(a,n_)
        a0,ln=best; idx=lambda x:(a0+x)%T
        mid=[idx(int(ln*q)) for q in np.linspace(.32,.52,8)]
        Db=Ro_.from_matrix(D[mid]).mean().as_matrix(); e=Ro_.from_matrix(Db).as_euler('ZXY',degrees=True); ty=np.radians(5*s); Z=Ro_.from_euler('z',ty).as_matrix()
        Dn=D@Db.T@Z
        if globals().get('VAR'):      # tip the foot just before and at landing
            for x in range(-26,16): Dn[idx(x)]=Dn[idx(x)]@Ro_.from_euler('x',VAR['p']*(sm((x+26)/20) if x<-2 else 1-sm((x+2)/14)),degrees=True).as_matrix()
        E_=Ro_.from_matrix(Dn).as_euler('ZXY',degrees=True)
        w=np.zeros(T)
        for x in range(-9,ln+7): w[idx(x)]=sm((x+9)/9) if x<0 else (1 if x<ln else 1-sm((x-ln+1)/7))
        Rf=np.zeros((T,3,3)); Rt=np.zeros((T,3,3))
        for i in range(T):
            p=E_[i,1]; q=np.sign(p)*max(0,abs(p)-3.5); Ds=Ro_.from_euler('ZXY',[np.degrees(ty),q,E_[i,2]*.15],degrees=True)
            r0=Ro_.from_matrix(Dn[i]); d=(r0*Ro_.from_rotvec((r0.inv()*Ds).as_rotvec()*w[i])).as_matrix()
            pf=Ro_.from_matrix(d).as_euler('ZXY',degrees=True)[1]; bend=np.clip(pf,0,42)*w[i]+np.clip(pf*.12,-6,6)*(1-w[i])
            Rf[i]=d@rF[:3,:3]; Rt[i]=d@Ro_.from_euler('x',-bend,degrees=True).as_matrix()@rT[:3,:3]
        info[sd]=dict(a0=a0,ln=ln,w=w,Rf=Rf,Rt=Rt,sole=sole,bias=e); print(sd,'stance',a0,ln,'bias yaw/pitch/roll',e.round(1))
    def lows(sd,i,PM_,Rf,Rt):   # sole points if the ankle stays where it is
        F,To=sd+'Foot',sd+'ToeBase'; MF=np.eye(4); MF[:3,:3]=Rf; MF[:3,3]=PM_[F][:3,3]; MT=MF@np.linalg.inv(rest[F])@rest[To]; MT[:3,:3]=Rt; return info[sd]['sole'](MF,MT)
    zl={sd:np.array([lows(sd,i,G0[i],info[sd]['Rf'][i],info[sd]['Rt'][i])[:,2].min() for i in range(T)]) for sd in info}
    st={sd:[(info[sd]['a0']+x)%T for x in range(info[sd]['ln'])] for sd in info}
    base=np.mean([zl[sd][st[sd]].mean() for sd in st]); root=np.array([0,0,-base-.004]); print('root lift',root[2])
    fy=lambda y:(VAR['k']*y-VAR['d']) if globals().get('VAR') else y      # fore-aft place of the ankle (forward is -Y)
    # lower the hips just enough that a nearly straight leg still reaches the ground
    need=0
    for sd in ('Left','Right'):
        for i in st[sd]:
            g=_glob(i,root=root); hip,kn,an=[g[sd+k][:3,3] for k in('UpLeg','Leg','Foot')]; tg=an+np.array([0,fy(an[1])-an[1],-(zl[sd][i]+root[2])-.0008]); mx=(np.linalg.norm(kn-hip)+np.linalg.norm(an-kn))*.997; r=tg-hip; hr=r[0]**2+r[1]**2
            need=max(need,-r[2]-np.sqrt(max(mx*mx-hr,1e-6)))
    print('hips lowered mm',round(need*1000,1)); root=root-np.array([0,0,need])
    for sd in ('Left','Right'):
        I=info[sd]; z=zl[sd]+root[2]; a0,ln=I['a0'],I['ln']; dz=np.zeros(T)
        for x in range(ln): dz[(a0+x)%T]=-z[(a0+x)%T]-.0008
        e0,e1=dz[(a0+ln-1)%T],dz[a0]
        for x in range(T-ln): 
            i=(a0+ln+x)%T; u=sm((x+1)/(T-ln+1)); dz[i]=e0*(1-u)+e1*u; c=min(x+1,T-ln-x)*.0016; dz[i]=max(dz[i],min(c,.012)-z[i])
        dz=_circ(dz,1.3); print(sd,'ankle shift mm',(dz.min()*1000).round(1),(dz.max()*1000).round(1))
        U,L_,F,To=[sd+k for k in('UpLeg','Leg','Foot','ToeBase')]; fu=np.zeros((T,3,3)); fl=np.zeros((T,3,3))
        for i in range(T):
            g=_glob(i,root=root); hip=g[U][:3,3]; kn=g[L_][:3,3]; an=g[F][:3,3]; tg=an+np.array([0,fy(an[1])-an[1],dz[i]]); l1=np.linalg.norm(kn-hip); l2=np.linalg.norm(an-kn)
            ax=tg-hip; dist=min(np.linalg.norm(ax),(l1+l2)*.9985); ax/=np.linalg.norm(ax); side=kn-hip-ax*((kn-hip)@ax); 
            if np.linalg.norm(side)<.004: side=np.array([0,-1.,0]); side-=ax*(side@ax)
            side/=np.linalg.norm(side); c=(l1*l1+dist*dist-l2*l2)/(2*l1*dist); k2=hip+ax*l1*c+side*l1*np.sqrt(max(0,1-c*c)); a2=hip+ax*dist
            fu[i]=align(kn-hip,k2-hip)@g[U][:3,:3]; fl[i]=align(an-kn,a2-k2)@g[L_][:3,:3]
        fix[U]=fu; fix[L_]=fl; fix[F]=I['Rf']; fix[To]=I['Rt']
    return fix,root
from scipy.spatial.transform import Rotation as Ro_
FIX,ROOT=plant()
