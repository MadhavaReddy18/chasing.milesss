import numpy as np, wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=30.; n=int(SR*D); rng=np.random.default_rng(int(__import__('sys').argv[1])+3); t=np.arange(n)/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
import sys,json
EP=sys.argv[1]; INFO=json.load(open(f'eps/ep{EP}.json')); SH_=INFO['shots']; BEAT=INFO.get('beat',.3792)
GA={}
for m in {s['motion'] for s in SH_}:
    C=np.load(f'cycle_{m}.npz'); T=len(C['Outsole_L']); on={}
    for s in 'LR':
        z=C[f'Outsole_{s}'][:,:,2].min(1); th=z.min()+.004; h=[i for i in range(T) if z[i]<th and z[i-1]>=th]
        # the contact that follows the longest time in the air
        def air(i):
            k=1
            while z[i-k]>=th and k<T: k+=1
            return k
        on[s]=max(h,key=air) if h else None      # None: this foot stays on the ground
    if m in('swing','bend'): on={'L':None,'R':None}
    GA[m]=(T,on); print(m,T,on)
# choose each shot's start phase so that its footfalls sit on the music grid
strikes=[]; PHASE=[]
for k,s in enumerate(SH_):
    T,on=GA[s['motion']]; sl=s.get('slow',1); g=np.ceil((5*k+.12)/BEAT)*BEAT-5*k   # first beat of the shot (s)
    ph=((on['L'] or 0)-g*120*sl)%T; PHASE.append(float(ph))
    for sd in 'LR':
        if on[sd] is None: continue
        q=((on[sd]-ph)%T)/120/sl
        while q<5-.02: strikes.append((5*k+q,sd,k)); q+=T/120/sl
json.dump(PHASE,open(f'eps/ep{EP}_phase.json','w')); strikes.sort(); print(len(strikes),[round(p,1) for p in PHASE])
if len(sys.argv)>2: sys.exit()
L=np.zeros(n);R=np.zeros(n)
def add(x,tm,g=1.,pan=0.):
    i=int(tm*SR); j=min(n,i+len(x)); 
    if i<0 or j<=i: return
    L[i:j]+=x[:j-i]*g*np.cos((pan+1)*np.pi/4)*1.414; R[i:j]+=x[:j-i]*g*np.sin((pan+1)*np.pi/4)*1.414
def step(side,close):
    m=int(.22*SR); q=np.arange(m)/SR; f=rng.uniform(.93,1.07)
    th=np.sin(2*np.pi*(78*f*q+18*np.exp(-q*55)/55*-1))*np.exp(-q*34); 
    pad=lp(rng.normal(0,1,m),700)*np.exp(-q*48)*2.2; grit=bp(rng.normal(0,1,m),2200,7500)*np.exp(-q*30)*(.3+.7*(rng.random(m)>.6))*.30
    toe=np.zeros(m); k=int(.075*SR); toe[k:]=bp(rng.normal(0,1,m-k),900,4200)*np.exp(-q[:m-k]*40)*.28
    return (th*.8+pad*.7+(grit+toe)*close)*.5
lev=[(1.,1.),(.55,.5),(.5,.35),(.6,.5),(.0,.3),(.6,.5)]
for tm,s,k in strikes:
    g,c=SH_[k].get('step',[.55,.5])
    pan=.18*(1 if s=='L' else -1)
    if SH_[k].get('pass'):
        d=(tm-5*k-SH_[k]['pass']); g=.42*np.exp(-(d/1.0)**2)+.03; pan=np.clip(d*.6,-.8,.8)
    add(step(s,c),tm,g*.9,pan)
# breathing, every 4 steps (in 2, out 2) in shots 1,3,6
st=[a for a,_,_ in strikes]
for i in range(0,len(st)-4,4):
    k=int(st[i]//5); g=SH_[k].get('breath',0) if int(st[i+4]//5)==k else 0
    if not g: continue
    d=st[i+2]-st[i]; m=int(d*SR); e=np.sin(np.pi*np.linspace(0,1,m))**1.5
    add(bp(rng.normal(0,1,m),900,3800)*e,st[i],g*.7); add(bp(rng.normal(0,1,m),450,2200)*e,st[i+2],g*1.1)
# morning air + birds
air=lp(rng.normal(0,1,n),420)*.012*(1+.4*np.sin(2*np.pi*t/9)); L+=air; R+=np.roll(air,900)
for _ in range(26):
    tm=rng.uniform(0,29); f0=rng.uniform(2600,4600); pan=rng.uniform(-.9,.9); g=rng.uniform(.006,.016)
    for c in range(rng.integers(2,6)):
        m=int(rng.uniform(.05,.11)*SR); q=np.linspace(0,1,m); f=f0*(1+rng.uniform(-.1,.25)*q+.05*np.sin(2*np.pi*q*3)); add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*q)**2,tm+c*.13,g,pan)
# music locked to the footfalls
B=BEAT; t0=0.; M=np.zeros(n)
def m_add(x,tm,g): 
    i=int(tm*SR); j=min(n,i+len(x)); 
    if i>=0 and j>i: M[i:j]+=x[:j-i]*g
hz=lambda k:440*2**((k-69)/12)
prog=[[45,57,60,64,71],[41,53,60,64,69],[48,55,60,64,67],[43,55,59,62,69]]
bar=8*B; nb=int(D/bar)+2
for b in range(nb):
    ch=prog[b%4]; s=t0+b*bar-0; m=int((bar+.6)*SR); q=np.arange(m)/SR; env=np.minimum(q/.5,1)*np.minimum((bar+.6-q)/.6,1)
    pad=sum(sum(np.sin(2*np.pi*hz(k)*(1+d)*q+k)/(h) *(1 if h==1 else 0) for h in (1,)) +.35*np.sin(2*np.pi*hz(k)*2*(1+d)*q) for k in ch[1:] for d in (-.0018,.0018)); m_add(lp(pad*env,1500),s,.020)
    if b>=1:
        for e in range(8):
            if SH_[min(5,int((s+e*B)//5))].get('nodrum'): continue
            if e%2==0:
                k=int(.34*SR); r=np.arange(k)/SR; m_add(np.sin(2*np.pi*(46*r-.95*np.exp(-r*42)))*np.exp(-r*11),s+e*B,.30 if e%4==0 else .16)
            k=int(.05*SR); r=np.arange(k)/SR; m_add(hp(rng.normal(0,1,k),7000)*np.exp(-r*90),s+(e+.5)*B,.035)
            k=int(.36*SR); r=np.arange(k)/SR; m_add(np.tanh(1.6*np.sin(2*np.pi*hz(ch[0]-0)*r))*np.exp(-r*6)*np.minimum(r/.006,1),s+e*B,.10 if e not in(3,) else .05)
    ar=[ch[2]+12,ch[3]+12,ch[4]+12,ch[3]+12,ch[1]+24,ch[4]+12,ch[3]+12,ch[2]+12]
    for e,k0 in enumerate(ar):
        k=int(.7*SR); r=np.arange(k)/SR; x=(np.sin(2*np.pi*hz(k0)*r)+.35*np.sin(4*np.pi*hz(k0)*r)*np.exp(-r*9))*np.exp(-r*6.5)*np.minimum(r/.004,1); m_add(x,s+e*B,.045); m_add(x,s+(e+1.5)*B,.016)
ir=rng.normal(0,1,int(1.3*SR))*np.exp(-np.arange(int(1.3*SR))/SR*4.2); ir=lp(ir,4200); ir/=np.sqrt((ir**2).sum())
wet=fftconvolve(M,ir)[:n]*.22; Lm=M+wet; Rm=M+np.roll(wet,700)
duck=np.ones(n)
# voiceover: one line per shot, music and steps dip under it
import os,soundfile as sf
from scipy.signal import resample_poly
VO=np.zeros(n)
for k in range(len(SH_)):
    f=f'vo/ep{EP}_{k+1}.wav'
    if os.path.exists(f):
        a,sr=sf.read(f); a=resample_poly(a,SR//1000,sr//1000); i=int((5*k+.30)*SR); j=min(n,i+len(a)); VO[i:j]+=a[:j-i]
act=lp((np.abs(VO)>.004).astype(float),3,1); act=np.clip(np.convolve(act,np.ones(2400)/2400,'same')*1.6,0,1)
Lm=Lm*(1-.66*act); Rm=Rm*(1-.66*act); L=L*(1-.55*act); R=R*(1-.55*act)
L=L*1.0+Lm*.72+VO*2.3; R=R*1.0+Rm*.72+VO*2.3
f=np.minimum(1,t/.15)*np.minimum(1,(D-t)/1.0); X=np.stack([L,R],1)*f[:,None]; 
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
X=X/np.sqrt((X**2).mean())*.135                                  # level, then a look-ahead limiter (no distortion)
pk=maximum_filter1d(np.abs(X).max(1),int(.012*SR)); g_=np.minimum(1,.80/np.maximum(pk,1e-6)); g_=gaussian_filter1d(g_,int(.0035*SR)); X=X*g_[:,None]; print('limiter max dB',20*np.log10(g_.min()),'peak',np.abs(X).max()); X=np.clip(X,-.86,.86)
w=wave.open(f'audio_{EP}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((X*32767).astype('<i2').tobytes()); w.close(); print('rms',np.sqrt((X**2).mean()))
