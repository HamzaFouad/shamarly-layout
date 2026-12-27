"""joints where a letter bowl runs up into the alef of the next word: height of the joined stroke and where it is thin. alefs.py"""
import sys,json;from base import *;import owner as OW
from multiprocessing import Pool
def one(p):
    OW.load_marks();W,K,L,_,_=OW.owner(p);ki={k:i+1 for i,k in enumerate(K)};free=[];j=[];st=OW.BD[p][0]
    lt=lambda i:''.join(c for c in TX[i] if c in LET or c=='ا') if i[-1] not in 'ER' else ''
    for k,s in st.items():
        if 6<=s[2]<=16 and 48<=s[3]<=85 and s[4]>.35*s[2]*s[3] and (L==k).any():free.append((s[3],s[2]))
    for (n,u),a in ki.items():
        b=ki.get((n,u+1))
        if not b or u<0 or LAY.get((p,n),[0])[0]!='text':continue
        t,v=lt(LAY[(p,n)][2][u]),lt(LAY[(p,n)][2][u+1])
        if not t or t[-1] not in OW.RIM or LAY[(p,n)][2][u+1][-1] in 'ER' or TX[LAY[(p,n)][2][u+1]][0] not in 'اٱأإآ':continue
        q=((W[1:]==a)&(W[:-1]==b)).astype(np.uint8);c,l,s,_=cv2.connectedComponentsWithStats(q,connectivity=8)
        for z in range(1,c):
            i,e,y=int(s[z][0]),int(s[z][0]+s[z][2]-1),int(s[z][1])
            if e-i>9:continue
            y0=y;ws=[]
            while y>0:
                A=W[y]==b
                if not A[i:e+1].any():break
                g=np.nonzero(A[i:e+1])[0];i2,e2=i+g[0],i+g[-1]
                while A[i2-1]:i2-=1
                while A[e2+1]:e2+=1
                if e2-i2>16:break
                ws.append(int(e2-i2+1));i,e=int(i2),int(e2);y-=1
            j.append((p,n,u,int(s[z][0]),y0,ws))
    return free,j
if __name__=='__main__':
    with Pool(5) as P:R=P.map(one,range(1,522),4)
    F=np.array([f for r in R for f in r[0]]);J=[x for r in R for x in r[1]];print(len(F),np.percentile(F[:,0],[5,25,50,75,95]));json.dump(J,open('alefs.json','w'))
    H=[len(x[5]) for x in J];print(len(J),np.percentile(H,[5,25,50,75,95]))
    for x in J[::25]:print(x[:5],len(x[5]),''.join('%x'%min(15,w) for w in x[5]))
