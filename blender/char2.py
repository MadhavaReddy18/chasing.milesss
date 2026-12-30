import bpy,bmesh,numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='human.blend')
sc=bpy.context.scene
o=bpy.data.objects['Human']; arm=bpy.data.objects['Human.rig']
o.modifiers['Hide helpers'].show_viewport=False; bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh()
V=np.array([v.co[:] for v in e.vertices]); Fc=[tuple(p.vertices) for p in e.polygons]
UVs=None
G={g.name:g.index for g in o.vertex_groups}; bones=[b.name for b in arm.data.bones]; bi={G[b]:k for k,b in enumerate(bones) if b in G}
W=np.zeros((len(V),len(bones))); grpw={n:np.zeros(len(V)) for n in ('body','helper-tights','helper-l-eye','helper-r-eye','scalp','lips','fingernails','ears')}
inv={G[n]:n for n in grpw}
for v in o.data.vertices:
    for g in v.groups:
        if g.group in bi: W[v.index,bi[g.group]]=g.weight
        elif g.group in inv: grpw[inv[g.group]][v.index]=g.weight
W/=np.maximum(W.sum(1,keepdims=True),1e-6)
_h=np.load('hands.npz'); V[_h['moved']]=_h['V'][_h['moved']]
for sd_ in ('Left','Right'):
    hi=bones.index(sd_+'Hand')
    for b_ in (sd_+'FingerBase',sd_+'HandFinger1',sd_[0]+'Thumb'):
        if b_ in bones: W[:,hi]+=W[:,bones.index(b_)]; W[:,bones.index(b_)]=0
print('zero weights',(W.sum(1)<.5).sum())
def mk(name,V_,F_,W_,extra={},sub=0,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in V_],[],F_); me.update()
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob)
    for k,b in enumerate(bones):
        idx=np.nonzero(W_[:,k]>1e-4)[0]
        if len(idx):
            g=ob.vertex_groups.new(name=b)
            for i in idx: g.add([int(i)],float(W_[i,k]),'REPLACE')
    for n,w in extra.items():
        g=ob.vertex_groups.new(name=n)
        for i in np.nonzero(w>1e-4)[0]: g.add([int(i)],float(w[i]),'REPLACE')
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return ob
def sub_faces(keepv):
    F_=[f for f in Fc if all(keepv[i] for i in f)]; used=np.unique(np.concatenate([np.array(f) for f in F_])); m=-np.ones(len(V),int); m[used]=np.arange(len(used))
    return used,[tuple(int(m[i]) for i in f) for f in F_]
def apply_mods(ob):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    vg=[g.name for g in ob.vertex_groups]; ob.modifiers.clear(); ob.data=me
    for n in vg:
        if n not in ob.vertex_groups: ob.vertex_groups.new(name=n)
# ---- body
body=grpw['body']>.01
used,F_=sub_faces(body); B=mk('Body',V[used],F_,W[used],{n:grpw[n][used] for n in('scalp','lips','fingernails','ears')})
for s in 'lr':
    u,f=sub_faces(grpw[f'helper-{s}-eye']>.01); mk('Eye_'+s,V[u],f,W[u])
# ---- clothes from the tights helper
ti=grpw['helper-tights']>.01; u,f=sub_faces(ti); print('tights',len(u),V[u].min(0),V[u].max(0))
def garment(name,cuts,offs,smooth_it):
    ob=mk(name,V[u],f,W[u]); bm=bmesh.new(); bm.from_mesh(ob.data)
    for (co,no,sel) in cuts:       # remove geometry on +no side, only for selected faces
        vs=[v for v in bm.verts if sel(v.co)]; es=[e for e in bm.edges if all(sel(v.co) for v in e.verts)]; fs=[g for g in bm.faces if all(sel(v.co) for v in g.verts)]
        bmesh.ops.bisect_plane(bm,geom=vs+es+fs,plane_co=Vector(co),plane_no=Vector(no),clear_outer=False)
        n=Vector(no).normalized(); c=Vector(co)
        kill=[g for g in bm.faces if (g.calc_center_median()-c).dot(n)>1e-5 and sel(g.calc_center_median())]
        bmesh.ops.delete(bm,geom=kill,context='FACES')
    # keep the biggest island
    bm.verts.ensure_lookup_table(); seen=set(); best=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; isl=[]; seen.add(v)
        while st:
            a=st.pop(); isl.append(a)
            for ed in a.link_edges:
                b=ed.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        if len(isl)>len(best): best=isl
    bs=set(best); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in bs],context='VERTS')
    for _ in range(smooth_it):
        new={}
        for v in bm.verts:
            nb=[ed.other_vert(v).co for ed in v.link_edges if (not v.is_boundary or ed.is_boundary)]
            if nb: new[v]=v.co.lerp(sum(nb,Vector())/len(nb),.4)
        for v,c in new.items(): v.co=c
    bm.normal_update()
    N={v:v.normal.copy() for v in bm.verts}
    for v in bm.verts: v.co+=N[v]*offs(v.co,N[v])
    bm.to_mesh(ob.data); bm.free()
    m=ob.modifiers.new('s','SUBSURF'); m.levels=1; apply_mods(ob); ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons)); print(name,len(ob.data.vertices)); return ob
sh=Vector((.202,-.019,1.426)); el=Vector((.373,-.018,1.23)); ax=(el-sh); pc=sh+ax*.72
armL=lambda c:c.x>.215 and c.z>1.0; armR=lambda c:c.x<-.215 and c.z>1.0
shirt=garment('Shirt',[(pc,ax,armL),((-pc.x,pc.y,pc.z),(-ax.x,ax.y,ax.z),armR),((0,0,.90),(0,0,-1),lambda c:True),((0,-.03,1.495),(0,-.42,1),lambda c:abs(c.x)<.14 and c.z>1.38)],
    lambda c,n:.010+.022*np.clip((1.36-c.z)/.35,0,1)+(.012 if abs(c.x)>.22 else 0),5)
shorts=garment('Shorts',[((0,0,1.035),(0,0,1),lambda c:True),((0,0,.665),(0,0,-1),lambda c:True)],
    lambda c,n:.006+.026*np.clip((.98-c.z)/.3,0,1)*(1 if n.x*np.sign(c.x)>-.2 else .45),4)
# pin groups
def pin(ob,fn):
    g=ob.vertex_groups.new(name='pin')
    for v in ob.data.vertices:
        w=fn(v.co)
        if w>0: g.add([v.index],float(min(w,1)),'REPLACE')
pin(shirt,lambda c:np.clip((c.z-1.40)/.06,0,1)*np.clip((.21-abs(c.x))/.04,0,1))
pin(shorts,lambda c:np.clip((c.z-.985)/.03,0,1))
# ---- socks
rs=(V[:,2]>.035)&(V[:,2]<.21)&body; us,fs=sub_faces(rs)
S=mk('Socks',V[us],fs,W[us]); bm=bmesh.new(); bm.from_mesh(S.data)
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,.158),plane_no=(0,0,1),clear_outer=True); bm.to_mesh(S.data); bm.free()
m=S.modifiers.new('s','SUBSURF'); m.levels=1; apply_mods(S); S.data.update(); nn=np.array([v.normal[:] for v in S.data.vertices])
for v,n in zip(S.data.vertices,nn): v.co+=Vector(n)*.0028
bm=bmesh.new(); bm.from_mesh(B.data); B2=B.copy(); B2.data=B.data.copy(); B2.name='Collide'; sc.collection.objects.link(B2)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<.10],context='FACES'); bm.to_mesh(B.data); bm.free()
bm=bmesh.new(); bm.from_mesh(B2.data)
def kc(c): return c.z<.52 or c.z>1.56 or (abs(c.x)>.36 and c.z>.9)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if kc(f.calc_center_median())],context='FACES'); bm.to_mesh(B2.data); bm.free(); print('collide',len(B2.data.vertices))
# ---- shoes
def interp(k,t): k=np.array(k,float); 
def lerp(tb,x): tb=np.array(tb); return np.interp(x,tb[:,0],tb[:,1])
from scipy.interpolate import PchipInterpolator as PI
cen=PI([0,.1,.25,.45,.65,.8,.92,1],[.2055,.2055,.2075,.2095,.2075,.2030,.1965,.190])
wid=PI([0,.25,.45,.65,.8,1],[.040,.0405,.0425,.0530,.0540,.050])
def outline(uu,grow=0):  # half width incl. rounded heel & toe
    w=wid(uu)+grow; h=np.clip(uu/.115,0,1); t=np.clip((1-uu)/.24,0,1)
    return w*np.sqrt(np.clip(1-(1-h)**2,0,1))*np.clip(1-(1-t)**2.3,0,1)**.5
Y0,L=.066,-.306
bot=PI([0,.06,.2,.5,.72,.88,1],[-.020,-.030,-.033,-.029,-.0245,-.018,-.004])
top=PI([0,.2,.5,.72,.88,1],[.016,.012,.010,.006,.007,.012])
hgt=PI([0,.42,.55,.7,.82,.92,1],[.125,.122,.098,.073,.058,.046,.022])
col=PI([0,.05,.2,.33,.43],[.099,.097,.079,.092,.118])
def us_(n): t=np.linspace(0,1,n); return .5-.5*np.cos(np.pi*t)
def build_shoe(side):
    parts={}
    U=us_(64)
    # midsole: rings around outline at height levels
    prof=[(0,-.0045),(.06,-.0015),(.2,.0010),(.42,-.0002),(.55,.0012),(.8,.0002),(.94,-.0012),(1,-.0045)]
    def ring(uu,gr): 
        w=outline(uu,gr); c=cen(uu); y=Y0+L*uu; e=np.where(uu<.5,-gr*(1-uu/.5)**2,gr*((uu-.5)/.5)**2)*0
        return c,w,y
    vs=[];fs=[]; m=len(U); ringN=2*m-2
    for (t,g) in prof:
        c,w,y=ring(U,g); y=y+np.where(U<.5,1,-1)*g*abs(2*U-1)**3
        z=bot(U)*(1-t)+top(U)*t
        a=[(c[i]-w[i],y[i],z[i]) for i in range(m)]; b=[(c[i]+w[i],y[i],z[i]) for i in range(m-2,0,-1)]; vs+=a+b
    for k in range(len(prof)-1):
        for i in range(ringN): j=(i+1)%ringN; fs.append((k*ringN+i,k*ringN+j,(k+1)*ringN+j,(k+1)*ringN+i))
    for k in (0,len(prof)-1): # caps
        o_=k*ringN
        for i in range(m-1):
            a,b=o_+i,o_+i+1; c_=o_+(ringN-i)%ringN; d=o_+(ringN-i-1)%ringN
            q=[a,b,d,c_]; q=[x for n_,x in enumerate(q) if x not in q[:n_]]; 
            if len(q)>2: fs.append(tuple(q if k else q[::-1]))
    parts['Midsole']=(np.array(vs),fs,None)
    # upper
    nv=15; vs=[];fs=[];uv=[]; Uu=us_(58)*.985+.006
    for iu,uu in enumerate(Uu):
        w=outline(uu,-.0035); c=cen(uu); y=Y0-.004+(L+.010)*uu; z0=top(uu)-.004; h=hgt(uu)
        for s in (-1,1):
            for k in range(nv):
                t=k/(nv-1)
                if uu<.43: # wall up to the collar
                    zc=col(uu); z=z0+(zc-z0)*t; ank=.036*np.sqrt(max(0,1-((uu-.21)/.215)**2)) if abs(uu-.21)<.215 else 0
                    ank=max(ank,.0); bul=np.sin(np.pi*t)*.0025
                    ww=w+(ank-w)*(t**1.7)*np.clip((.43-uu)/.05,0,1)+(w*np.cos(t*np.pi/2)**.75-w)*(1-np.clip((.43-uu)/.05,0,1))+bul
                    if uu>.38: q=np.clip((.43-uu)/.05,0,1); z=z*q+(z0+(h)*np.sin(t*np.pi/2)**.85)*(1-q)
                    yy=y+ (0.004*t if uu<.05 else 0)
                    vs.append((c+s*max(ww,0),yy,z))
                else:
                    a=t*np.pi/2; vs.append((c+s*w*np.cos(a)**.72,y,z0+h*np.sin(a)**.88))
                uv.append((uu*abs(L),s*(1-t)))
    ncol=2*nv
    for iu in range(len(Uu)-1):
        for s in (0,1):
            for k in range(nv-1):
                a=iu*ncol+s*nv+k; q=(a,a+1,a+1+ncol,a+ncol); fs.append(q if s==0 else q[::-1])
    for k in range(nv-1):
        a=k; b=nv+k; fs.append((a,b,b+1,a+1))
        a=(len(Uu)-1)*ncol+k; b=a+nv; fs.append((a+1,b+1,b,a))
    parts['Upper']=(np.array(vs),fs,uv)
    # tongue
    vs=[];fs=[]; tu=np.linspace(.36,.66,14)
    for i,uu in enumerate(tu):
        z=top(uu)+hgt(uu)-.002 if uu>.43 else top(.43)+hgt(.43)+(.43-uu)*.30
        y=Y0-.004+(L+.010)*uu
        for k in range(9):
            t=(k-4)/4; vs.append((cen(uu)+t*.030,y,z+.0015-.010*t*t-.004*(uu>.43)+(0.004 if uu<.40 else 0)))
    for i in range(13):
        for k in range(8): a=i*9+k; fs.append((a,a+1,a+10,a+9))
    parts['Tongue']=(np.array(vs),fs,None)
    # laces: tubes over the eyestay
    vs=[];fs=[]
    def tube(P,r=.0021,ry=.0014):
        P=np.array(P); base=len(vs); n=10
        for i,p in enumerate(P):
            t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t); up=np.array([0,0,1.]); s=np.cross(t,up); s/=np.linalg.norm(s); q=np.cross(s,t)
            for k in range(n): a=2*np.pi*k/n; vs.append(tuple(p+s*np.cos(a)*r+q*np.sin(a)*ry))
        for i in range(len(P)-1):
            for k in range(n): fs.append((base+i*n+k,base+i*n+(k+1)%n,base+(i+1)*n+(k+1)%n,base+(i+1)*n+k))
    def surf(uu,t): # t -1..1 across the top
        a=np.pi/2-t*.62; w=outline(uu,-.0035); return np.array([cen(uu)+w*np.sign(t)*abs(np.cos(a))**.72 if t else cen(uu),Y0-.004+(L+.010)*uu,top(uu)-.004+hgt(uu)*np.sin(a)**.88+.0032])
    ey=np.linspace(.455,.655,6)
    for i in range(6):
        tube([surf(ey[i],t) for t in np.linspace(-.95,.95,14)])
        if i<5:
            tube([surf(ey[i]+(ey[i+1]-ey[i])*k/13,-.95+1.9*k/13)+np.array([0,0,.002*np.sin(np.pi*k/13)]) for k in range(14)])
            tube([surf(ey[i]+(ey[i+1]-ey[i])*k/13,.95-1.9*k/13)+np.array([0,0,.0008]) for k in range(14)])
    k0=surf(.452,0)+np.array([0,0,.003])
    for s in (-1,1):   # bow loops and tails
        tube([k0+np.array([s*.030*np.sin(np.pi*t)*(1-.25*t)+s*.004*t, -.012*np.sin(2*np.pi*t)-.004*t, .006*np.sin(np.pi*t)-.012*t*np.sin(np.pi*t)]) for t in np.linspace(0,1,18)])
        tube([k0+np.array([s*.034*t,-.018*t,.004*np.sin(np.pi*t)-.020*t*t]) for t in np.linspace(0,1,10)])
    parts['Laces']=(np.array(vs),fs,None)
    # outsole lugs
    vs=[];fs=[]
    for uu in np.arange(.03,.97,.034):
        w=outline(uu,-.006); n=max(1,int(2*w/.0135))
        if .40<uu<.52: n=max(1,n)
        for k in range(n):
            x=cen(uu)-w+(k+.5)*2*w/n; 
            if .38<uu<.55 and abs(x-cen(uu))<w*.45: continue
            hw=w/n*.80; hy=.0040; y=Y0+L*uu; sk=.0025*(1 if k%2 else -1); zb=bot(uu)
            base=len(vs)
            for (z,s) in ((zb+.003,1.),(zb-.0022,1.),(zb-.0032,.82)):
                for (a,b) in ((-1,-1),(1,-1),(1,1),(-1,1)): vs.append((x+a*hw*s,y+b*hy*s+sk*a,z+ (bot(np.clip(uu-b*hy/.306,0,1))-zb)))
            for r in range(2):
                for q in range(4): fs.append((base+r*4+q,base+r*4+(q+1)%4,base+r*4+4+(q+1)%4,base+r*4+4+q))
            fs.append((base+8,base+9,base+10,base+11))
    parts['Outsole']=(np.array(vs),fs,None)
    for n,(vv,ff,uv) in parts.items():
        vv=vv.copy()
        if side=='R': vv[:,0]*=-1; ff=[q[::-1] for q in ff]
        w=np.zeros((len(vv),len(bones))); tw=np.clip((-.135-vv[:,1])/.05,0,1); tw=tw*tw*(3-2*tw); sd='Left' if side=='L' else 'Right'
        w[:,bones.index(sd+'Foot')]=1-tw; w[:,bones.index(sd+'ToeBase')]=tw
        ob=mk(f'{n}_{side}',vv,ff,w,smooth=True)
        if uv:
            l=ob.data.uv_layers.new(name='UVMap')
            for lp in ob.data.loops: l.data[lp.index].uv=uv[lp.vertex_index]
        bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0002); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
        if n=='Upper':
            m=ob.modifiers.new('sol','SOLIDIFY'); m.thickness=.0035; m.offset=-1 
            m=ob.modifiers.new('s','SUBSURF'); m.levels=1; apply_mods(ob)
        if n=='Tongue': m=ob.modifiers.new('sol','SOLIDIFY'); m.thickness=.005; m=ob.modifiers.new('s','SUBSURF'); m.levels=1; apply_mods(ob)
        ob.data.polygons.foreach_set('use_smooth',[n!='Outsole']*len(ob.data.polygons))
for s in 'LR': build_shoe(s)
bpy.data.objects.remove(o)
for ob in sc.objects:
    if ob.type=='MESH': m=ob.modifiers.new('Armature','ARMATURE'); m.object=arm
bpy.ops.wm.save_as_mainfile(filepath='char.blend')
print([(x.name,len(x.data.vertices)) for x in sc.objects if x.type=='MESH'])
# preview
exec(open('prev.py').read())
