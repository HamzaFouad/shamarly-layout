"""of the signs without a piece (miss.py): those where ink of a neighbour or a ring stands at the place: dots; rings; two signs grown together. Tiles in MS*.png"""
from miss import *
import owner as OW
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
SKIP={'hz','zo','ws','hb','kk'};DT={'1a','1b','2a','2b','3a'}
by=collections.defaultdict(list)
for x in c:
    if x[3][0]!='p' and x[3]!='kk':by[x[0]].append(x)
med=collections.defaultdict(list)
for p in R:
    for i,j,x in R[p]:
        if i>=0 and j>=0:med[O[p][i][2]].append(M[p][j][3])
med={k:np.median(v) for k,v in med.items()}
def st_(p,k):return OW.BD[p][0][k][4]
def job(p):
    W,K,L,_,_=OW.owner(p);o=[];sg={M[p][j][0]:(O[p][i],x,M[p][j][3]) for i,j,x in R[p] if i>=0 and j>=0};bod=BOD[p]
    for x in by[p]:
        _,n,u,t,X,Y,un=x;y0,y1,x0,x1=max(0,Y-20),Y+21,max(0,X-28),X+29;w=W[y0:y1,x0:x1];l=L[y0:y1,x0:x1];why=None
        if not w.size:continue
        for k in np.unique(l[l>0]).tolist():
            m=l==k;kk=np.bincount(w[m]).argmax()
            if kk==0:continue
            own=K[kk-1]
            if own==(n,u) or m.sum()<25:continue
            ln=LAY[(p,own[0])] if (p,own[0]) in LAY else None
            ring=ln and ln[0]=='text' and 0<=own[1]<len(ln[2]) and ln[2][own[1]][-1] in 'ER'
            if t in SKIP:
                yy,xx=np.nonzero(m)
                if np.hypot(xx-(X-x0),yy-(Y-y0)).min()>12:continue
                if k in sg and k not in bod and (sg[k][1]>2.5 or sg[k][2]>1.4*med[sg[k][0][2]]):why='hz'
                elif k in bod and t in('hb','ws') and own[0]==n and abs(own[1]-u)==1 and not ring:why='hzb'
            elif ring:why='ring'
            elif k in sg and k not in bod:
                a=sg[k]
                if a[1]>4 or a[2]>1.45*med[a[0][2]]:why='sign'
            elif t in DT and own[0]==n and abs(own[1]-u)==1:why='dot'
            elif k in bod and own[0]==n and abs(own[1]-u)==1 and (l==k).sum()>.6*st_(p,k) and st_(p,k)<750:why='body'
            if why:break
        if t in DT and not why:why='dot?'
        if why:
            Y0,X0=max(0,Y-75),max(0,X-95);w=W[Y0:Y0+150,X0:X0+190];k0=K.index((n,u))+1 if (n,u) in K else -1
            z=np.full(w.shape+(3,),255,np.uint8);z[w>0]=(150,190,235);z[w==k0]=(0,0,0)
            for d,cc in((-1,(230,120,0)),(1,(0,160,60))):
                if (n,u+d) in K:z[w==K.index((n,u+d))+1]=cc
            im=Image.fromarray(z);ImageDraw.Draw(im).ellipse((X-X0-17,Y-Y0-14,X-X0+17,Y-Y0+14),outline=(230,0,0));o.append((why,x,im))
    return o
if __name__=='__main__':
    OW.load_marks() if hasattr(OW,'load_marks') else 0
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:o=[a for r in ex.map(job,range(1,522),chunksize=6) for a in r]
    print(len(o),collections.Counter(a[0] for a in o));o.sort(key=lambda a:(a[0],a[1][3]));json.dump([[a[0],*a[1]] for a in o],open(H+'miss2.json','w'))
    cs,rs=10,11;per=cs*rs
    for s in range(0,len(o),per):
        im=Image.new('RGB',(cs*152,rs*134),'white');d=ImageDraw.Draw(im)
        for a,(w,x,t) in enumerate(o[s:s+per]):X,Y=a%cs*152,a//cs*134;im.paste(t.resize((int(t.width*.79),int(t.height*.79))),(X+1,Y+13));d.text((X+2,Y+1),f'{s+a} {x[0]}.{x[1]}.{x[2]} {x[3]}'+('u' if x[6] else ''),fill=(0,0,200));d.rectangle((X,Y,X+151,Y+133),outline=(200,200,200))
        im.save(H+f'MS{s//per}.png')
