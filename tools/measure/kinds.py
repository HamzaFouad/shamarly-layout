"""search the whole list for the kinds of fault the readers found: kinds.py -> kinds.json"""
from borders import *
from scipy import ndimage
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
from pieces import centres
def job(p):
    W,K,L,_,_=OW.owner(p,OW.fixes(p));ids=np.unique(L);ids=ids[ids>0];o=[];info={}
    sl=ndimage.find_objects(L.astype(np.int32))
    CY=centres(p)
    for i in ids:
        s=sl[i-1];m=L[s]==i;w=W[s][m];w=w[w>0]
        if len(w)==0:continue
        c=np.bincount(w);k=K[c.argmax()-1];info[int(i)]=(k,s[1].start,s[1].stop,s[0].start,s[0].stop,int(m.sum()))
    ext={}
    for i,(k,x0,x1,y0,y1,a) in info.items():
        if a>150 and y1-y0>24:e=ext.setdefault(k,[9999,-1]);e[0]=min(e[0],x0);e[1]=max(e[1],x1)
    lt={}
    for i,(k,x0,x1,y0,y1,a) in info.items():
        if a>=230 and y1-y0>=20:lt.setdefault(k,[]).append((i,x0,x1))
    big=[(i,v) for i,v in info.items() if v[5]>=120]
    for i,(k,x0,x1,y0,y1,a) in info.items():
        if a<=220:
            for j,(k2,X0,X1,Y0,Y1,A) in big:
                if j!=i and k2!=k and A<700 and Y1-Y0<34 and X0-2<=x0 and x1<=X1+2 and Y0-3<=y0 and y1<=Y1+3 and k2[0]!=k[0]:o.append(('inside',p,k,i,k2,j))
        n,u=k
        if u>0 and 170<=a<=420 and LAY[(p,n)][0]=='text':
            pr=TX.get(LAY[(p,n)][2][u-1],'');b=''.join(c for c in pr if c in LET)
            if b[-2:] in('لا','لأ','لإ','لآ','لى') or 'لا' in b[-3:]:
                e=ext.get((n,u-1))
                if e and x0>=e[0]-34 and 22<=y1-y0<=44 and 18<=x1-x0<=44 and ext.get((n,u)) and x1>=ext[(n,u)][1]-6:o.append(('limb',p,k,i,(n,u-1),0))
        # a letter past the middle of the neighbour's letters
        if u>=0 and a>=130 and y1-y0>=19 and x1-x0<60 and n in CY and -24<(y0+y1)/2-CY[n]<30:
            for v in(-1,1):
                e=[z for z in lt.get((n,u+v),()) if z[0]!=i]
                if not e:continue
                E0=min(z[1] for z in e);E1=max(z[2] for z in e);c=(x0+x1)/2;f=(E1-c)/(E1-E0)
                if E1-E0>44 and ((v<0 and f<.4) or (v>0 and f>.6)):o.append(('past',p,k,i,(n,u+v),round(f,2)))
    return o
if __name__=='__main__':
    pass
    OW.load_marks()
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:r=[x for v in ex.map(job,range(1,522),chunksize=5) for x in v]
    print(collections.Counter(x[0] for x in r));json.dump(r,open(H+'kinds.json','w'),default=int)
