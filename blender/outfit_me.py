# the outfit from the user's own run: teal shirt, pale arm sleeves, black headband, curly hair, bright woven bracelet
MAT['Shirt']=fabric('ShirtT','06506c','waffle_pique_cotton',True,.28); MAT['Shorts']=fabric('ShortsB','07080a','bi_stretch',False,.26,1,.03)
_f=Matrix(np.load('rest_fore.npy').tolist()); WD=(_f.to_3x3()@Vector((0,1,0))).normalized(); _B=REST['Body']; _a=_B[(_B[:,0]>.40)&(_B[:,2]>.9)]
_s=(_a-np.array(_f.translation))@np.array(WD); _r=np.linalg.norm(_a-np.array(_f.translation)-_s[:,None]*np.array(WD),axis=1)
_bins=np.arange(.12,.30,.01); _w=[_r[np.abs(_s-b)<.006].max() if (np.abs(_s-b)<.006).any() else 9 for b in _bins]; WS=float(_bins[int(np.argmin(_w))]); print('wrist at',WS,'radius',min(_w))
WR=Vector(_f.translation)+WD*(WS-.012)     # where the sleeve ends, just above the wrist
def add_sleeves():
    s=M.__new__(M); s.m=MAT['Body']; s.t=s.m.node_tree; s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED'); rp=s.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; x,y,z=s.sep(rp); ax=s.math('ABSOLUTE',x)
    d=s.math('ADD',s.math('ADD',s.math('MULTIPLY',s.math('SUBTRACT',ax,WR.x),WD.x),s.math('MULTIPLY',s.math('SUBTRACT',y,WR.y),WD.y)),s.math('MULTIPLY',s.math('SUBTRACT',z,WR.z),WD.z))
    m=s.math('MULTIPLY',s.math('MULTIPLY',s.math('LESS_THAN',d,0.),s.math('GREATER_THAN',ax,.20)),s.math('GREATER_THAN',z,.90))
    q=s.scale(rp,1/.10); k=s.ramp(s.n('ShaderNodeRGBToBW',{0:s.img('bi_stretch','Diffuse',q,'sRGB',True)}).outputs[0],.1,.6,.80,1.08); rib=s.n('ShaderNodeTexWave',{'Vector':rp,'Scale':95,'Distortion':.4,'Detail':1}).outputs[1]
    c=s.mix(s.noise(rp,6,2),rgb('a3a5b8'),rgb('8b8da2')); c=s.mix(1,c,s.n('ShaderNodeCombineColor',{0:k,1:k,2:k}),'MULTIPLY'); cuff=s.math('GREATER_THAN',d,-.022); c=s.mix(s.math('MULTIPLY',cuff,.25),c,rgb('6f7288'))
    def over(name,val,fl=False):
        i=s.b.inputs[name]; old=i.links[0].from_socket if i.links else i.default_value
        s.put(s.b,name,s.fmix(m,old,val) if fl else s.mix(m,old,val))
    over('Base Color',c); over('Roughness',.78,True); over('Subsurface Weight',0.,True); over('Coat Weight',0.,True); over('Sheen Weight',.3,True)
    nb=s.bump(s.math('ADD',s.math('MULTIPLY',rib,.5),s.math('MULTIPLY',s.noise(s.scale(rp,(30,30,9)),1.,2),1.2)),.0016,.8); i=s.b.inputs['Normal']; old=i.links[0].from_socket; x_=s.n('ShaderNodeMix',data_type='VECTOR'); s.put(x_,0,m); s.put(x_,4,old); s.put(x_,5,nb); s.put(s.b,'Normal',x_.outputs[1])
add_sleeves()
from mathutils.bvhtree import BVHTree
def head_shell():      # rest-space headband: a strip that follows the head, tilted down at the back
    B=REST['Body']; me=bpy.data.objects['Body'].data; F=[tuple(p.vertices) for p in me.polygons if B[list(p.vertices)][:,2].min()>1.50]; bv=BVHTree.FromPolygons([tuple(v) for v in B],F)
    c=Vector((0,(B[B[:,2]>1.6][:,1].min()+B[B[:,2]>1.6][:,1].max())/2+.0,0)); N=96; R=7; V=[]; HW=.027
    zc=lambda a:1.700-.030*(.5+.5*math.sin(a))      # a=pi/2 is the back of the head
    for i in range(N):
        a=2*math.pi*i/N; d=Vector((math.cos(a),math.sin(a),0))
        for j in range(R):
            u=j/(R-1)*2-1; z=zc(a)+HW*u; h=bv.ray_cast(Vector((c.x,c.y,z))+d*.4,-d); p=h[0] if h[0] else Vector((c.x,c.y,z))+d*.08; V.append(p+d*(.0052-.0022*u*u*u*u))
    V=np.array([tuple(v) for v in V]).reshape(N,R,3)
    for _ in range(3): V[:,:,:2]=(V[:,:,:2]*2+np.roll(V,1,0)[:,:,:2]+np.roll(V,-1,0)[:,:,:2])/4
    V+=((V-np.array([0,c.y,0]))*[1,1,0])/np.linalg.norm((V-np.array([0,c.y,0]))*[1,1,0],axis=2)[...,None]*.0012
    F=[(i*R+j,((i+1)%N)*R+j,((i+1)%N)*R+j+1,i*R+j+1) for i in range(N) for j in range(R-1)]; m=fabric('Band','0c0c0e','bi_stretch',False,.12); o=mesh('Band',V.reshape(-1,3),F,m,True); at=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',V.reshape(-1,3).astype('f').ravel())
    md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.0035; md.offset=1; return o,zc,c
BAND=None
def hair():            # thick curls on top, short under the band
    global BAND
    BAND,zc,c=head_shell()
    me=bpy.data.objects['Body'].data; R=REST['Body']; w=np.zeros(len(me.vertices)); me.attributes['scalp'].data.foreach_get('value',w); P=[];ar=[]
    for p in me.polygons:
        v=list(p.vertices)
        if min(w[i] for i in v)>.4: q=R[v]; P.append(q); ar.append(np.linalg.norm(np.cross(q[2]-q[0],q[-1]-q[1]))/2)
    ar=np.array(ar); NC=520; clump=[]; pts=[]; K=14; n_s=0
    for i in rng.choice(len(P),NC*3,p=ar/ar.sum()):
        q=P[i]; a,b=rng.random(2); r=(q[0]*(1-a)+q[1]*a)*(1-b)+(q[-1]*(1-a)+q[2]*a)*b; n=np.cross(q[1]-q[0],q[-1]-q[0]); n/=np.linalg.norm(n); an=math.atan2(r[1]-c.y,r[0]); u=(r[2]-zc(an))/.027
        if -1.15<u<1.05: continue
        up=u>0; clump.append((r,n,up)); 
        if len(clump)>=NC: break
    for r,n,up in clump:
        hgt=np.clip((r[2]-1.72)/.07,0,1) if up else 0.; L=(.050+.034*hgt)*rng.uniform(.75,1.25) if up else .017*rng.uniform(.7,1.3)
        t1=np.cross(n,[.3,.5,.8]); t1/=np.linalg.norm(t1); t2=np.cross(n,t1); turns=rng.uniform(1.6,2.9) if up else .8; rad=rng.uniform(.0055,.0105) if up else .003; ph=rng.uniform(0,6.28); lean=rng.normal(0,.35,3)+np.array([0,.25,.25 if up else -.6]); sg=rng.choice([-1,1])
        for _ in range(64 if up else 34):
            j1,j2=rng.normal(0,.0042,2); dr=rad*rng.uniform(.75,1.25); dp=ph+rng.normal(0,.28); LL=L*rng.uniform(.8,1.1); s0=r+t1*j1+t2*j2-n*.002
            s=np.linspace(0,1,K)[:,None]; an=dp+sg*s*turns*2*np.pi; ax=n*s*LL+lean*LL*.55*s**2; hel=(t1*np.cos(an)+t2*np.sin(an)-(t1*np.cos(dp)+t2*np.sin(dp)))*dr*np.minimum(1,s*3); pts.append(s0+ax+hel); n_s+=1
    hc=bpy.data.hair_curves.new('Hair'); hc.add_curves([K]*n_s); hc.position_data.foreach_set('vector',np.concatenate(pts).astype('f').ravel()); ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.linspace(.000085,.00004,K).astype('f'),n_s)); o=bpy.data.objects.new('Hair',hc); col.objects.link(o); hc.materials.append(m_hair()); print('curls',n_s); return o
def extras():          # bracelet on the right wrist, earbuds
    s=M('Weave'); rp=s.n('ShaderNodeTexCoord').outputs['UV']; u,v_,_=s.sep(rp); cell=s.n('ShaderNodeTexWhiteNoise',{0:s.n('ShaderNodeCombineXYZ',{0:s.math('FLOOR',s.math('MULTIPLY',u,34)),1:s.math('FLOOR',s.math('ADD',s.math('MULTIPLY',v_,5),s.math('MULTIPLY',u,17)))}).outputs[0]}).outputs[0]
    cr=s.n('ShaderNodeValToRGB',{0:cell}); cr.color_ramp.interpolation='CONSTANT'; e=cr.color_ramp.elements; cs=['b3121c','161412','d9a514','1f6b34','c9202a']; e[0].color=rgb(cs[0]); e[0].position=0; e[1].color=rgb(cs[1]); e[1].position=.22
    for k,c_ in zip((.42,.62,.82),cs[2:]): q=e.new(k); q.color=rgb(c_)
    s.set(Base_Color=cr.outputs[0],Roughness=.85,Normal=s.bump(cell,.001,.6))
    B=REST['Body']; W0=np.array([-(WR.x+WD.x*.016),WR.y+WD.y*.016,WR.z+WD.z*.016]); ax=np.array([-WD.x,WD.y,WD.z]); rel=B-W0; al=rel@ax; rr=np.linalg.norm(rel-al[:,None]*ax,axis=1); ids=np.nonzero((np.abs(al)<.014)&(rr<.06)&(B[:,0]<-.35))[0]; cen=B[ids].mean(0); cen=cen-ax*((cen-W0)@ax); e1=np.cross(ax,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1)
    q=B[ids]-cen; a_=np.arctan2(q@e2,q@e1); rd=np.hypot(q@e1,q@e2); N=48; Rr=12; V=[]; r_=.0042
    for i in range(N):
        t_=-math.pi+2*math.pi*i/N; w_=np.exp(-(np.angle(np.exp(1j*(a_-t_)))/.25)**2)+1e-9; rb=(rd*w_).sum()/w_.sum()+r_*.9; d=e1*math.cos(t_)+e2*math.sin(t_)
        for j in range(Rr): b=2*math.pi*j/Rr; V.append(cen+d*(rb+r_*math.cos(b))+ax*r_*1.5*math.sin(b))
    br=mesh('Bracelet',V,[(i*Rr+j,((i+1)%N)*Rr+j,((i+1)%N)*Rr+(j+1)%Rr,i*Rr+(j+1)%Rr) for i in range(N) for j in range(Rr)],s.m,True); uv=br.data.uv_layers.new(name='uv')
    for p in br.data.polygons:
        i,j=divmod(p.index,Rr)
        for l,(a,b) in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): uv.data[l].uv=((i+a)/N,(j+b)/Rr)
    P0=B[ids]; c0=P0.mean(0); MX=[]
    for i in range(T):       # follow the wrist: best rigid fit per frame
        P1=CY['Body'][i][ids]; c1=P1.mean(0); U,_,Vt=np.linalg.svd((P0-c0).T@(P1-c1)); D_=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))]); R_=Vt.T@D_@U.T; m=np.eye(4); m[:3,:3]=R_; m[:3,3]=c1-R_@c0; MX.append(m)
    CY['_wrist']=np.array(MX); return br
def anim_extras(y0,ph0,speed,x0,br):
    rh=Matrix(np.load('rest_head.npy').tolist()).inverted()
    for o,k,r in((BAND,'_head',rh),(br,'_wrist',Matrix())):
        lq=None; o.rotation_mode='QUATERNION'
        for f in range(-1,NF+2):
            t=f/FPS; m=Matrix.Translation((x0,y0-speed*t,0))@bone_at(k,t,ph0)@r; l,q,s=m.decompose()
            if lq and lq.dot(q)<0: q.negate()
            lq=q; o.location=l; o.rotation_quaternion=q; o.scale=s; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
    lin()
