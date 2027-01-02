# smoother voiceover: better voice, calmer pace, gentle clean-up (no harsh boost, soft compression, de-ess, a little room)
import sys,json,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,fftconvolve
from kokoro_onnx import Kokoro
SR=48000
V=np.load('/home/claude/voice/voices.bin'); k=Kokoro('/home/claude/voice/kokoro.onnx','/home/claude/voice/voices.bin')
STY={'female':V['af_heart'],'male':V['am_michael']*.55+V['am_fenrir']*.45,'warm':V['af_heart']*.6+V['af_bella']*.4}
f=lambda x,t,hz,o=2:sosfiltfilt(butter(o,hz,t,fs=SR,output='sos'),x)
def env(x,a=.006,r=.12):
    y=np.zeros_like(x); e=0.; ca,cr=np.exp(-1/(SR*a)),np.exp(-1/(SR*r))
    for i,v in enumerate(np.abs(x)): c=ca if v>e else cr; e=c*e+(1-c)*v; y[i]=e
    return y
def clean(a,sr):
    a=resample_poly(np.asarray(a,'d'),SR//1000,sr//1000); a=f(a,'high',75)
    a=a+f(a,'band',[140,320],1)*.16-f(a,'band',[2600,4200],1)*.10          # warmer, less edge
    s=f(a,'band',[5200,9500]); es=env(s,.002,.05); en=env(a,.005,.08)+1e-5; a=a-s*np.clip((es/en-.28)/.5,0,.6)   # soften s and sh
    a/=np.sqrt((a[np.abs(a)>.02]**2).mean())/.12
    e=env(a)+1e-6; g=np.where(e>.12,(e/.12)**(-.45),1.); a=a*g                # soft 2:1 levelling
    n=int(.16*SR); ir=np.random.default_rng(1).normal(0,1,n)*np.exp(-np.arange(n)/SR*34); ir=f(ir,'band',[250,5000]); ir/=np.sqrt((ir**2).sum()); w=fftconvolve(a,ir); a=np.concatenate([a,np.zeros(n-1)])+w*.045
    nz=np.nonzero(np.abs(a)>.006)[0]; a=a[max(0,nz[0]-480):nz[-1]+int(.06*SR)]; m=int(.012*SR); a[:m]*=np.linspace(0,1,m); m=int(.05*SR); a[-m:]*=np.linspace(1,0,m)
    return a/np.sqrt((a[np.abs(a)>.02]**2).mean())*.15
def say(t,v,sp):
    a,sr=k.create(t,voice=STY[v].astype('f'),speed=sp,lang='en-us'); return clean(a,sr)
VN={'f':'female','m':'male'}
if __name__=='__main__':
    ep,v=sys.argv[1],sys.argv[2]; out=sys.argv[3] if len(sys.argv)>3 else 'vo'; os.makedirs(out,exist_ok=True)
    for i,x in enumerate(json.load(open(f'eps/ep{ep}.json'))['shots']):
        L_=x['vo'] if isinstance(x['vo'],list) else [[v[0],x['vo']]]; sp=.95      # a line can be shared: [["f","..."],["m","..."]]
        def make(sp):
            P=[say(t,VN[w],sp) for w,t in L_]; r=[P[0]]
            for p in P[1:]: r+=[np.zeros(int(.16*SR)),p]
            return np.concatenate(r)
        a=make(sp)
        while len(a)/SR>4.25: sp+=.05; a=make(sp)
        sf.write(f'{out}/ep{ep}_{i+1}.wav',np.clip(a,-.99,.99),SR); print(i+1,round(len(a)/SR,2),'speed',round(sp,2),L_,flush=True)
