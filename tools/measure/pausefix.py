from borders import *
from pieces import centres
from scipy import ndimage
OW.load_marks();no=json.load(open(H+'pausecheck.json'))[0];A=json.load(open(H+'auto.json'))
for p,n,u,k,x in sorted(no):
    W,K,L,_,_=OW.owner(p,OW.fixes(p));cy=centres(p)[n];sl=ndimage.find_objects(L.astype(int));o=[]
    for i,s in enumerate(sl,1):
        if s is None:continue
        y0,y1,x0,x1=s[0].start,s[0].stop,s[1].start,s[1].stop
        if y1-y0>45 or x1-x0>62 or not -108<(y0+y1)/2-cy<-36 or abs((x0+x1)/2-x)>70:continue
        w=W[s][L[s]==i];w=w[w>0];o.append((i,x0,x1,y0,y1,K[np.bincount(w).argmax()-1] if len(w) else None))
    sg=[z for z in o if z[2]-z[1]>=30 and 15<=z[4]-z[3]<=32 and (z[5] is None or z[5][0]==n-1 or z[5]!=(n,u)) and (z[5] is None or z[5][0]!=n or z[4]-z[3]>=20)]
    sg=sorted(sg,key=lambda z:abs((z[1]+z[2])/2-x)+(abs((z[3]+z[4])/2-cy+72)))[:1]
    if sg:
        g=sg[0];al=[z for z in o if z[1]>=g[1]-3 and z[2]<=g[2]+3 and z[3]>=g[3]-6 and z[4]<=g[4]+4 and z[5]!=(n,u)]
        for z in al:A.setdefault(str(p),{})[str(z[0])]=[n,u]
        print(p,n,u,[(z[0],z[2]-z[1],z[4]-z[3],z[5]) for z in al])
    else:print(p,n,u,'none')
json.dump(A,open(H+'auto.json','w'))
