import bpy,bmesh,numpy as np,math,random,sys,os
from mathutils import Vector,Matrix,Quaternion,Euler
A='/home/claude/assets/'; rng=np.random.default_rng(7); random.seed(7)
FPS=24; NF=120
MOTION=globals().get('MOTION','jog'); mot=np.load(f'motion_{MOTION}.npz'); SPEED=float(mot['v']); T=int(mot['T']); GROUND=0.0
bpy.ops.wm.open_mainfile(filepath='char_baked.blend')
sc=bpy.context.scene
for n in ('pc','pl','Human.rig'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
CY=dict(np.load(f'cycle_{MOTION}.npz')); CHAR=[n for n in CY if not n.startswith('_')]
col=sc.collection
# ================= node helpers
class M:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED'); s.out=next(n for n in s.t.nodes if n.type=='OUTPUT_MATERIAL')
    def n(s,typ,ins={},**kw):
        x=s.t.nodes.new(typ)
        for k,v in kw.items(): setattr(x,k,v)
        for k,v in ins.items(): s.put(x,k,v)
        return x
    def put(s,x,k,v):
        i=x.inputs[k]
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        elif isinstance(v,bpy.types.Node): s.t.links.new(v.outputs[0],i)
        else: i.default_value=v
    def math(s,op,a,b=0.,c=None,clamp=False):
        x=s.n('ShaderNodeMath',{0:a,1:b},operation=op,use_clamp=clamp)
        if c is not None: s.put(x,2,c)
        return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.put(x,0,f); s.put(x,6,a); s.put(x,7,b); return x.outputs[2]
    def fmix(s,f,a,b): x=s.n('ShaderNodeMix',data_type='FLOAT'); s.put(x,0,f); s.put(x,2,a); s.put(x,3,b); return x.outputs[0]
    def ramp(s,f,lo,hi,a=0.,b=1.): return s.n('ShaderNodeMapRange',{0:f,1:lo,2:hi,3:a,4:b},interpolation_type='SMOOTHSTEP').outputs[0]
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def obj(s): return s.n('ShaderNodeTexCoord').outputs['Object']
    def noise(s,v,scale,detail=4,rough=.55): return s.n('ShaderNodeTexNoise',{'Vector':v,'Scale':scale,'Detail':min(detail,2),'Roughness':rough}).outputs[0]
    def img(s,tex,k,v,cs='Non-Color',box=False):
        import glob
        f=glob.glob(f'{A}tex/{tex}/{k}.*')[0]; im=bpy.data.images.load(f,check_existing=True); im.colorspace_settings.name=cs
        x=s.n('ShaderNodeTexImage',{'Vector':v}); x.image=im
        if box: x.projection='BOX'; x.projection_blend=.25
        return x.outputs[0]
    def scale(s,v,k,loc=(0,0,0),rot=(0,0,0)): return s.n('ShaderNodeMapping',{'Vector':v,'Scale':(k,k,k) if not hasattr(k,'__len__') else k,'Location':loc,'Rotation':rot}).outputs[0]
    def bump(s,h,dist,strength=1.,nrm=None):
        x=s.n('ShaderNodeBump',{'Height':h,'Distance':dist,'Strength':strength})
        if nrm is not None: s.put(x,'Normal',nrm)
        return x.outputs[0]
    def sep(s,v): return s.n('ShaderNodeSeparateXYZ',{0:v}).outputs
    def set(s,**k):
        for a,v in k.items(): s.put(s.b,a.replace('_',' '),v)
        return s.m
def rgb(h): 
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1.,)
# ================= materials
def m_track():
    s=M('Track'); p=s.pos(); x,y,z=s.sep(p)
    d1=s.img('rubberized_track','Diffuse',s.scale(p,.5),'sRGB')
    big=s.noise(p,.35,2,.6); mid=s.noise(p,7.,2,.7)
    c=s.mix(1.,d1,(1.5,1.38,1.3,1),'MULTIPLY'); c=s.mix(.22,c,rgb('97452f'))
    bw=s.n('ShaderNodeRGBToBW',{0:d1}).outputs[0]; c=s.mix(.8,c,s.mix(1,c,s.n('ShaderNodeCombineColor',{q:s.ramp(bw,.02,.16,.55,1.5) for q in range(3)}),'MULTIPLY'))
    # lane geometry : lines every 1.22 m, 5 cm wide ; |frac|
    fx=s.math('SUBTRACT',s.math('FRACT',s.math('ADD',s.math('DIVIDE',s.math('SUBTRACT',x,.61),1.22),100.5)),.5); dx=s.math('MULTIPLY',s.math('ABSOLUTE',fx),1.22)
    # worn, darker running band in lane centres, dust at the lines
    band=s.ramp(dx,.12,.5); wear=s.math('MULTIPLY',s.math('SUBTRACT',1.,s.ramp(dx,.61-.42,.61-.1)),1.)
    c=s.mix(s.math('MULTIPLY',s.ramp(big,.35,.7),.35),c,s.mix(1,c,(.62,.6,.6,1),'MULTIPLY'))
    c=s.mix(s.math('MULTIPLY',s.ramp(dx,.32,.6),.22),c,s.mix(1,c,(.72,.7,.72,1),'MULTIPLY'))
    dust=s.math('MULTIPLY',s.ramp(s.math('ADD',s.math('MULTIPLY',mid,.6),s.math('MULTIPLY',big,.5)),.52,.85),.16); c=s.mix(dust,c,rgb('b59a84'))
    edge=s.math('ADD',dx,s.math('MULTIPLY',s.math('SUBTRACT',s.noise(p,90,1),.5),.008)); line=s.math('SUBTRACT',1.,s.ramp(edge,.0235,.0265))
    worn=s.ramp(s.math('ADD',s.math('MULTIPLY',s.noise(p,55,2,.7),.7),s.math('MULTIPLY',s.noise(p,2.2,3),.5)),.60,.74); line=s.math('MULTIPLY',line,s.math('SUBTRACT',1.,s.math('MULTIPLY',worn,.75)))
    wh=s.mix(s.math('MULTIPLY',mid,.45),rgb('dcd8cf'),rgb('a89b8d')); c=s.mix(line,c,wh)
    h=s.img('rubberized_track','Displacement',s.scale(p,.5))
    r=s.fmix(s.img('rubberized_track','Rough',s.scale(p,.5)),.62,.95); r=s.math('SUBTRACT',r,s.math('MULTIPLY',line,.12))
    return s.set(Base_Color=c,Roughness=r,Normal=s.bump(h,.006,1.),Specular_IOR_Level=.35)
def m_grass():
    s=M('GrassGround'); p=s.pos(); a=s.img('leafy_grass','Diffuse',s.scale(p,.5),'sRGB'); b=s.img('sparse_grass','Diffuse',s.scale(p,.37,(1,2,0),(0,0,.7)),'sRGB')
    c=s.mix(s.ramp(s.noise(p,.5,4),.35,.65),a,b); c=s.mix(.55,c,rgb('56702c')); c=s.mix(s.math('MULTIPLY',s.noise(p,.12,3),.5),c,rgb('8b8a4c'))
    return s.set(Base_Color=c,Roughness=.9,Normal=s.bump(s.noise(p,60,5,.7),.03,1.),Specular_IOR_Level=.2)
def m_conc(name='Concrete',tint='a7a097',sc_=.33,stain=.5):
    s=M(name); p=s.pos(); c=s.img('concrete_floor_worn_001','Diffuse',s.scale(p,sc_),'sRGB',True); c=s.mix(.72,c,rgb(tint)); x,y,z=s.sep(p)
    st=s.noise(s.scale(p,(1.6,1.6,.25)),2.4,6,.65); c=s.mix(s.math('MULTIPLY',s.ramp(st,.45,.75),stain),c,rgb('5b544c'))
    c=s.mix(s.math('MULTIPLY',s.noise(p,.8,4),.3),c,rgb('b49a80'))
    return s.set(Base_Color=c,Roughness=s.fmix(s.noise(p,7,4),.7,.95),Normal=s.bump(s.math('ADD',s.noise(p,40,6,.7),s.img('concrete_floor_worn_001','Displacement',s.scale(p,sc_),box=True)),.004,.8))
def m_paint(name,c1,c2=None,rough=(.32,.6),metal=0,dirt=.35,bumpd=.0006,scale=1.):
    s=M(name); p=s.pos(); rnd=s.n('ShaderNodeObjectInfo').outputs['Random']; c=s.mix(s.ramp(s.noise(p,1.3*scale,5),.3,.75),rgb(c1),rgb(c2 or c1)); c=s.mix(s.math('MULTIPLY',rnd,.35),c,s.mix(1,c,(.55,.55,.55,1),'MULTIPLY'))
    x,y,z=s.sep(p); dr=s.ramp(s.noise(s.scale(p,(3,3,.5)),2.2*scale,6,.65),.45,.72); c=s.mix(s.math('MULTIPLY',dr,dirt),c,rgb('6b5f50'))
    return s.set(Base_Color=c,Roughness=s.fmix(s.noise(p,9*scale,5),*rough),Metallic=metal,Normal=s.bump(s.noise(p,160*scale,4),bumpd,.6))
def m_corr():
    s=M('Corrugated'); p=s.obj(); q=s.scale(p,.5); c=s.img('box_profile_metal_sheet','Diffuse',q,'sRGB',True)
    c=s.mix(.85,c,rgb('cf7f4e')); c=s.mix(1,c,s.mix(s.noise(s.pos(),.7,5),(1.1,1.05,1,1),(.75,.72,.7,1)),'MULTIPLY'); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(s.scale(s.pos(),(2,2,.4)),1.5,6),.48,.75),.35),c,rgb('7a5a44'))
    return s.set(Base_Color=c,Roughness=s.fmix(s.noise(p,5,4),.38,.62),Normal=s.bump(s.img('box_profile_metal_sheet','Displacement',q,box=True),.03,1.))
def fabric(name,col1,tex,sweat=False,size=.27,uvscale=1,sheen=.15):
    s=M(name); p=s.obj(); s.b.inputs['Sheen Weight'].default_value=sheen; q=s.scale(s.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector'],1/size)
    c=s.img(tex,'Diffuse',q,'sRGB',True); bw=s.n('ShaderNodeRGBToBW',{0:c}).outputs[0]; k=s.ramp(bw,.15,.6,.72,1.12)
    rp=s.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; base=s.mix(s.noise(rp,2.5,4),rgb(col1),s.mix(1,rgb(col1),(.82,.84,.88,1),'MULTIPLY')); c=s.mix(1,base,s.n('ShaderNodeCombineColor',{0:k,1:k,2:k}),'MULTIPLY')
    r=s.fmix(s.img(tex,'Rough',q,box=True),.55,.9)
    if sweat:
        x,y,z=s.sep(rp); f=s.math('ADD',s.math('MULTIPLY',s.math('ABSOLUTE',x),-5.2),s.math('MULTIPLY',s.math('ABSOLUTE',s.math('SUBTRACT',z,1.33)),-2.6)); f=s.math('ADD',f,s.math('MULTIPLY',s.noise(rp,9,5,.6),1.1)); w=s.ramp(f,-.28,.02)
        w=s.math('MULTIPLY',w,s.ramp(y,-.03,.05,.25,1.)); c=s.mix(s.math('MULTIPLY',w,.62),c,s.mix(1,c,(.38,.40,.45,1),'MULTIPLY')); r=s.math('SUBTRACT',r,s.math('MULTIPLY',w,.18))
    h=s.math('ADD',s.math('MULTIPLY',s.img(tex,'Displacement',q,box=True),1.),s.math('MULTIPLY',s.noise(rp,900,2),.35)); 
    n=s.bump(s.math('ADD',s.noise(s.scale(rp,(17,17,5)),1.,3,.5),s.math('MULTIPLY',s.noise(s.scale(rp,(9,9,22),(0,0,0),(.5,.4,.3)),1.,3,.5),.7)),.016,.75); 
    s.m.node_tree.nodes.active=s.b
    return s.set(Base_Color=c,Roughness=r,Normal=s.bump(h,.0006,.9,n),Specular_IOR_Level=.3)
def m_skin():
    s=M('Skin'); rp=s.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; x,y,z=s.sep(rp)
    n1=s.noise(rp,7,5,.6); n2=s.noise(rp,45,4,.65); n3=s.noise(rp,300,2)
    c=s.mix(s.ramp(n1,.3,.7),rgb('9a6546'),rgb('7f4e35')); c=s.mix(s.math('MULTIPLY',s.ramp(n2,.45,.75),.35),c,rgb('6a3d2a')); c=s.mix(s.math('MULTIPLY',s.ramp(n3,.62,.75),.25),c,rgb('4b2a1d'))
    # knees and elbows darker, tan on neck / arms
    kn=s.math('MULTIPLY',s.math('SUBTRACT',1.,s.ramp(s.math('ABSOLUTE',s.math('SUBTRACT',z,.50)),.02,.075)),.3); c=s.mix(kn,c,rgb('5e3626'))
    at=s.n('ShaderNodeAttribute',attribute_name='lips').outputs['Fac']; c=s.mix(s.math('MULTIPLY',at,.6),c,rgb('7a3f38')); an=s.n('ShaderNodeAttribute',attribute_name='fingernails').outputs['Fac']; c=s.mix(s.math('MULTIPLY',an,.6),c,rgb('b98468'))
    asc=s.n('ShaderNodeAttribute',attribute_name='scalp').outputs['Fac']; c=s.mix(s.math('MULTIPLY',asc,.85),c,rgb('1d1512'))
    v=s.n('ShaderNodeTexVoronoi',{'Vector':rp,'Scale':900}).outputs['Distance']; sw=s.ramp(s.noise(rp,14,5,.65),.42,.68)
    r=s.fmix(sw,.52,.30); r=s.math('ADD',r,s.math('MULTIPLY',v,.12))
    drops=s.n('ShaderNodeTexVoronoi',{'Vector':rp,'Scale':210}).outputs['Distance']; dh=s.math('MULTIPLY',s.math('SUBTRACT',1.,s.ramp(drops,.08,.22)),s.ramp(s.noise(rp,30,3),.55,.68))
    h=s.math('ADD',s.math('ADD',v,s.math('MULTIPLY',n3,.5)),s.math('MULTIPLY',dh,2.2))
    s.b.inputs['Subsurface Radius'].default_value=(1,.35,.18); s.b.inputs['Subsurface Scale'].default_value=.006
    return s.set(Base_Color=c,Roughness=r,Normal=s.bump(h,.0005,.8),Subsurface_Weight=.18,Coat_Weight=s.math('MULTIPLY',sw,.22),Coat_Roughness=.22)
def m_foam():
    s=M('Foam'); rp=s.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; x,y,z=s.sep(rp); c=s.mix(s.noise(rp,18,5),rgb('e9e5dc'),rgb('d6cfc2'))
    d=s.math('MULTIPLY',s.math('SUBTRACT',1.,s.ramp(z,-.032,-.004)),s.ramp(s.noise(rp,60,5,.7),.3,.62)); c=s.mix(s.math('MULTIPLY',d,.6),c,rgb('8a4a3a')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(rp,120,4,.7),.58,.7),.35),c,rgb('6f5a4c'))
    st=s.math('SUBTRACT',1.,s.ramp(s.math('ABSOLUTE',s.math('ADD',z,s.math('ADD',.006,s.math('MULTIPLY',y,.03)))),.0018,.0026)); c=s.mix(st,c,rgb('ff6a2a'))
    v=s.n('ShaderNodeTexVoronoi',{'Vector':rp,'Scale':700}).outputs['Distance']; wr=s.n('ShaderNodeTexWave',{'Vector':s.scale(rp,(0,1,1.5)),'Scale':34,'Distortion':2.,'Detail':1}).outputs[1]
    return s.set(Base_Color=c,Roughness=s.fmix(s.noise(rp,80,4),.5,.78),Normal=s.bump(s.math('ADD',s.math('MULTIPLY',v,.3),s.math('MULTIPLY',wr,.8)),.0011,.7),Subsurface_Weight=.08)
def m_upper():
    s=M('Upper'); u,v,_=s.sep(s.n('ShaderNodeUVMap').outputs[0]); a=s.math('ABSOLUTE',v); rp=s.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']
    q=s.n('ShaderNodeCombineXYZ',{0:u,1:s.math('MULTIPLY',v,.11)}).outputs[0]
    vv=s.n('ShaderNodeTexVoronoi',{'Vector':q,'Scale':330}); vv.inputs['Randomness'].default_value=.15; dist=vv.outputs['Distance']; hole=s.math('SUBTRACT',1.,s.ramp(dist,.22,.36))
    c=s.mix(s.noise(rp,25,4),rgb('1f5fa8'),rgb('184a86')); c=s.mix(s.math('MULTIPLY',hole,.8),c,rgb('0a1a30'))
    # overlays: eyestay, heel counter, toe rand, 3 slanted straps
    ey=s.math('MULTIPLY',s.math('MULTIPLY',s.ramp(a,.17,.19),s.math('SUBTRACT',1.,s.ramp(a,.36,.38))),s.math('MULTIPLY',s.ramp(u,.115,.12),s.math('SUBTRACT',1.,s.ramp(u,.208,.213))))
    hc=s.math('SUBTRACT',1.,s.ramp(s.math('ADD',u,s.math('MULTIPLY',a,-.03)),.028,.031)); tr=s.math('MULTIPLY',s.ramp(s.math('ADD',a,s.math('MULTIPLY',u,1.2)),1.16,1.175),1.)
    sl=s.math('ADD',u,s.math('MULTIPLY',a,-.055)); f=s.math('ABSOLUTE',s.math('SUBTRACT',s.math('FRACT',s.math('DIVIDE',s.math('SUBTRACT',sl,.055),.021)),.5)); sw=s.math('MULTIPLY',s.math('SUBTRACT',1.,s.ramp(f,.2,.225)),s.math('MULTIPLY',s.ramp(sl,.0545,.0555),s.math('SUBTRACT',1.,s.ramp(sl,.0970,.0975)))); sw=s.math('MULTIPLY',sw,s.ramp(a,.3,.32))
    ov=s.math('MAXIMUM',s.math('MAXIMUM',ey,hc),tr); c=s.mix(ov,c,s.mix(s.noise(rp,40,4),rgb('123a6b'),rgb('0e2c52'))); c=s.mix(sw,c,s.mix(s.noise(rp,60,4),rgb('f2efe8'),rgb('cfc7ba')))
    d=s.math('MULTIPLY',s.ramp(a,.55,1.),s.ramp(s.noise(rp,50,5,.7),.4,.7)); c=s.mix(s.math('MULTIPLY',d,.55),c,rgb('8d5546')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(rp,14,5,.65),.45,.75),.22),c,rgb('a08a78'))
    flat=s.math('MAXIMUM',ov,sw); h=s.math('ADD',s.math('MULTIPLY',s.math('MULTIPLY',hole,-1.),s.math('SUBTRACT',1.,flat)),s.math('MULTIPLY',flat,1.3))
    return s.set(Base_Color=c,Roughness=s.fmix(flat,.85,.45),Normal=s.bump(h,.0009,1.),Sheen_Weight=.1)
def m_hair():
    m=bpy.data.materials.new('Hair'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); h=t.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'; h.inputs['Melanin'].default_value=.97; h.inputs['Melanin Redness'].default_value=.6; h.inputs['Roughness'].default_value=.32; h.inputs['Radial Roughness'].default_value=.35; h.inputs['Random Color'].default_value=.3; h.inputs['Random Roughness'].default_value=.3; t.links.new(h.outputs[0],o.inputs[0]); return m
def m_seat():
    s=M('Seat'); rnd=s.n('ShaderNodeObjectInfo').outputs['Random']; c=s.mix(rnd,rgb('2f63a0'),rgb('5b83ad')); c=s.mix(s.ramp(rnd,.90,.905),c,rgb('c9c3b5')); p=s.pos(); c=s.mix(s.math('MULTIPLY',s.noise(p,12,4),.35),c,rgb('8d8273')); return s.set(Base_Color=c,Roughness=s.fmix(s.noise(p,20,4),.35,.65),Normal=s.bump(s.noise(p,90,3),.001,.5))
def m_glass():
    s=M('Tower'); p=s.obj(); x,y,z=s.sep(p); r=s.n('ShaderNodeObjectInfo').outputs['Random']; u=s.math('ADD',x,y)
    fl=s.ramp(s.math('FRACT',s.math('DIVIDE',s.math('ADD',z,200),3.6)),.26,.29); mu=s.ramp(s.math('FRACT',s.math('DIVIDE',s.math('ADD',u,200),1.6)),.06,.08); g=s.math('MULTIPLY',fl,mu)
    cell=s.n('ShaderNodeTexWhiteNoise',{0:s.n('ShaderNodeCombineXYZ',{0:s.math('FLOOR',s.math('DIVIDE',u,1.6)),1:s.math('FLOOR',s.math('DIVIDE',z,3.6)),2:r}).outputs[0]}).outputs[0]
    gc=s.mix(cell,rgb('2c3c49'),rgb('4b6274')); c=s.mix(g,s.mix(r,rgb('a8a198'),rgb('8c8f92')),gc); s.set(Base_Color=c,Roughness=s.fmix(g,.8,s.fmix(cell,.08,.25)),Normal=s.bump(s.noise(p,.6,3),.03,.25))
    cam=s.n('ShaderNodeCameraData').outputs['View Distance']; f=s.math('SUBTRACT',1.,s.math('EXPONENT',s.math('MULTIPLY',cam,-.0021))); e=s.n('ShaderNodeEmission',{0:HAZE,1:1.}); m=s.n('ShaderNodeMixShader',{0:f}); s.t.links.new(s.b.outputs[0],m.inputs[1]); s.t.links.new(e.outputs[0],m.inputs[2]); s.t.links.new(m.outputs[0],s.out.inputs[0]); return s.m
HAZE=(.62,.60,.60,1)
# ================= geometry helpers
def mesh(name,V,F,mat=None,smooth=False,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); me.update(); o=bpy.data.objects.new(name,me); (parent or col).objects.link(o)
    if mat: me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def bevel(o,w=.01,s=2): m=o.modifiers.new('bv','BEVEL'); m.width=w; m.segments=s; m.limit_method='ANGLE'; return o
def box(name,c,d,mat,bw=.01,parent=None):
    x,y,z=[q/2 for q in d]; V=[(a*x,b*y,e*z) for a in(-1,1) for b in(-1,1) for e in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(name,V,F,mat,parent=parent); o.location=c; bevel(o,bw); return o
def tube(name,P,r,mat,n=12,parent=None):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; s=cu.splines.new('POLY'); s.points.add(len(P)-1)
    for a,p in zip(s.points,P): a.co=(*p,1)
    s.use_smooth=True; o=bpy.data.objects.new(name,cu); (parent or col).objects.link(o); cu.materials.append(mat); return o
def append(name):
    f=f'{A}mod/{name}/{name}.blend'
    with bpy.data.libraries.load(f) as (a,b): b.objects=[x for x in a.objects]
    obs=[o for o in b.objects if o and o.type=='MESH']
    for im in bpy.data.images:
        if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath,library=im.library)):
            g=os.path.join(A,'mod',name,'textures',os.path.basename(im.filepath.replace('\\','/')))
            if os.path.exists(g): im.filepath=g
    return obs
# ================= runner
MAT=dict(Body=m_skin(),Shirt=fabric('Shirt','d2c260','waffle_pique_cotton',True,.28),Shorts=fabric('Shorts','14171d','bi_stretch',False,.26),Socks=fabric('Sock','e4e2dc','terry_cloth',False,.12),Midsole=m_foam(),Upper=m_upper(),Tongue=fabric('Tongue','16406f','terry_cloth',False,.1),Laces=fabric('Lace','eae7df','waffle_pique_cotton',False,.04),Outsole=m_paint('Rubber','24221f','312c28',(.55,.85),0,.55,.0006,12),Eye=m_paint('Eye','e8e4de',None,(.1,.15),0,0))
VEL={}; SH=0.033    # sole height added so the lowest lug touches the track
CLEAR=None
def setup_runner():
    global CLEAR
    # skin that the shorts always cover is removed (faces only), so it can never poke through
    if MOTION in('knee','bend','swing'):
        me=bpy.data.objects['Body'].data; R_=REST['Body']; sz=REST['Shorts']; lo,hi,xm=sz[:,2].min()+.07,sz[:,2].max()-.012,np.abs(sz[:,0]).max()+.01
        hid=(R_[:,2]>lo)&(R_[:,2]<hi)&(np.abs(R_[:,0])<xm); bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(hid[v.index] for v in f.verts)],context='FACES_ONLY'); bm.to_mesh(me); bm.free(); print('hidden skin faces removed; verts',len(me.vertices),len(R_))
    low=np.minimum(CY['Outsole_L'][:,:,2].min(1),CY['Outsole_R'][:,:,2].min(1))
    stance=low<np.percentile(low,45); corr=np.where(low<0,-low,0) ; base=-np.percentile(low,25)
    c=np.maximum(-low,base-0.0) ; c=np.where(-low>base,-low,base)
    k=np.exp(-.5*(np.arange(-12,13)/3.)**2); k/=k.sum(); c=np.maximum(np.convolve(np.concatenate([c[-12:],c,c[:12]]),k,'valid'),-low); CLEAR=c
    if MOTION in('walk','stroll'):
        k2=np.exp(-.5*(np.arange(-6,7)/1.6)**2); k2/=k2.sum(); g_=-low; c=np.convolve(np.concatenate([g_[-6:],g_,g_[:6]]),k2,'valid')-.001; CLEAR=c
    print('LIFT',c.min(),c.max(),'gap',(low+c).min(),(low+c).max())
    c=np.zeros(T); CLEAR=c   # the bake already plants the feet on z=0
    for n in CHAR:
        CY[n]=CY[n]+np.array([0,0,1],'f')*c[:,None,None]; o=bpy.data.objects[n]; me=o.data; me.materials.clear(); me.materials.append(MAT[n.split('_')[0]]); 
        for p in me.polygons: p.material_index=0
        rest=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a=np.empty(len(me.vertices)*3,'f'); REST[n].ravel(); rest.data.foreach_set('vector',REST[n].ravel().astype('f'))
        me.attributes.new('velocity','FLOAT_VECTOR','POINT')
        me.polygons.foreach_set('use_smooth',[not n.startswith('Outsole')]*len(me.polygons))
        for q in ('lips','scalp','fingernails'):
            if n=='Body' and q in o.vertex_groups:
                gi=o.vertex_groups[q].index; w=np.zeros(len(me.vertices),'f')
                for v in me.vertices:
                    for g in v.groups:
                        if g.group==gi: w[v.index]=g.weight
                if q in me.attributes: continue
                o.vertex_groups[q].name=q+'_g'; at=me.attributes.new(q,'FLOAT','POINT'); at.data.foreach_set('value',w)
        VEL[n]=(np.roll(CY[n],-1,0)-np.roll(CY[n],1,0))*60.
    CY['_head'][:,2,3]+=c; CY['_fore'][:,2,3]+=c
REST=dict(np.load('rest.npz'))
def set_phase(t,ph0=0.):
    ph=(ph0+t*120)%T; i=int(ph); f=ph-i; j=(i+1)%T
    for n in CHAR:
        me=bpy.data.objects[n].data; me.vertices.foreach_set('co',(CY[n][i]*(1-f)+CY[n][j]*f).ravel()); me.attributes['velocity'].data.foreach_set('vector',(VEL[n][i]*(1-f)+VEL[n][j]*f).ravel()); me.update()
def bone_at(k,t,ph0): 
    ph=(ph0+t*120)%T; i=int(ph); f=ph-i; j=(i+1)%T; a=Matrix(CY[k][i].tolist()); b=Matrix(CY[k][j].tolist()); return a.lerp(b,f)
def hair():
    me=bpy.data.objects['Body'].data; R=REST['Body']; w=np.zeros(len(me.vertices)); me.attributes['scalp'].data.foreach_get('value',w)
    P=[];Nn=[];ar=[]
    for p in me.polygons:
        v=list(p.vertices)
        if min(w[i] for i in v)>.4:
            q=R[v]; P.append(q); ar.append(np.linalg.norm(np.cross(q[2]-q[0],q[-1]-q[1]))/2)
    ar=np.array(ar); cnt=30000; pick=rng.choice(len(P),cnt,p=ar/ar.sum()); print('scalp area',ar.sum()); cen=R[w>.4].mean(0)
    pts=[];K=5; top=R[w>.4][:,2].max(); lowz=R[w>.4][:,2].min()
    for i in pick:
        q=P[i]; a,b=rng.random(2); r=(q[0]*(1-a)+q[1]*a)*(1-b)+(q[-1]*(1-a)+q[2]*a)*b
        n=np.cross(q[1]-q[0],q[-1]-q[0]); n/=np.linalg.norm(n); 
        hgt=(r[2]-lowz)/(top-lowz); L=(.006+.026*np.clip((hgt-.18)/.45,0,1))*rng.uniform(.75,1.15)
        comb=np.array([.25*np.sign(r[0]-.02)*min(1,abs(r[0])*12),-.55 if r[1]<cen[1]+.02 else .25,-.45 if hgt<.72 else .05]); comb+=rng.normal(0,.16,3); comb-=n*(comb@n); 
        d=n*.75; s=r-n*.0008; pts.append(s)
        for k in range(1,K): d=d+comb*.42; d/=np.linalg.norm(d); s=s+d*L/(K-1); pts.append(s)
    hc=bpy.data.hair_curves.new('Hair'); hc.add_curves([K]*cnt); hc.position_data.foreach_set('vector',np.array(pts,'f').ravel())
    ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.array([.00006,.000055,.00005,.00004,.00001],'f'),cnt)); o=bpy.data.objects.new('Hair',hc); col.objects.link(o); hc.materials.append(m_hair()); return o
def anim_runner(y0,ph0,speed=SPEED,x0=0.):
    H=bpy.data.objects['Hair']; rh=Matrix(np.load('rest_head.npy').tolist()).inverted(); H.rotation_mode='QUATERNION'; lq=None
    W_=bpy.data.objects.get('Watch'); rf=Matrix(np.load('rest_fore.npy').tolist()).inverted()
    for f in range(-1,NF+2):
        t=f/FPS; y=y0-speed*t; X=Matrix.Translation((x0,y,0))
        for n in CHAR:
            o=bpy.data.objects[n]; o.location=(x0,y,0); o.keyframe_insert('location',frame=f)
        for o,k,r in ((H,'_head',rh),(W_,'_fore',rf)):
            if o: 
                m=X@bone_at(k,t,ph0)@r@(o.get('off') and Matrix([o['off'][i*4:i*4+4] for i in range(4)]) or Matrix()); l,q,s=m.decompose(); o.rotation_mode='QUATERNION'; o.location=l; o.scale=s
                if o.get('lq') and Quaternion(o['lq']).dot(q)<0: q.negate()
                o['lq']=list(q); o.rotation_quaternion=q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
    lin()
def lin():
    for a in bpy.data.actions:
        try: cs=[c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
        except Exception: cs=a.fcurves
        for c in cs:
            c.extrapolation='LINEAR'
            for k in c.keyframe_points: k.interpolation='LINEAR'
# ================= environment
XIN,XOUT=3.05,-6.71; HDRI='kloppenheim_06_puresky'
SUNV=Vector((math.sin(math.radians(38))*math.cos(math.radians(15)),-math.cos(math.radians(38))*math.cos(math.radians(15)),math.sin(math.radians(15))))
def world(strength=.5):
    w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=next(n for n in t.nodes if n.type=='BACKGROUND'); e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(A+'hdri/'+HDRI+'.hdr'); mp=t.nodes.new('ShaderNodeMapping'); tc=t.nodes.new('ShaderNodeTexCoord')
    t.links.new(tc.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength
    import cv2; im=cv2.imread(A+'hdri/'+HDRI+'.hdr',-1); g=im.sum(2); hh,ww=g.shape; iy,ix=np.unravel_index(g.argmax(),g.shape); u=(ix+.5)/ww; print('sun px',ix/ww,iy/hh,'max',g.max(),'median sky',np.median(g[:hh//2]))
    phi=-(u-.5)*2*math.pi  # blender: u = (atan2(y,-x)+pi)/2pi
    # direction of texture u : x=-cos(2pi u - pi), y = sin(2pi u - pi)
    a=2*math.pi*u-math.pi; d=Vector((-math.cos(a)*-1 if False else -math.cos(a),math.sin(a),0)); want=math.atan2(SUNV.y,SUNV.x); have=math.atan2(d.y,d.x); mp.inputs['Rotation'].default_value=(0,0,have-want)
    w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=512
def key(power=200000,size=3.,colr=(1.,.76,.52)):
    l=bpy.data.lights.new('Key','AREA'); l.shape='DISK'; l.size=size; l.energy=power; l.color=colr; o=bpy.data.objects.new('Key',l); col.objects.link(o); o.location=SUNV*80+Vector((0,-6,0)); o.rotation_euler=(-SUNV).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
def ground(detail_y=(6,-26),grass=True,gx=(3.2,9)):
    tr=mesh('Track',[(XOUT,140,0),(XIN,140,0),(XIN,-140,0),(XOUT,-140,0)],[(3,2,1,0)][:1],m_track())
    mesh('Infield',[(XIN+.05,150,-.012),(100,150,-.012),(100,-170,-.012),(XIN+.05,-170,-.012)],[(3,2,1,0)],m_grass())
    con=m_conc(); mesh('Apron',[(XOUT,150,-.01),(XOUT,-170,-.01),(-60,-170,-.01),(-60,150,-.01)],[(3,2,1,0)],con)
    al=m_paint('Kerb','d9d6cf','c5c0b6',(.35,.6),.0,.45,.0005,4)
    for k in range(-16,10): box('kerb',(XIN+.03,k*4.,.03),(.05,3.985,.05),al,.008)
    if grass:
        G=bpy.data.collections.new('gsrc'); obs=append('grass_bermuda_01'); src=[]
        for o in obs:
            if 'geometry' in o.name or 'single' in o.name or 'dead' in o.name: continue
            src.append(o)
        
        n=0
        for y in np.arange(detail_y[1],detail_y[0],.075):
            for x in np.arange(gx[0],gx[1],.075):
                d=x-gx[0]
                if rng.random()>1.1*math.exp(-d/1.3): continue
                s=random.choice(src); o=bpy.data.objects.new('g',s.data); col.objects.link(o); k=rng.uniform(.8,1.5)*(1+.15*d); o.scale=(k,k,k*rng.uniform(.5,.9)); o.location=(x+rng.uniform(-.04,.04),y+rng.uniform(-.04,.04),-.012); o.rotation_euler=(rng.normal(0,.1),rng.normal(0,.1),rng.uniform(0,6.28)); n+=1
        print('grass inst',n)
def stand(y0=30,y1=-110):
    con=m_conc('StandConc','b5aca0',.33,.6); cor=m_corr(); yel=m_paint('Yellow','e3a81c','cf9210',(.35,.6),0,.4); ste=m_paint('Steel','8f9296','7c8085',(.35,.6),.3,.35); seat=m_seat(); ry=m_paint('Rail','cfcac0','b9b2a6',(.3,.55),.4,.4)
    L=y0-y1; cy=(y0+y1)/2; X0=-10.6
    box('wall',(X0,cy,.75),(.22,L,1.5),con,.02)
    for z in (1.75,2.05): tube('rail',[(X0,y0,z),(X0,y1,z)],.022,ry)
    for y in np.arange(y1,y0,2.): tube('post',[(X0,y,1.5),(X0,y,2.05)],.02,ry)
    N_=20
    for k in range(N_): box('step',(X0-1.0-.8*k,cy,.6+.38*k),(.82,L,.38+1.),con,.012)
    # seat: moulded bucket
    a=np.linspace(-1,1,7); prof=[(0.20,.0),(.19,.03),(.0,.015),(-.16,.03),(-.20,.10),(-.23,.30),(-.24,.34)]; V=[];F=[]
    for (px,pz) in prof:
        for q in a: V.append((px+.03*q*q*(1 if pz<.05 else 1.2),q*.215,pz+.02*q*q))
    for i in range(len(prof)-1):
        for j in range(6): F.append((i*7+j,i*7+j+1,i*7+j+8,i*7+j+7))
    st=mesh('seat',V,F,seat,True); m=st.modifiers.new('s','SOLIDIFY'); m.thickness=.012; m=st.modifiers.new('ss','SUBSURF'); m.levels=1; m.render_levels=1
    dg=bpy.context.evaluated_depsgraph_get(); sm=bpy.data.meshes.new_from_object(st.evaluated_get(dg)); bpy.data.objects.remove(st); n=0
    for k in range(N_):
        for y in np.arange(y1+.4,min(y0,8)-.4,.52):
            if abs((y%12)-6)<.65: continue
            o=bpy.data.objects.new('seat',sm); col.objects.link(o); o.location=(X0-1.02-.8*k,y,.6+.38*k+.69+.10); n+=1
    print('seats',n)
    # cantilever roof
    for y in np.arange(y1+4,y0,8.):
        V=[(-29,-.35,12.2),(-29,.35,12.2),(-29,.35,15.2),(-29,-.35,15.2),(-6.5,-.25,15.6),(-6.5,.25,15.6),(-6.5,.25,16.3),(-6.5,-.25,16.3)]
        o=mesh('truss',V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],cor); o.location=(0,y,0); bevel(o,.03)
        o=box('col',(-28.4,y,7),(.9,.7,14),con,.03)
        tube('mast',[(-29,y,14),(-29,y,23)],.22,yel); tube('tie',[(-29,y,22.6),(-12,y,16.2)],.10,yel); tube('tie',[(-29,y,22.6),(-19,y,15.9)],.10,yel); tube('back',[(-29,y,22.6),(-35,y,0)],.12,yel)
    o=box('roof',(-17.5,cy,16.15),(23,L,.10),cor,.02); o.rotation_euler=(0,math.radians(-1.8),0); o.location.z=16.4
    box('fascia',(-6.3,cy,16.0),(.12,L,.9),cor,.02)
    for y in (y1+10,y1-20):
        tube('pole',[(-7.9,y,0),(-7.9,y,30)],.28,ste)
def trees():
    out=[]
    for nm in ('tree_small_02','island_tree_02'):
        obs=append(nm); obs=[o for o in obs if not any(o.name.upper().endswith('LOD%d'%k) for k in (1,2,3))]
        print(nm,[(o.name,len(o.data.vertices),[round(x,1) for x in o.dimensions]) for o in obs]); out.append(obs)
    def put(k,x,y,s):
        r=rng.uniform(0,6.28)
        for o in out[k]:
            q=bpy.data.objects.new('t',o.data); col.objects.link(q); q.matrix_world=Matrix.Translation((x,y,-.05))@Matrix.Rotation(r,4,'Z')@Matrix.Scale(s,4)@o.matrix_basis
    return put
def towers():
    g=m_glass()
    for (x,y,w,d,h) in ((60,-330,34,26,70),(105,-300,28,28,55),(150,-280,40,24,80),(20,-380,30,30,92),(-22,-420,36,26,64),(-60,-400,30,30,85),(190,-190,30,40,60),(200,-90,34,34,72),(205,20,30,40,52),(180,90,40,30,66)):
        k=1.9; box('tower',(x*k,y*k,h/2),(w,d,h),g,.4); box('tower',(x*k+w*.2,y*k-d*.2,h*.56),(w*.5,d*.5,h*1.1),g,.4)
def haze(d=.0009):
    m=bpy.data.materials.new('Haze'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); v=t.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=d; t.links.new(v.outputs[0],o.inputs['Volume']); return m
# ================= camera
def camera(lens,fs=2.8):
    c=bpy.data.cameras.new('Cam'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.dof.use_dof=True; c.dof.aperture_fstop=fs; c.dof.aperture_blades=9; o=bpy.data.objects.new('Cam',c); col.objects.link(o); sc.camera=o; c.clip_end=2000; c.clip_start=.05; return o
def cam_anim(o,fn):
    lq=None
    for f in range(-1,NF+2):
        t=f/FPS; loc,tgt,foc=fn(t); loc=Vector(loc); q=(Vector(tgt)-loc).to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'
        if lq and lq.dot(q)<0: q.negate()
        lq=q; o.location=loc; o.rotation_quaternion=q; fd=(Vector(foc)-loc).dot((Vector(tgt)-loc).normalized()); o.data.dof.focus_distance=fd
        o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f); o.data.dof.keyframe_insert('focus_distance',frame=f)
    lin()
def render_setup(w,h,spp,exposure=0.,noise=.03):
    r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=False; c.adaptive_threshold=noise; c.adaptive_min_samples=max(6,spp//4); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.transparent_max_bounces=8; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.sample_clamp_direct=0; c.use_light_tree=False; c.use_fast_gi=(S!=2); c.fast_gi_method='REPLACE'; c.ao_bounces_render=1; sc.world.light_settings.distance=8; c.denoising_prefilter='ACCURATE'; c.denoising_quality='BALANCED'; c.blur_glossy=.5
    r.resolution_x,r.resolution_y=w,h; r.resolution_percentage=100; r.fps=FPS; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.use_persistent_data=True; r.threads_mode='AUTO'
    r.image_settings.file_format='PNG'; sc.view_settings.view_transform='AgX'
    for L_ in ('AgX - Medium High Contrast','Medium High Contrast'):
        try: sc.view_settings.look=L_; break
        except Exception as e: err=e
    print('LOOK',sc.view_settings.look); sc.view_settings.exposure=exposure
