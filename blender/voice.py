import sys,json,os,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/voice/kokoro.onnx','/home/claude/voice/voices.bin')
def say(txt,voice,speed=1.,lang='en-us'):
    a,sr=k.create(txt,voice=voice,speed=speed,lang=lang); a=np.asarray(a,'f'); nz=np.nonzero(np.abs(a)>.01)[0]; a=a[max(0,nz[0]-240):nz[-1]+1200]; return a,sr
if __name__=='__main__':
    ep=sys.argv[1]; V=sys.argv[2] if len(sys.argv)>2 else 'am_michael'; I=json.load(open(f'eps/ep{ep}.json')); os.makedirs('vo',exist_ok=True)
    for i,x in enumerate(I['shots']):
        a,sr=say(x['vo'],V)
        if len(a)/sr>4.45: a,sr=say(x['vo'],V,min(1.25,len(a)/sr/4.4))
        a=a/np.sqrt((a[np.abs(a)>.02]**2).mean())*.16; sf.write(f'vo/ep{ep}_{i+1}.wav',np.clip(a,-1,1),sr); print(i+1,round(len(a)/sr,2),x['vo'])
