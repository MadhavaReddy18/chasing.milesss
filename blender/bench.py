# trackside still life; the runner passes behind, out of focus
ground((2,-14),True,(3.2,9)); put=trees()
for i in range(46): put(i%2,rng.uniform(34,70),rng.uniform(-45,30),2.0)
bx,by=-7.6,-6.
obs=append('painted_wooden_bench'); print('bench',[(o.name,o.dimensions[:]) for o in obs]); zt=0
R90=Matrix.Rotation(math.radians(-90),4,'Z')
for o in obs: col.objects.link(o); o.matrix_world=Matrix.Translation((bx,by,0))@R90@o.matrix_basis; o.parent=None
bm=bmesh.new(); me=obs[0].data; bm.from_mesh(me); print('zr',min(v.co.z for v in bm.verts),max(v.co.z for v in bm.verts)); sz=.655
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (obs[0].matrix_world@v.co).z>sz],context='VERTS'); bm.to_mesh(me); bm.free()
fl=bpy.data.lights.new('Fill','AREA'); fl.size=1.6; fl.energy=26; fl.color=(1,.95,.9); fo=bpy.data.objects.new('Fill',fl); col.objects.link(fo); fo.location=(bx-1.9,by+1.2,1.7); fo.rotation_euler=(Vector((bx,by,.7))-fo.location).to_track_quat('-Z','Y').to_euler(); fo.visible_camera=False
bpy.context.view_layer.update()
def ztop(x,y,z0=1.2):
    dg=bpy.context.evaluated_depsgraph_get(); h,l,n,i,o,m=sc.ray_cast(dg,Vector((x,y,z0)),Vector((0,0,-1))); return l.z if h else 0
for dx in (-.25,-.15,-.05,.05,.15,.25): print('top',dx,round(ztop(bx+dx,by),3))
zb=max(ztop(bx+d,by) for d in(-.05,.05))
# bananas
b=append('bananas'); print('bananas',[(o.name,o.dimensions[:],o.location[:]) for o in b])
for o in b: 
    if o.name not in ('bananas_bunch',): continue
    o.location=(0,0,0); bpy.context.view_layer.update()
    col.objects.link(o); o.matrix_world=Matrix.Translation((bx-.02,by-.015,zb-min(v.co.z for v in o.data.vertices)+.001))@Matrix.Rotation(1.0,4,'Z')
# steel bottle : lathe
prof=[(0,0),(.034,0),(.0362,.002),(.0368,.006),(.0368,.165),(.0362,.174),(.033,.184),(.0275,.192),(.0245,.196),(.0245,.200)]
cap=[(.0262,.199),(.0268,.2005),(.0268,.226),(.0258,.229),(.022,.2305),(0,.2305)]
def lathe(name,pr,mat,n=96):
    V=[(r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),z) for r,z in pr for k in range(n)]; F=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(pr)-1) for k in range(n)]
    o=mesh(name,V,F,mat,True); m=o.modifiers.new('b','BEVEL'); m.width=.0012; m.segments=3; m.limit_method='ANGLE'; m.angle_limit=.35; m=o.modifiers.new('w','WEIGHTED_NORMAL'); return o
s=M('Steel'); p=s.obj(); x,y,z=s.sep(p); an=s.math('ARCTAN2',y,x); br=s.noise(s.n('ShaderNodeCombineXYZ',{0:s.math('MULTIPLY',an,.6),1:0.,2:s.math('MULTIPLY',z,900)}).outputs[0],1.,4,.7); sm=s.noise(p,38,5,.65)
scr=s.math('SUBTRACT',1.,s.ramp(s.math('ABSOLUTE',s.math('SUBTRACT',s.noise(s.scale(p,(60,60,9)),1.5,2),.5)),.0,.012)); c=s.mix(s.math('MULTIPLY',s.ramp(sm,.5,.75),.3),rgb('c8c6c2'),rgb('8f877c'))
s.set(Base_Color=c,Metallic=1.,Roughness=s.math('ADD',s.fmix(br,.2,.36),s.math('MULTIPLY',s.ramp(sm,.45,.7),.18)),Normal=s.bump(s.math('ADD',s.math('MULTIPLY',br,.5),s.math('MULTIPLY',scr,-.8)),.00012,.7))
bt=lathe('Bottle',prof,s.m); cp=lathe('Cap',cap,m_paint('CapM','1a1a1b','2a2927',(.35,.6),0,.25,.0003,14)); bpos=(bx+.03,by+.115,zb+.001)
for o in (bt,cp): o.location=bpos
# water drops on the bottle
dm=M('Drop'); dm.set(Base_Color=(1,1,1,1),Roughness=.02,IOR=1.33,Transmission_Weight=1.); ds=None
for k in range(230):
    a=rng.uniform(0,6.283); zz=rng.uniform(.01,.165); r=rng.gamma(2,.00055)+.0005
    if ds is None:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1); ds=bpy.context.object; ds.data.materials.append(dm.m); ds.data.polygons.foreach_set('use_smooth',[True]*len(ds.data.polygons)); o=ds
    else: o=bpy.data.objects.new('d',ds.data); col.objects.link(o)
    o.rotation_euler=(0,0,a); o.scale=(r*.45,r,r*rng.uniform(1,1.4)); o.location=(bpos[0]+.0368*math.cos(a),bpos[1]+.0368*math.sin(a),bpos[2]+zz)
# folded towel : cloth-like stacked layers draped over the front edge
nx,ny=70,60; V=[];F=[]; W,D=.26,.17
tw=[]
for lay in range(3):
    base=len(V)
    for i in range(nx):
        for j in range(ny):
            u=i/(nx-1); q=j/(ny-1); px=(u-.5)*W*(1-.015*lay); py=(q-.5)*D*(1-.01*lay)
            wob=.0025*math.sin(9*u+lay*2)+.002*math.sin(13*q+u*4+lay); edge=min(u,1-u,q,1-q); r=.0065*(1-math.sqrt(max(0,1-(1-min(edge/.03,1))**2)))
            V.append((px,py+.004*math.sin(6*u+lay),.0085*(lay+1)*1.35+wob*.6-r))
    for i in range(nx-1):
        for j in range(ny-1): a=base+i*ny+j; F.append((a,a+ny,a+ny+1,a+1))
to=mesh('Towel',V,F,None,True); a=to.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(V,'f').ravel()); m=to.modifiers.new('s','SOLIDIFY'); m.thickness=.011; m.offset=-1; m=to.modifiers.new('ss','SUBSURF'); m.levels=m.render_levels=1
tm=M('TowelM'); rp=tm.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; q=tm.scale(rp,1/.36); x,y,z=tm.sep(rp); bw=tm.n('ShaderNodeRGBToBW',{0:tm.img('terry_cloth','Diffuse',q,'sRGB',True)}).outputs[0]
st=tm.math('MULTIPLY',tm.ramp(y,.085,.087),tm.math('SUBTRACT',1.,tm.ramp(y,.115,.117))); c=tm.mix(st,rgb('d9e0e4'),rgb('2f6ea5')); c=tm.mix(.55,c,tm.mix(1,c,tm.n('ShaderNodeCombineColor',{0:tm.math('MULTIPLY',bw,3.),1:tm.math('MULTIPLY',bw,3.),2:tm.math('MULTIPLY',bw,3.)}),'MULTIPLY')); c=tm.mix(tm.math('MULTIPLY',tm.noise(rp,14,4),.25),c,rgb('a89c8c'))
tm.b.inputs['Sheen Weight'].default_value=.4; tm.set(Base_Color=c,Roughness=.93,Normal=tm.bump(tm.math('ADD',tm.img('terry_cloth','Displacement',q,box=True),tm.math('MULTIPLY',tm.noise(rp,420,3),.8)),.0025,1.)); to.data.materials.append(tm.m); to.location=(bx+.02,by-.225,zb+.001); to.rotation_euler=(0,0,.12)
PH=54; anim_runner(by+v*2.45,PH); C=camera(85)
cam_anim(C,lambda t:((bx-1.62,by+ez(t,-.20,.14),zb+.20),(bx,by+ez(t,-.055,.02),zb+.16),(bx-.02,by-.1,zb+.1)))
