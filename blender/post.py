import cv2,numpy as np,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
import json
W,H,F=1080,1920,24; EP=sys.argv[1]; src=sys.argv[2]; out=sys.argv[3]; only=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 and sys.argv[4]!='all' else None; INFO=json.load(open(f'eps/ep{EP}.json'))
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
LAY=[lay(k) for k in range(7)]
fc=ImageFont.truetype(P+'Poppins-Bold.ttf',330); CNT={k:s['count'] for k,s in enumerate(INFO['shots']) if s.get('count')}; _c={}
def num(v):                  # the big step counter
    if v not in _c: im=Image.new('L',(W,H),0); ImageDraw.Draw(im).text((70,170),str(v),font=fc,fill=255); _c[v]=np.array(im,'f')/255
    return _c[v]
for k in CNT:                # its small line sits under the number
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).text((88,560),INFO['shots'][k]['b'],font=ImageFont.truetype(P+'Poppins-Bold.ttf',66),fill=255); yy=np.arange(H)[:,None]; sc_=np.exp(-((yy-420)/330)**2)*np.ones((1,W))*np.linspace(1,.55,W)[None]; LAY[k]=(num(0),np.array(im,'f')/255,sc_.astype('f'))
SS=4
def badge(kind,r,col):       # round badge with a cross or a tick, drawn large and scaled down
    R_=r*SS; im=Image.new('RGBA',(2*R_,2*R_),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse((0,0,2*R_-1,2*R_-1),fill=col+(255,)); w=int(R_*.24); q=lambda *p:[(R_+a*R_,R_+b*R_) for a,b in p]
    def ln(P): 
        d.line(P,fill=(255,255,255,255),width=w,joint='curve')
        for x,y in (P[0],P[-1]): d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=(255,255,255,255))
    if kind=='x': ln(q((-.36,-.36),(.36,.36))); ln(q((-.36,.36),(.36,-.36)))
    else: ln(q((-.42,.02),(-.12,.34),(.44,-.32)))
    return np.array(im.resize((2*r,2*r),Image.LANCZOS),'f')
RED,GRN=(222,58,50),(38,166,91)
def paste(im,b,x,y,a):
    h,w=b.shape[:2]; x,y=int(round(x)),int(round(y)); al=b[...,3:]/255*a; im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-al)+b[...,2::-1]*al; return im
f3=ImageFont.truetype(P+'Poppins-Bold.ttf',50)
def chip(t):
    w=int(f3.getlength(t)); im=Image.new('RGBA',(w+150,92),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w+149,91),46,fill=(18,22,28,205)); d.text((98,11),t,font=f3,fill=(255,255,255,255)); a=np.array(im,'f'); b=badge('ok',32,GRN); h=a[14:78,18:82]; al=b[...,3:]/255; a[14:78,18:82,:3]=h[...,:3]*(1-al)+b[...,:3]*al; a[14:78,18:82,3:]=np.maximum(h[...,3:],b[...,3:]); return a
CH=[chip('Heel'),chip('Midfoot')]; BD={k:badge(s['icon'],58,RED if s['icon']=='x' else GRN) for k,s in enumerate(INFO['shots']) if s.get('icon')}
GD={k:json.load(open(f'eps/ep{EP}_g{k+1}.json')) for k in BD}
def guides(im,k,j,a):        # dashed line straight down from the hips, and a bar to the landing foot
    G_=GD[k]; o=G_[j]; px=lambda p:(p[0]*W*SS/2,(1-p[1])*H*SS/2); s2=SS//2; L_=Image.new('RGBA',(W*s2,H*s2),(0,0,0,0)); d=ImageDraw.Draw(L_); hx,hy=px(o['hip']); gx,gy=px(o['gnd']); n=15
    for q in range(n):
        u0,u1=q/n,(q+.55)/n; d.line([(hx+(gx-hx)*u0,hy+(gy-hy)*u0),(hx+(gx-hx)*u1,hy+(gy-hy)*u1)],fill=(255,255,255,235),width=5*s2)
    d.ellipse((hx-11*s2,hy-11*s2,hx+11*s2,hy+11*s2),fill=(255,255,255,245)); col=RED if k==1 else GRN
    for sd in 'LR':
        # frames since this foot touched down
        c=0
        while j-c>=0 and G_[j-c][sd][2]<.006 and c<40: c+=1
        if c==0 or c>=12: continue
        f0=G_[j-c+1][sd][3]; 
        if f0<.05 or o[sd][3]<.05: continue
        fa=min(1,c/1.5)*min(1,(12-c)/4); fx,fy=px(o[sd]); y=gy+44*s2; A_=int(255*fa)
        d.line([(gx,y),(fx,y)],fill=col+(A_,),width=18*s2)
        for x in(gx,fx): d.line([(x,y-26*s2),(x,y+26*s2)],fill=col+(A_,),width=11*s2)
    b=np.array(L_.resize((W,H),Image.LANCZOS),'f'); al=b[...,3:]/255*a; return im*(1-al)+b[...,2::-1]*al
rng=np.random.default_rng(1)
vx,vy=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)); vig=(1-.16*np.clip((vx**2*.6+vy**2*.7),0,1.4)**1.5).astype('f')[...,None]
G=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype('f'),(0,0),.75) for _ in range(9)]
def shift(a,dy): return cv2.warpAffine(a,np.float32([[1,0,0],[0,1,dy]]),(W,H))
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def frame(i):
    k,j=divmod(i,120); K0,J0=k,j
    im=cv2.imread(f'{src}/s{k+1}_{j:04d}.png') if not(k==3 and INFO.get('extra')) else np.vstack([cv2.imread(f'{src}/s{q}_{j:04d}.png') for q in(4,7)])
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4).astype('f'); bl=cv2.GaussianBlur(im,(0,0),1.6); im=im+(im-bl)*.75; bl=cv2.GaussianBlur(im,(0,0),14); im=im+(im-bl)*.08
    hi=np.clip(cv2.GaussianBlur(np.clip(im-205,0,50),(0,0),26),0,50); im=im+hi*.45; im*=vig
    t0,t1=0,120
    if k==5 and j<SW: t1=SW
    elif k==5: k,t0,t1=6,SW-4,130
    A,B,S=LAY[k]
    if k in CNT: A=num(int(round(CNT[k]*(1-(1-min(1,max(0,(j-8)/64)))**2.2))))
    q=j-t0; r=t1-j; out_=1-ease((9-r)/7) if r<9 else 1
    a=ease((q-5)/11)*out_; b=ease((q-12)/11)*out_; j=q
    im=im*(1-S[...,None]*.42*a); sh=cv2.GaussianBlur(A,(0,0),10)*a*.45; im*=(1-sh[...,None]); A2=shift(A,(1-ease((j-5)/11))*34)*a; B2=shift(B,(1-ease((j-12)/11))*24)*b
    lum=im.mean(2,keepdims=True)/255; g=G[(i*7)%9]; g=np.roll(g,((i*131)%H,(i*57)%W),(0,1)); im=im+g[...,None]*(5.2*(1-.5*lum))
    im=im*(1-A2[...,None])+A2[...,None]*np.array([246,250,252],'f'); im=im*(1-B2[...,None])+B2[...,None]*np.array([150,226,244],'f')
    if K0 in GD:
        im=guides(im,K0,J0,min(1,max(0,(J0-3)/8))*out_); y0=290; im=paste(im,BD[K0],W-84-116,y0+14,b)
    if K0==3 and INFO.get('extra'):
        im[H//2-5:H//2+5]=im[H//2-5:H//2+5]*.0+248
        for q in(0,1): im=paste(im,CH[q],84,H//2*(q+1)-150-(0 if q==0 else 150),ease((J0-16-q*10)/10)*out_)
    return np.clip(im,0,255).astype('uint8')
if only:
    for i in only: cv2.imwrite(f'{out}_{i}.jpg',frame(i),[1,92])
else:
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i',(sys.argv[5] if len(sys.argv)>5 else f'audio_{EP}.wav'),'-c:v','libx264','-preset','medium','-b:v','9M','-maxrate','13M','-bufsize','20M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for i in range(720): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); print('exit',p.wait())
