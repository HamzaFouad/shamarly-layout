"""cut the ink of every page into pieces; give each piece its row; make the patches used to know the letters"""
from base import *
from concurrent.futures import ProcessPoolExecutor
RW={x[0]:x for x in pickle.load(open(H+'rows.pkl','rb'))}
S12=1/1.29
ROWS12={1:{3:742,4:877,5:996,6:1120,7:1247,8:1378,9:1510},2:{3:755,4:870,5:1004,6:1128,7:1258,8:1392,9:1524}}
OFF=-12   # rings stand about 12 px above the fitted row: the row's middle
def page(p):
    g=load(p)
    if p<=2:g=cv2.resize(g,None,fx=S12,fy=S12,interpolation=cv2.INTER_AREA)
    d=(g<(150 if p>2 else 110)).astype(np.uint8);k,l,s,c=cv2.connectedComponentsWithStats(d,connectivity=8);return g,d,l,s,c
def centres(p):
    if p<=2:return {n:y*S12 for n,y in ROWS12[p].items()}
    y0,pit=RW[p][3][:2];return {n:y0+(n-1)*pit for n in range(1,16) if (p,n) in LAY and LAY[(p,n)][0]!='header'}
PH,PW,CE=140,56,7
def patch(d,l,i,s,cy):
    """right end and left end of a piece, in a frame fixed to the row; channel 0 its own ink, 1 all other ink"""
    x,y,w,h=s[i][:4];o=[];y0=int(round(cy))-75
    for a in (x+w-PW+6,x-6):
        z=np.zeros((2,PH,PW),np.float32);ys,ye=max(0,y0),min(d.shape[0],y0+PH);xs,xe=max(0,a),min(d.shape[1],a+PW)
        m=l[ys:ye,xs:xe]==i;z[0,ys-y0:ye-y0,xs-a:xe-a]=m;z[1,ys-y0:ye-y0,xs-a:xe-a]=(d[ys:ye,xs:xe]>0)&~m
        z=cv2.resize(z.transpose(1,2,0),(PW//CE*2,PH//CE*2),interpolation=cv2.INTER_AREA);o.append(cv2.GaussianBlur(z,(0,0),.7).astype(np.float16).ravel())
    return o
def job(p):
    g,d,l,s,c=page(p);cs=centres(p);ks=sorted(cs);cy=np.array([cs[k] for k in ks]);W_=g.shape[1];Hh=g.shape[0];o=[];rg={i for *_,i in RW[p][2]} if p>2 else set()
    for i in range(1,len(s)):
        x,y,w,h,a=map(int,s[i])
        if a<(85 if h<36 else 85) or (p>2 and (y<=2 or y+h>=Hh-2 or x<=0 or x+w>=W_) and (h<4 or w<4 or h>170 or w>600)):continue
        if p<=2 and (h>75 or a<130 or x<250*1 or x+w>960):continue
        m=y+h/2;n=ks[int(np.abs(cy-m).argmin())]
        if abs(m-cs[n])>80:continue
        body=h>=36 or a>=300 or (a>=140 and w>=14 and h>=18 and -22<m-cs[n]<45) or (a>=85 and w>=11 and h>=16 and 0<m-cs[n]<45);z=patch(d,l,i,s,cs[n]) if body else None
        o.append((n,i,x,y,w,h,a,round(m-cs[n],1),i in rg or (p<=2 and 54<w<72 and 54<h<72),z))
    A=[q[-1] for q in o if q[-1] is not None];return p,[q[:-1]+(q[-1] is not None,) for q in o],np.array(A,np.float16)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:R_=list(ex.map(job,range(1,522),chunksize=8))
    pickle.dump({p:o for p,o,A in R_},open(H+'pieces.pkl','wb'));A=np.concatenate([A for *_,A in R_]);np.save(H+'patch.npy',A);print(sum(len(o) for _,o,_ in R_),A.shape,A.nbytes>>20,'MB')
