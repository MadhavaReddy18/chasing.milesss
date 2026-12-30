import cv2,numpy as np,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
import json
W,H,F=1080,1920,24; EP=sys.argv[1]; src=sys.argv[2]; out=sys.argv[3]; only=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None; INFO=json.load(open(f'eps/ep{EP}.json'))
TX=[(s['a'],s['b'],s['pos']) for s in INFO['shots']]+[('Follow for\nmore','@chasing.milesss',INFO['shots'][-1]['pos'])]; SW=62
P='/usr/share/fonts/truetype/google-fonts/'; f1=ImageFont.truetype(P+'Poppins-Bold.ttf',104); f2=ImageFont.truetype(P+'Poppins-Medium.ttf' if os.path.exists(P+'Poppins-Medium.ttf') else P+'Poppins-Bold.ttf',48)
def lay(k):
    a,b,pos=TX[k]; im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); lines=a.split('\n'); lh=112; h=lh*len(lines)+84; y=290 if pos=='t' else 1270-h; y0=y; x=84
    im2=Image.new('L',(W,H),0); e=ImageDraw.Draw(im2)
    for l in lines:
        assert x+f1.getlength(l)<=1000, f"caption too wide: {l}"
        d.text((x,y),l,font=f1,fill=255); y+=lh
    e.text((x+3,y+26),b,font=f2,fill=255); A=np.array(im,'f')/255; Bm=np.array(im2,'f')/255
    yy=np.arange(H)[:,None]; c=y0+h/2; sc=np.exp(-((yy-c)/(h*.78))**2)*np.ones((1,W)); sc=sc*np.linspace(1,.55,W)[None]
    return A,Bm,sc.astype('f')
LAY=[lay(k) for k in range(7)]; rng=np.random.default_rng(1)
vx,vy=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)); vig=(1-.16*np.clip((vx**2*.6+vy**2*.7),0,1.4)**1.5).astype('f')[...,None]
G=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype('f'),(0,0),.75) for _ in range(9)]
def shift(a,dy): return cv2.warpAffine(a,np.float32([[1,0,0],[0,1,dy]]),(W,H))
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def frame(i):
    k,j=divmod(i,120); im=cv2.imread(f'{src}/s{k+1}_{j:04d}.png'); 
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4).astype('f'); bl=cv2.GaussianBlur(im,(0,0),1.6); im=im+(im-bl)*.75; bl=cv2.GaussianBlur(im,(0,0),14); im=im+(im-bl)*.08
    hi=np.clip(cv2.GaussianBlur(np.clip(im-205,0,50),(0,0),26),0,50); im=im+hi*.45; im*=vig
    t0,t1=0,120
    if k==5 and j<SW: t1=SW
    elif k==5: k,t0,t1=6,SW-4,130
    A,B,S=LAY[k]; q=j-t0; r=t1-j; out_=1-ease((9-r)/7) if r<9 else 1
    a=ease((q-5)/11)*out_; b=ease((q-12)/11)*out_; j=q
    im=im*(1-S[...,None]*.42*a); sh=cv2.GaussianBlur(A,(0,0),10)*a*.45; im*=(1-sh[...,None]); A2=shift(A,(1-ease((j-5)/11))*34)*a; B2=shift(B,(1-ease((j-12)/11))*24)*b
    lum=im.mean(2,keepdims=True)/255; g=G[(i*7)%9]; g=np.roll(g,((i*131)%H,(i*57)%W),(0,1)); im=im+g[...,None]*(5.2*(1-.5*lum))
    im=im*(1-A2[...,None])+A2[...,None]*np.array([246,250,252],'f'); im=im*(1-B2[...,None])+B2[...,None]*np.array([150,226,244],'f')
    return np.clip(im,0,255).astype('uint8')
if only:
    for i in only: cv2.imwrite(f'{out}_{i}.jpg',frame(i),[1,92])
else:
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i',f'audio_{EP}.wav','-c:v','libx264','-preset','medium','-b:v','9M','-maxrate','13M','-bufsize','20M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for i in range(720): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); print('exit',p.wait())
