import sys,time,json
def argv(k,d): return next((a.split('=')[1] for a in sys.argv if a.startswith(k+'=')),d)
S=int(argv('shot','1')); RES=float(argv('res','1')); SPP=int(argv('spp','24')); FR=argv('frames','60'); OUT=argv('out','still'); NOISE=float(argv('noise','.04'))
EP=argv('ep','01'); INFO=json.load(open(f'eps/ep{EP}.json')); SX=(INFO['shots']+INFO.get('extra',[]))[S-1]; MOTION=SX['motion']; SLOW=SX.get('slow',1)
exec(open('scene.py').read())
FPS=int(round(24/SLOW))      # slow motion: time and motion blur both follow
if os.path.exists(f'eps/ep{EP}_pre.py'): exec(open(f'eps/ep{EP}_pre.py').read())
setup_runner(); H=hair(); world(.5); key()
v=SPEED
def ez(t,a,b): k=min(max(t/5/SLOW,0),1); return a+(b-a)*(k*.7+.3*k*k*(3-2*k))
PH=0.; EXP=0.
ph=lambda k:PHASE[min(k,len(PHASE))-1]
PHASE=json.load(open(f'eps/ep{EP}_phase.json'))
exec(open(f'eps/ep{EP}.py').read())
render_setup(int(round(864*RES/2)*2),int(round(1536*RES*float(argv('hh','1'))/2)*2),SPP,EXP,NOISE)
if INFO.get('tmb'): sc.cycles.transparent_max_bounces=INFO['tmb']; sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=1
a=[int(x) for x in FR.split('-')]; fr=range(a[0],a[-1]+1,int(argv('step','1')))
os.makedirs(OUT,exist_ok=True)
for f in fr:
    p=f'{OUT}/s{S}_{f:04d}.png'
    if os.path.exists(p) and argv('skip','0')=='1': continue
    t0=time.time(); set_phase(f/FPS,PH); sc.frame_set(f); 
    sc.render.filepath=os.path.abspath(p)+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print('FRAME',S,f,round(time.time()-t0,1),flush=True)
