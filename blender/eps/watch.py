_b=open('bench.py').read(); _b=_b[:_b.index('PH=54;')].replace("('bananas_bunch',)","('none',)").replace("bpos=(bx+.03,by+.115,zb+.001)","bpos=(bx+.115,by+.052,zb+.001)").replace("to.location=(bx+.02,by-.225,zb+.001)","to.location=(bx+.10,by-.145,zb+.001)")
exec(_b)
W=append('digital_wrist_watch'); R_=.0243; piv=.0165
obs_=[]
for o in W:
    me=o.data.copy(); co=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)+np.array(o.location,'f')
    y=co[:,1].copy(); z=co[:,2].copy(); s_=np.abs(y)-piv; th=np.clip(s_,0,None)/R_; bend=s_>0
    co[bend,1]=np.sign(y[bend])*(piv+(R_+z[bend])*np.sin(th[bend])); co[bend,2]=(R_+z[bend])*np.cos(th[bend])-R_
    me.vertices.foreach_set('co',co.ravel()); me.update(); q=bpy.data.objects.new('W_'+o.name,me); col.objects.link(q); obs_.append((q,co))
nz=Vector((-1,.18,.62)).normalized(); xx=Vector((0,0,1)).cross(nz).normalized(); yy=nz.cross(xx); RM=Matrix((xx,yy,nz)).transposed()
low=min(float((np.array(RM)@c.T)[2].min()) for _,c in obs_)
for q,c in obs_: q.matrix_world=Matrix.Translation((bx-.075,by-.004,zb-low+.0008))@RM.to_4x4()
wc=Vector((bx-.075,by-.004,zb-low)); fl.energy=16
PH=ph(5); anim_runner(by+v*2.1,PH); C=camera(85)
WC=globals().get('WATCHCAM') or (lambda t:((bx-.86,by+ez(t,.02,.20),zb+ez(t,.19,.23)),(bx-.05,by+ez(t,-.004,.004),zb+.062)))
cam_anim(C,lambda t:(*WC(t),wc))
