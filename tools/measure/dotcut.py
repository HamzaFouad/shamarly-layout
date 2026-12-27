"""a dot, damma or shadda of one word that is grown to a tail, a ring or a sign of its neighbour: cut it off and give it to its own word.
Runs after 'signcut.py apply' and before the second marks.py. The list was found with miss2.py and looked at. dotcut.py show OUT | apply"""
from split import *
from PIL import Image,ImageDraw
DOT='94.6.1 279.15.4 292.13.2 295.14.4 319.12.7 366.15.8 424.3.6 447.15.1 502.3.3 20.12.2 48.12.2 59.13.1 60.3.5 73.15.4 76.6.9 90.11.3 95.5.6 99.9.12 113.10.12 221.10.9 227.15.2 242.2.7 262.2.4 263.7.8 270.9.5 280.9.4 287.15.1 294.4.8 299.11.5 332.12.2 401.4.6 425.14.11'.split()
RING='360.3.5 366.7.4 383.2.9 464.8.8 465.11.11 37.3.11 40.9.3 342.1.5 358.3.10 364.8.9 366.3.7 366.8.7 441.11.1'.split()
NECK='317.10.9 326.3.6 424.5.9 74.1.8 47.2.7 327.7.5 501.14.2 491.14.10 435.1.8 346.15.10'.split()
# rectangles read off large pictures: word that gets the ink, page, piece, [x0,x1,y0,y1 inclusive]...
BOX=[('95.3.2',224,[957,969,313,327]),('211.15.9',1167,[63,77,1789,1807]),('224.4.9',316,[240,251,478,494]),('316.14.1',1067,[1030,1057,1605,1621]),
('374.7.10',485,[96,108,787,838],[96,112,839,853]),('395.1.9',6,[288,308,65,83]),('398.7.6',497,[548,569,779,797]),('420.13.7',1026,[605,625,1496,1515]),
('444.6.8',1228,[223,243,654,674]),('455.15.10',1225,[317,345,1725,1743]),('460.8.10',693,[144,165,886,905]),('502.6.7',407,[564,584,649,666],[585,585,649,659]),
('267.15.9',910,[158,175,1748,1763]),('386.13.3',1100,[863,879,1517,1536]),('326.6.3',403,[852,877,655,679],[878,882,655,667],[883,887,655,664]),
('317.7.6',1236,[521,539,826,846]),('312.3.9',192,[380,397,345,358],[398,411,336,353]),('397.13.12',960,[182,204,1485,1499]),('459.8.2',639,[960,982,930,953]),('348.10.11',1058,[88,101,1129,1152])]
AT=json.load(open(H+'dotcut.json'))      # where the sign should stand: {word: [x,y]}
def cut(kind,m,x,y,one=False):
    """m: mask of the piece, x,y: the place in it -> mask of the sign, or None"""
    h,w=m.shape
    if kind=='dot':
        o=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)));n,l,s,c=cv2.connectedComponentsWithStats(o,connectivity=8);B=np.zeros(m.shape,bool)
        for i in range(1,n):
            if s[i][4]>=30 and c[i][0]<27 and abs(c[i][0]-x)<34 and abs(c[i][1]-y)<30:B|=l==i
        if B.any() and one:i=min((i for i in range(1,n) if B[l==i].any()),key=lambda i:c[i][0]);B=l==i
        return cv2.dilate(B.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&m if B.any() else None
    if kind=='ring':
        f=np.pad(m.astype(np.uint8),1);cn,_=cv2.findContours(f,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);hole=max(cn[1:] if len(cn)>1 else cn,key=lambda c:cv2.contourArea(c) if cv2.contourArea(c)<.8*h*w else 0);
        yy,xx=np.nonzero(m);cx=xx.min()+(yy.max()-yy.min())/2;b=cv2.boundingRect(hole);cx=b[0]+b[2]/2-1;cy=b[1]+b[3]/2-1
        r=np.hypot(xx-cx,yy-cy);R=r[xx<cx].max()+1.5;B=np.zeros(m.shape,bool);q=r>R;B[yy[q],xx[q]]=1;n,l,s,_=cv2.connectedComponentsWithStats(B.astype(np.uint8),connectivity=8);return np.isin(l,[i for i in range(1,n) if s[i][4]>=40]) if n>1 else None
    best=None
    for d,A,B in necks(m,14):
        for Z in(A,B):
            yy,xx=np.nonzero(Z)
            if len(yy)<40:continue
            v=d+np.hypot(xx.mean()-x,yy.mean()-y)
            if best is None or v<best[0]:best=(v,Z)
    return best and best[1]
def job(p,BD):
    st=dict(BD[p][0]);L=np.load(H+f'lab/{p:03d}.npz')['L'].astype(np.int32);nx=max(max(st),int(L.max()))+1;own={};o=[]
    for kind,V in(('dot',DOT),('ring',RING),('neck',NECK)):
        for a in V:
            q,n,u=map(int,a.split('.'))
            if q!=p:continue
            X,Y=AT[a];ry,rx=(24,34) if kind!='ring' else (30,45);w=L[max(0,Y-ry):Y+ry,max(0,X-rx):X+rx];best=None
            for k in np.unique(w[w>0]).tolist():
                if k not in st:continue
                x,y,b,h,ar=st[k][:5];m=L[y:y+h,x:x+b]==k;own_=BD[p][1].get(k)
                if own_ is not None and tuple(own_[:2])==(n,u):continue
                if kind=='ring' and not(b>55 and h>55) or kind=='dot' and ar<150:continue
                B=cut(kind,m,X-x,Y-y,a in('366.15.8',))
                if B is None or not 40<=B.sum()<=420 or B.sum()>.75*m.sum():continue
                yy,xx=np.nonzero(B);v=np.hypot(xx.mean()+x-X,yy.mean()+y-Y)
                if best is None or v<best[0]:best=(v,k,m,B)
            if best is None:o.append((a,None));continue
            v,k,m,B=best;x,y=st[k][:2];im=np.full(m.shape+(3,),255,np.uint8);im[m]=(90,90,90);im[B]=(230,0,0);o.append((a,im))
            L[y:y+m.shape[0],x:x+m.shape[1]][B]=nx;own[nx]=[n,u]
            for i,z in((nx,B),(k,m&~B)):yy,xx=np.nonzero(z);st[i]=(int(x+xx.min()),int(y+yy.min()),int(np.ptp(xx)+1),int(np.ptp(yy)+1),int(len(xx)))
            nx+=1
    for a,k,*V in BOX:
        q,n,u=map(int,a.split('.'))
        if q!=p:continue
        z=np.zeros(L.shape,bool)
        for x0,x1,y0,y1 in V:z[y0:y1+1,x0:x1+1]=1
        k=k or int(np.bincount(L[z&(L>0)]).argmax()) if (z&(L>0)).any() else k      # 0: the piece that lies there
        z&=L==k
        if z.sum()<20:o.append((a,None));continue
        x,y,b,h=st[k][:4];m=L[y:y+h,x:x+b]==k;im=np.full(m.shape+(3,),255,np.uint8);im[m]=(90,90,90);im[z[y:y+h,x:x+b]]=(230,0,0);o.append((a,im));L[z]=nx;own[nx]=[n,u]
        for i in(nx,k):yy,xx=np.nonzero(L==i);st[i]=(int(xx.min()),int(yy.min()),int(np.ptp(xx)+1),int(np.ptp(yy)+1),int(len(xx)))
        nx+=1
    return st,L,own,o
if __name__=='__main__':
    BD=pickle.load(open(H+'body.pkl','rb'));O={};T=[]
    for p in sorted({int(a.split('.')[0]) for a in DOT+RING+NECK+[b[0] for b in BOX]}):
        st,L,own,o=job(p,BD);T+=o;O[p]=own
        if sys.argv[1]=='apply':np.savez_compressed(H+f'lab/{p:03d}.npz',L=L.astype(np.uint16));BD[p]=(st,)+tuple(BD[p][1:])
    print(len(T),'cuts, not found:',[a for a,i in T if i is None])
    if sys.argv[1]=='apply':pickle.dump(BD,open(H+'body.pkl','wb'));json.dump(O,open(H+'dotown.json','w'))
    else:
        im=Image.new('RGB',(9*165,6*165),'white');d=ImageDraw.Draw(im)
        for i,(a,z) in enumerate(T):
            x,y=i%9*165,i//9*165;d.text((x+2,y),a,fill=(0,0,200))
            if z is not None:z=Image.fromarray(z);f=min(2,160/z.width,148/z.height);im.paste(z.resize((max(1,int(z.width*f)),max(1,int(z.height*f)))),(x+2,y+13))
        im.save(sys.argv[2])
