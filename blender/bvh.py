import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float) # y-up -> z-up  (x,y,z)->(x,-z,y)
def parse(f):
    L=open(f,errors='ignore').read().split('\n'); J=[];st=[];i=0;end=False
    while True:
        s=L[i].split(); i+=1
        if not s: continue
        if s[0] in('ROOT','JOINT'): J.append(dict(n=s[1],p=st[-1] if st else -1,o=None,c=0)); st.append(len(J)-1); end=False
        elif s[0]=='End': end=True; st.append(-9)
        elif s[0]=='OFFSET':
            if st[-1]==-9: J[st[-2]]['e']=np.array(s[1:4],float)
            else: J[st[-1]]['o']=np.array(s[1:4],float)
        elif s[0]=='CHANNELS': J[st[-1]]['c']=int(s[1])
        elif s[0]=='}': st.pop()
        elif s[0]=='MOTION': break
    n=int(L[i].split()[1]); D=np.array([list(map(float,l.split())) for l in L[i+2:i+2+n]])
    return J,D
def fk(J,D):
    n=len(D); pos=np.zeros((n,len(J),3)); rot=np.zeros((n,len(J),3,3)); k=0
    for a,j in enumerate(J):
        if j['c']==6: t=D[:,k:k+3]; k+=3
        else: t=None
        r=R.from_euler('ZYX',D[:,k:k+3],degrees=True).as_matrix(); k+=3
        if j['p']<0: pos[:,a]=t; rot[:,a]=r
        else:
            p=j['p']; rot[:,a]=rot[:,p]@r; pos[:,a]=pos[:,p]+np.einsum('nij,j->ni',rot[:,p],j['o'])
    return pos@C.T, C@rot@C.T
if __name__=='__main__':
    import glob
    for f in sorted(glob.glob('/home/claude/dl/*.bvh')):
        J,D=parse(f); D=D[1:]; P,Q=fk(J,D); N=[j['n'] for j in J]
        s=.0582; h=P[:,0]*s; v=np.linalg.norm((h[-1]-h[0])[:2])/((len(h)-1)/120)
        X=np.concatenate([(P[:,N.index(b)]-P[:,0]) for b in ('LeftFoot','RightFoot','LeftLeg','RightLeg','LeftHand','RightHand')],1)*s
        V=np.gradient(X,axis=0)*8
        F=np.concatenate([X,V],1); best=[]
        for T in range(60,min(150,len(F)-4)):
            d=np.linalg.norm(F[T:]-F[:-T],axis=1); a=d.argmin(); best.append((d[a],a,T))
        b=min(best); print(f[-9:],len(D),'speed %.2f'%v,'cycle err %.3f start %d T %d'%b,'lean', (h[-1]-h[0]).round(2))
