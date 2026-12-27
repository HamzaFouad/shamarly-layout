"""our own row places: 15 evenly spaced rows laid on the ink of the page; and the rings, found by their shape"""
from base import *
from concurrent.futures import ProcessPoolExecutor
def rings(g,l,s):
    H_,W_=g.shape;f=1.31 if W_>1300 else 1;o=[]
    for i in range(1,len(s)):
        x,y,w,h,a=s[i]
        if not(54*f<w<72*f and 54*f<h<72*f):continue
        m=(l[y:y+h,x:x+w]==i).astype(np.uint8);cn,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
        hole=max([cv2.contourArea(c) for c,q in zip(cn,hi[0]) if q[3]>=0] or [0])
        if hole>1300*f*f:o.append((x+w/2,y+h/2,i))
    return o
def job(p):
    g,d,l,s=comps(p);H_,W_=g.shape;R=rings(g,l,s);txt=[n for n in range(1,16) if (p,n) in LAY and LAY[(p,n)][0]!='header']
    if p<=2:return p,g.shape,R,None
    big=np.zeros(H_)
    for i in range(1,len(s)):
        x,y,w,h,a=s[i]
        if a>250 and h<160 and y>3 and y+h<H_-3:big[y:y+h]+=(l[y:y+h,x:x+w]==i).sum(1)
    b=np.convolve(big,np.ones(25)/25,'same');best=None
    for pit in np.arange(117,126,.5):
        for y0 in np.arange(60,150,1.):
            ys=[y0+(n-1)*pit for n in txt]
            if ys[-1]+10>=H_:continue
            v=sum(b[int(y)] for y in ys)-sum(b[int(min(H_-1,y+pit/2))] for y in ys)
            if best is None or v>best[0]:best=(v,y0,pit)
    _,y0,pit=best;c={n:y0+(n-1)*pit for n in range(1,16)}
    bad=[];cnt=collections.Counter(min(c,key=lambda n:abs(c[n]-y)) for x,y,i in R)
    for n in txt:
        e=sum(q[-1]=='E' for q in LAY[(p,n)][2])
        if cnt[n]!=e:bad.append((n,e,cnt[n]))
    return p,g.shape,R,(y0,pit,bad,[round(y-c[min(c,key=lambda n:abs(c[n]-y))]) for x,y,i in R])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:o=list(ex.map(job,range(1,522),chunksize=8))
    pickle.dump(o,open(H+'rows.pkl','wb'));q=[x for x in o if x[3]]
    print('rings',sum(len(x[2]) for x in o),collections.Counter(round(x[3][1]*2)/2 for x in q),np.percentile([x[3][0] for x in q],[0,1,50,99,100]))
    print('bad',[(x[0],x[3][2]) for x in q if x[3][2]]);print(collections.Counter(r for x in q for r in x[3][3]))
