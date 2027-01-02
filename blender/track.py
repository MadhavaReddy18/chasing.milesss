# body tracking straight from the pose model: video -> 33 body points per frame (picture + 3D in metres)
import sys,cv2,numpy as np
from ai_edge_litert.interpreter import Interpreter
I=Interpreter('/home/claude/work/pose/pose_landmarks_detector.tflite',num_threads=2); I.allocate_tensors(); inp=I.get_input_details()[0]['index']; O=I.get_output_details(); SZ=I.get_input_details()[0]['shape'][1]
def run(im,roi):
    cx,cy,s,a=roi; c,n=np.cos(a),np.sin(a); M=np.array([[s/SZ*c,-s/SZ*n,cx-s/2*c+s/2*n],[s/SZ*n,s/SZ*c,cy-s/2*n-s/2*c]]); x=cv2.warpAffine(im,M,(SZ,SZ),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    I.set_tensor(inp,(cv2.cvtColor(x,cv2.COLOR_BGR2RGB).astype('f')/255)[None]); I.invoke(); R={tuple(o['shape']):I.get_tensor(o['index']) for o in O}
    l=R[(1,195)].reshape(39,5); w=R[(1,117)].reshape(39,3); sc=float(R[(1,1)][0,0]); p=np.c_[l[:,:2]@M[:,:2].T+M[:,2],1/(1+np.exp(-l[:,3]))]
    Rz=np.array([[c,-n,0],[n,c,0],[0,0,1]]); return p[:33],(w@Rz.T)[:33],sc,p[33:35,:2]
def nxt(aux): 
    d=aux[1]-aux[0]; s=2*np.hypot(*d)*1.25; return aux[0][0],aux[0][1],s,np.arctan2(d[0],-d[1])
c=cv2.VideoCapture(sys.argv[1]); fps=c.get(5); a,b=(int(x) for x in sys.argv[2].split('-')) if len(sys.argv)>2 else (0,10**9); c.set(1,a); n=a; P=[];W=[];F=[];roi=None
while n<=b:
    ok,im=c.read()
    if not ok: break
    h,w=im.shape[:2]
    if roi is None:      # look for the person: try windows over the picture
        best=(0,None)
        for s in (max(h,w),max(h,w)*.7,max(h,w)*.5):
            for cx in np.linspace(w*.15,w*.85,5):
                for cy in np.linspace(h*.3,h*.7,4):
                    r=run(im,(cx,cy,s,0)); q=r[2]*r[0][11:33,2].mean(); best=max(best,(q,(cx,cy,s,0)),key=lambda z:z[0])
        if best[0]<.4: n+=1; continue
        roi=best[1]
        for _ in range(3): roi=nxt(run(im,roi)[3])
    p,wd,sc,aux=run(im,roi)
    if sc<.5: roi=None
    else: P.append(p); W.append(wd); F.append((n,im)); roi=nxt(aux)
    n+=1
print('frames',n-a,'found',len(P),'fps',fps); np.savez('out.npz',P=np.array(P),W=np.array(W),n=[f[0] for f in F],fps=fps)
E=[(11,13),(13,15),(12,14),(14,16),(11,12),(23,24),(11,23),(12,24),(23,25),(25,27),(24,26),(26,28),(27,31),(28,32),(27,29),(28,30),(29,31),(30,32)]; T=[]
for q in np.linspace(0,len(P)-1,8).astype(int) if P else []:
    im=F[q][1].copy()
    for i,j in E: cv2.line(im,tuple(int(v) for v in P[q][i,:2]),tuple(int(v) for v in P[q][j,:2]),(0,0,255) if i%2 else (255,120,0),8,cv2.LINE_AA)
    T.append(cv2.resize(im,(int(480*im.shape[1]/im.shape[0]),480)))
if T: cv2.imwrite('track.jpg',np.hstack(T))
