# a tree-lined road with a footpath, after the user's own run. Runner faces -Y on x=0; trees on +X, road on -X.
PL,PR=1.75,-1.45; KW=.20; RW=7.0
def m_path():
    s=M('Path'); p=s.pos(); x,y,z=s.sep(p); c=s.img('concrete_pavement','Diffuse',s.scale(p,.45),'sRGB'); d=s.img('concrete_floor_worn_001','Diffuse',s.scale(p,.30),'sRGB'); c=s.mix(.5,c,d); c=s.mix(.62,c,rgb('a1917f'))
    c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(p,.55,3),.38,.68),.45),c,rgb('7e7268')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(p,3.1,3,.7),.5,.72),.35),c,rgb('b79f84'))
    # anti-slip ribs pressed into squares, as on the real path
    cx,cy=s.math('FRACT',s.math('MULTIPLY',s.math('ADD',x,50.),2.5)),s.math('FRACT',s.math('MULTIPLY',s.math('ADD',y,400.),2.5)); chk=s.math('FRACT',s.math('MULTIPLY',s.math('ADD',s.math('FLOOR',s.math('MULTIPLY',s.math('ADD',x,50.),2.5)),s.math('FLOOR',s.math('MULTIPLY',s.math('ADD',y,400.),2.5))),.5))
    rib=s.math('SINE',s.math('MULTIPLY',s.fmix(s.math('GREATER_THAN',chk,.25),x,y),2*math.pi/.036)); ins=s.math('MULTIPLY',s.math('MULTIPLY',s.ramp(cx,.04,.08),s.math('SUBTRACT',1.,s.ramp(cx,.92,.96))),s.math('MULTIPLY',s.ramp(cy,.04,.08),s.math('SUBTRACT',1.,s.ramp(cy,.92,.96)))); worn=s.ramp(s.noise(p,.9,3),.40,.62)
    h=s.math('MULTIPLY',s.math('MULTIPLY',rib,ins),s.math('SUBTRACT',1.,s.math('MULTIPLY',worn,.85))); c=s.mix(s.math('MULTIPLY',s.ramp(h,.0,-.8),.28),c,rgb('5d534a'))
    jt=s.math('SUBTRACT',1.,s.ramp(s.math('ABSOLUTE',s.math('SUBTRACT',s.math('FRACT',s.math('DIVIDE',s.math('ADD',y,400.),3.2)),.5)),.0025,.005)); c=s.mix(s.math('MULTIPLY',jt,.7),c,rgb('3c352e'))
    ed=s.ramp(s.math('ADD',x,s.math('MULTIPLY',s.noise(p,1.7,3,.7),.5)),PL-.15,PL+.28); c=s.mix(ed,c,rgb('8a6444'))
    H_=s.math('ADD',s.math('MULTIPLY',h,.35),s.math('ADD',s.math('MULTIPLY',s.img('concrete_floor_worn_001','Displacement',s.scale(p,.3)),.9),s.math('MULTIPLY',jt,-1.5)))
    return s.set(Base_Color=c,Roughness=s.fmix(s.noise(p,6,3),.78,.96),Normal=s.bump(H_,.005,.9),Specular_IOR_Level=.3)
def m_road():
    s=M('Road'); p=s.pos(); x,y,z=s.sep(p); c=s.img('asphalt_04','Diffuse',s.scale(p,.4),'sRGB'); c=s.mix(.45,c,rgb('6a6661')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(p,.35,3),.35,.7),.4),c,rgb('8a8178')); e=s.ramp(x,PR-KW-1.0,PR-KW-.05); c=s.mix(s.math('MULTIPLY',e,.55),c,rgb('a08a70')); f=s.ramp(x,PR-KW-RW+.7,PR-KW-RW-.1); c=s.mix(f,c,rgb('a5714a'))
    return s.set(Base_Color=c,Roughness=s.fmix(s.img('asphalt_04','Rough',s.scale(p,.4)),.7,.95),Normal=s.bump(s.img('asphalt_04','Displacement',s.scale(p,.4)),.006,1.),Specular_IOR_Level=.35)
def m_verge():
    s=M('Verge'); p=s.pos(); x,y,z=s.sep(p); a=s.img('dry_decay_leaves','Diffuse',s.scale(p,.6),'sRGB'); b=s.img('dirt','Diffuse',s.scale(p,.4),'sRGB'); c=s.mix(s.ramp(s.noise(p,.8,3),.40,.6),a,b); c=s.mix(.45,c,rgb('7d6343')); c=s.mix(s.math('MULTIPLY',s.ramp(x,PL+1.5,PL+4.5),.6),c,rgb('5c5535')); return s.set(Base_Color=c,Roughness=.95,Normal=s.bump(s.math('ADD',s.img('dry_decay_leaves','Displacement',s.scale(p,.6)),s.math('MULTIPLY',s.noise(p,22,3,.7),.5)),.03,1.),Specular_IOR_Level=.15)
def road_scene(y0=14,y1=-120):
    Y0,Y1=60,-420; q=lambda n,x0,x1,z,m:mesh(n,[(x0,Y0,z),(x1,Y0,z),(x1,Y1,z),(x0,Y1,z)],[(3,2,1,0) if x1>x0 else (0,1,2,3)],m)
    q('path',PR,PL+.1,0.,m_path()); q('road',PR-KW-RW-.2,PR-KW,-.10,m_road()); vg=m_verge()
    kb=m_paint('KerbW','d6d2c6','aaa294',(.6,.9),0,.75,.002,3)
    for k in range(-6,50): box('kerb',(PR-KW/2,6-k*1.5-.75,-.035),(KW,1.488,.17),kb,.012)
    # ground beside the path: small bumps, then a bank behind the trees
    def strip(n,x0,x1,hf,nx=26):
        ys=np.concatenate([np.arange(Y0,y1,-.6),np.linspace(y1,Y1,40)]); xs=np.linspace(0,1,nx)**1.5*(x1-x0)+x0; V=[(x,y,hf(abs(x-x0),y)) for y in ys for x in xs]; F=[(i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j) for i in range(len(ys)-1) for j in range(nx-1)]; F=[f[::-1] for f in F] if x1>x0 else F
        return mesh(n,V,F,vg,True)
    bump_=lambda d,y:.05*math.sin(y*1.9+d*2.1)*min(1,d)+.04*math.sin(y*.7-d*3.3)*min(1,d)
    strip('vergeR',PL+.05,40,lambda d,y:-.015+bump_(d,y)+max(0,d-3.4)*.20*(d<9)+(d>=9)*1.12); strip('vergeL',PR-KW-RW-.1,-60,lambda d,y:-.10+bump_(d,y)+.02*min(d,3))
    def lib(nm,keep,sc=1.): return [(o,sc) for o in append(nm) if any(k in o.name for k in keep)]
    T_=[lib('jacaranda_tree',('jacaranda_tree_LOD1',),.36),lib('tree_small_02',('tree_small_02_LOD1',),1.35),lib('island_tree_01',('island_tree_01_LOD1',),1.25)]; B_=lib('searsia_burchellii',('small_LOD2','medium_LOD2'))+lib('shrub_02',('LOD0',),1.3); W_=lib('searsia_lucida',('LOD1',),1.)+lib('shrub_03',('LOD0',),1.5)
    dr=append('dry_branches_medium_01')
    print('trees',[[o.name for o,_ in t] for t in T_])
    def put(o,x,y,z,s,tilt=.05):
        q=bpy.data.objects.new('t',o.data); col.objects.link(q); q.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rng.uniform(0,6.28),4,'Z')@Matrix.Rotation(rng.normal(0,tilt),4,'X')@Matrix.Scale(s,4)
    zr=lambda x:max(0,x-PL-3.4)*.20 if x<PL+9 else 1.12
    y=y0
    while y>y1:          # tree side
        k=rng.choice(3,p=[.45,.25,.30]); o,s=T_[k][0]; x=rng.uniform(3.2,4.6) if k!=0 else rng.uniform(3.6,5.2); put(o,x,y,-.05,s*rng.uniform(.85,1.2)); y-=rng.uniform(1.9,3.6)
    for _ in range(int((y0-y1)*.8)): o,s=T_[rng.choice([1,2])][0]; x=rng.uniform(6.,14); put(o,x,rng.uniform(y1,y0),zr(x)-.1,s*rng.uniform(.9,1.4))
    for _ in range(int((y0-y1)*2.4)): o,s=B_[rng.integers(len(B_))]; x=rng.uniform(2.8,10.5); put(o,x,rng.uniform(y1,y0),zr(x)-.06,s*rng.uniform(.45,.9))
    for _ in range(int((y0-y1)*3.0)): o,s=W_[rng.integers(len(W_))]; x=PL+.18+rng.exponential(.5); put(o,x,rng.uniform(max(y1,-60),y0),-.02,s*rng.uniform(.35,.8),.15)
    xl=PR-KW-RW
    for _ in range(int((y0-y1)*1.1)): o,s=T_[rng.choice([1,2,2])][0]; x=xl-1.9-rng.exponential(2.2); put(o,x,rng.uniform(y1,y0),-.15,s*rng.uniform(.55,.95))
    for _ in range(int((y0-y1)*.9)): o,s=B_[rng.integers(len(B_))]; x=xl-1.2-rng.exponential(1.2); put(o,x,rng.uniform(y1,y0),-.15,s*rng.uniform(.5,1.))
    for y in np.arange(y1,-400,-5): 
        for sd in(1,-1): o,s=T_[rng.choice([1,2])][0]; put(o,rng.uniform(3.5,7) if sd>0 else xl-rng.uniform(2,6),y,-.1,s*rng.uniform(1.,1.5))
    for _ in range(70):   # twigs on the path
        o=dr[rng.integers(len(dr))]; q=bpy.data.objects.new('tw',o.data); col.objects.link(q); s=rng.uniform(.10,.28); q.scale=(s,s,s); q.location=(rng.uniform(PR+.1,PL) if rng.random()<.5 else PL-abs(rng.normal(0,.5)),rng.uniform(-55,8),.004); q.rotation_euler=(0,0,rng.uniform(0,6.28))

    global PLANTS
    PLANTS=[q for q in bpy.data.objects if q.name.split('.')[0] in('t','tw')]; exec(open('lite.py').read(),globals()); lite_plants()
