"""signs the text wants where the word itself has no ink at the place, but a neighbour has: noown.py -> noown.json (same form as miss2.json)"""
from miss import *
import owner as OW
from concurrent.futures import ProcessPoolExecutor
by=collections.defaultdict(list)
for x in c:
    if x[3]!='kk' and x[3]!='zo' and x[3]!='mm':by[x[0]].append(x)
yy,xx=np.mgrid[-24:25,-24:25];rr=np.hypot(xx,yy)
def job(p):
    W,K,L,_,_=OW.owner(p);o=[];Wp=np.pad(W,24)
    for x in by[p]:
        _,n,u,t,X,Y,un=x
        if (n,u) not in K or not(0<=X<W.shape[1] and 0<=Y<W.shape[0]):continue
        w=Wp[Y:Y+49,X:X+49];k=K.index((n,u))+1;own=((w==k)&(rr<11)).sum();nb=[K.index((n,v))+1 for v in(u-1,u+1) if (n,v) in K];oth=(np.isin(w,nb)&(rr<17)).sum()
        if own<35 and oth>45:o.append(('own%d'%own,)+tuple(x))
    return o
if __name__=='__main__':
    OW.load_marks()
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:o=[a for r in ex.map(job,range(1,522),chunksize=6) for a in r]
    print(len(o),collections.Counter(a[4] for a in o));json.dump(o,open(H+'noown.json','w'))
