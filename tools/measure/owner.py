"""every inked point of a page to its word"""
from base import *
MK=None
def load_marks():
    global MK
    if MK is None:MK=pickle.load(open(H+'marks.pkl','rb'))
    return MK
from pieces import centres
BD=pickle.load(open(H+'body.pkl','rb'))
FX=None;DG=[]
BAS=json.load(open(H+'basfix.json'))      # signs and letters of a basmala that had no owner, or were given to the line below
def fixes(p):
    global FX
    if FX is None:
        FX=json.load(open(H+'fix.json')) if os.path.exists(H+'fix.json') else {}
        for q,v in (json.load(open(H+'fixpt.json')) if os.path.exists(H+'fixpt.json') else {}).items():FX.setdefault(q,{}).update({i:(w if w[1] is not None else None) for i,w in v.items()})
        for q,v in (json.load(open(H+'auto.json')) if os.path.exists(H+'auto.json') else {}).items():
            for i,w in v.items():FX.setdefault(q,{}).setdefault(i,w)
        for q,v in (json.load(open(H+'dotown.json')) if os.path.exists(H+'dotown.json') else {}).items():FX.setdefault(q,{}).update(v)     # signs cut off by dotcut.py
    return {int(i):tuple(v) if v else None for i,v in {**FX.get(str(p),{}),**BAS.get(str(p),{})}.items()}
def seamfix(p,W,K):
    """two kinds of joints that the cuts set a little off: an alef that runs up into the stroke of the next kaf (the alef goes up to the stroke),
    and the long flat tail of the next fi/li/kaf (it goes on to the standing stroke of the letter before)"""
    ki={k:a+1 for a,k in enumerate(K)};W=W.copy()
    def run(A,i,j):      # the inked run round i..j in a line of points
        while i>0 and A[i-1]:i-=1
        while j<len(A)-1 and A[j+1]:j+=1
        return i,j
    for (n,u),a in list(ki.items()):
        b=ki.get((n,u+1))
        if b is None or u<0 or (p,n) not in LAY or LAY[(p,n)][0]!='text':continue
        ids=LAY[(p,n)][2]
        if ids[u][-1] in 'ER' or ids[u+1][-1] in 'ER':continue
        t=''.join(c for c in TX[ids[u]] if c in LET or c=='ا');v=''.join(c for c in TX[ids[u+1]] if c in LET or c=='ا')
        if not t or not v:continue
        if v[0]=='ك' and t[-1]=='ا' and (p,n,u) not in((470,4,7),(470,4,6)):      # looked at: there the alef does not go on
            ys,xs=np.nonzero((W[1:]==a)&(W[:-1]==b))      # below the alef, above the kaf
            if len(ys)==0:continue
            y=int(np.median(ys));x=xs[abs(ys-y)<6];i,j=int(x.min()),int(x.max());y=int(ys[abs(ys-y)<6].min())
            if j-i>13:continue
            todo=[];e=np.nonzero(W[min(y+7,len(W)-1),max(0,i-6):j+8]==a)[0];foot=(max(0,i-6)+int(e[0]),max(0,i-6)+int(e[-1])) if len(e) and e[-1]-e[0]<=12 else None      # the alef a little below
            for _ in range(40):
                A=W[y]==b
                if not A[i:j+1].any():break
                q=np.nonzero(A[i:j+1])[0];i2,j2=run(A,i+q[0],i+q[-1])
                if j2-i2>13:break
                todo.append((y,i2,j2));i,j=i2,j2;y-=1
            r=[e[2] for e in todo];q=[e[1] for e in todo];m=next((k for k in range(1,len(r)) if r[k]>min(r[:k])+2 or q[k]<min(q[:k])-3),None)      # an alef leans to the left going up: where its right edge runs to the right the arm of the kaf begins
            if foot and todo and (q[0]<foot[0]-5 or r[0]>foot[1]+5):m=0
            for e,i,j in todo[:m]:W[e,i:j+1]=a
            todo=todo[:m]
            if todo:
                sl=np.s_[max(0,todo[-1][0]-6):todo[0][0]+8,max(0,min(e[1] for e in todo)-8):max(e[2] for e in todo)+9];w=W[sl];c,l,s,_=cv2.connectedComponentsWithStats((w==b).astype(np.uint8),connectivity=4)
                for f in range(1,c):      # specks left beside the alef
                    if s[f][4]<=14 and s[f][0]>0 and s[f][1]>0 and s[f][0]+s[f][2]<w.shape[1] and s[f][1]+s[f][3]<w.shape[0]:w[l==f]=a
        elif v in('في','فى','لي','لى') :
            ys,xs=np.nonzero((W[:,1:]==a)&(W[:,:-1]==b))      # the tail left, the letter before right
            if len(ys)==0:continue
            m=int(np.median(xs));q=abs(xs-m)<6;i,j=int(ys[q].min()),int(ys[q].max());x=int(xs[q].max())+1
            if j-i>13:continue
            todo=[];ok=False
            for _ in range(45):
                A=W[:,x]==a
                if not A[i:j+1].any():break
                z=np.nonzero(A[i:j+1])[0];i2,j2=run(A,i+z[0],i+z[-1])
                if j2-i2>12:ok=True;break
                todo.append((x,i2,j2));i,j=i2,j2;x+=1
            if ok:
                for x,i,j in todo:W[i:j+1,x]=b
    return W
RIM='نىيلسشصضقبتثفك'
def rimfix(p,W,K):
    """the open left end of a bowl (noon, ya, lam, ba ...) that touches the next word: (up) the thin end goes with its bowl up to the
    thick letter of the next word; (in) the end of the next word's flat tail that crosses the bowl and stands inside it goes with the tail"""
    ki={k:a+1 for a,k in enumerate(K)};W0=W.copy();o=[];from scipy.ndimage import find_objects;box=find_objects(W0)
    def run(A,i,j):
        while i>0 and A[i-1]:i-=1
        while j<len(A)-1 and A[j+1]:j+=1
        return i,j
    for (n,u),a in list(ki.items()):
        b=ki.get((n,u+1))
        if b is None or u<0 or (p,n) not in LAY or LAY[(p,n)][0]!='text':continue
        ids=LAY[(p,n)][2]
        if ids[u][-1] in 'ER' or ids[u+1][-1] in 'ER':continue
        t=''.join(c for c in TX[ids[u]] if c in LET or c=='ا');v=''.join(c for c in TX[ids[u+1]] if c in LET or c=='ا')
        if not t or not v or t[-1] not in RIM:continue
        alef=TX[ids[u+1]][0] in 'اٱأإآ'
        if box[a-1] is None or box[b-1] is None:continue
        r,q=box[a-1];oy,ox=max(0,r.start-45),max(0,q.start-80);W=W0[oy:r.stop+45,ox:q.stop+45]      # a window on the page: changes go into the page
        q=((W[1:]==a)&(W[:-1]==b)).astype(np.uint8);c,l,s,_=cv2.connectedComponentsWithStats(q,connectivity=8)      # the bowl under the next word
        for z in range(1,c):
            i,j,y=int(s[z][0]),int(s[z][0]+s[z][2]-1),int(s[z][1]);todo=[];ok=False
            if s[z][3]>6 or j-i>9:continue
            for _ in range(90 if alef else 30):
                if y<0:break
                A=W[y]==b
                if not A[i:j+1].any():break
                e=np.nonzero(A[i:j+1])[0];i2,j2=run(A,i+e[0],i+e[-1])
                if j2-i2+1>9:ok=True;break
                todo.append((y,i2,j2));i,j=i2,j2;y-=1
            if alef and not ok and 0<len(todo)<=24:ok=True      # the alef does not touch: all of it is the bowl's end
            if alef and len(todo)>=35:      # an alef stands on the end of the bowl: a free alef is about 50 points long, cut at the thin place near there
                ex=len(todo)-(46 if ok else 50);ok=False
                if ex>=4:
                    f=min(range(max(1,ex-4),min(ex+5,24)),key=lambda k:(todo[k][2]-todo[k][1],abs(k-ex)),default=0);todo=todo[:f];ok=True
            if ok and todo:
                for y,i,j in todo:W[y,i:j+1]=a
                o.append((p,n,u,'up',len(todo),i+ox,y+oy));sl=np.s_[max(0,y-12):y+34,max(0,i-25):j+26];w=W[sl];c2,l2,s2,_=cv2.connectedComponentsWithStats((w==b).astype(np.uint8),connectivity=4)
                for f in range(1,c2):      # a speck of the next word left under the end
                    if s2[f][4]<=24 and s2[f][0]>0 and s2[f][1]>0 and s2[f][0]+s2[f][2]<w.shape[1] and s2[f][1]+s2[f][3]<w.shape[0] and (cv2.dilate((l2==f).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&(w==a)).any():w[l2==f]=a
        q=((W[:,1:]==a)&(W[:,:-1]==b)).astype(np.uint8);c,l,s,_=cv2.connectedComponentsWithStats(q,connectivity=8)      # the tail left of the bowl
        for z in range(1,c):
            i,j,x=int(s[z][1]),int(s[z][1]+s[z][3]-1),int(s[z][0]+s[z][2]);
            if s[z][2]>4 or not 3<=j-i<=12:continue
            if alef and i>40:      # the bowl runs from the right into the foot of the alef
                t0=max(0,i-75);w=W[t0:j+4,max(0,x-18):x];c2,l2=cv2.connectedComponents((w==b).astype(np.uint8),connectivity=8);f=set(l2[:,-1][l2[:,-1]>0].tolist())
                if len(f)==1:
                    M=l2==f.pop();m=M.sum(1);y=np.nonzero(M.any(1))[0];y1=len(m)-1
                    while y1>0 and not m[y1]:y1-=1
                    top=y1
                    while top>0 and m[top-1] and (y1-top<16 or m[top-1]<=9):top-=1
                    ex=(y1-top+1)-(46 if top>0 and m[top-1]>9 else 50)
                    if y1-top>=35 and top>0 and ex>=4:
                        f=min(range(y1-ex-4,min(y1-ex+5,y1-3)),key=lambda k:(m[k],abs(k-(y1-ex))),default=None)
                        if f is not None:M[:f+1]=False;w[M]=a;o.append((p,n,u,'foot',int(y1-f),x+ox,y1+t0+oy))
                continue
            h=j-i+1;todo=[];free=0;ok=False;x0=x
            B=W[:,x-1]==b;yy=np.nonzero(B[i:j+1])[0]
            if len(yy)==0:continue
            i,j=run(B,i+yy[0],i+yy[-1])
            if j-i>12:continue
            h=j-i+1
            for _ in range(34):
                A=W[:,x]==a;f=max(0,i-2)
                if not A[f:j+1].any():ok=free>=3;break
                e=np.nonzero(A[f:j+1])[0];i2,j2=run(A,f+e[0],f+e[0])
                if i2<i-4:break
                if j2-i2+1>h+3:
                    if free>1:break
                    j2=i2+h-1
                elif x-x0>=1:free+=1
                todo.append((x,i2,j2));i,j=i2,max(j2,i2+3);x+=1
            if ok:
                for x,i,j in todo:W[i:j+1,x]=b
                o.append((p,n,u,'in',len(todo),x+ox,i+oy))
        if o and o[-1][3]=='in' and o[-1][:3]==(p,n,u):      # a thin slice of the word left inside the tail
            X,Y=o[-1][5]-ox,o[-1][6]-oy;sl=np.s_[max(0,Y-14):Y+15,max(0,X-60):X+1];w=W[sl];c,l,s,_=cv2.connectedComponentsWithStats((w==a).astype(np.uint8),connectivity=8)
            for z in range(1,c):
                if s[z][2]<=3 and s[z][4]<=40 and s[z][0]>0 and s[z][1]>0 and s[z][1]+s[z][3]<w.shape[0]:w[l==z]=b
    RIMS[p]=o
    return W0
RIMS={}
PIX=[(444,64,71,1808,1818,(15,14),(15,15))]+[(494,)+q+((2,7),(2,6)) for q in((571,592,239,260),(574,581,235,238),(577,581,231,234))]+[(184,)+q+((15,11),(15,10)) for q in((67,180,1799,1830),(145,180,1790,1830))]\
 +[(185,)+q+((13,11),(13,10)) for q in((82,200,1569,1590),(135,150,1562,1590))]+[(425,1063,1084,1069,1076,(9,0),(9,1)),(425,1063,1069,1077,1078,(9,0),(9,1))]+[(355,)+q+((11,12),(11,11)) for q in((203,233,1317,1330),(205,210,1310,1316),(206,210,1301,1309),(228,233,1308,1316))]
PIX+=[(86,798,818,1796,1821,(15,4),(15,3)),(177,99,106,127,137,(1,12),(1,11)),(185,806,818,253,275,(2,4),(2,3)),(185,814,818,250,252,(2,4),(2,3)),(263,454,456,852,855,(7,7),(7,8)),(263,461,474,854,866,(7,8),(7,7)),
 (276,1055,1064,714,740,(6,1),(6,0)),(308,759,764,611,617,(5,4),(5,3)),(315,443,451,1084,1096,(9,6),(9,5)),(373,872,884,1427,1437,(12,4),(12,3)),(395,185,202,1807,1824,(15,11),(15,10)),(419,868,889,1074,1098,(9,4),(9,3)),
 (456,527,536,1311,1326,(11,5),(11,4)),(484,662,676,117,138,(1,5),(1,4))]      # the hook at the end of a raised ra
PIX+=[(265,609,621,547,558,None,(5,5)),(265,674,684,576,588,None,(5,4))]      # two dots, one word on
PIX+=[(319,146,154,1340,1352,None,(12,9)),(365,695,717,300,330,None,(3,4)),(340,30,41,619,651,None,(5,12))]      # a piece between two lines, None = whatever has it      # page, x0,x1,y0,y1, from word, to word: set by hand after looking
FOOT=[(312,12,7),(425,11,4),(470,13,7),(357,15,6),(417,6,9),(445,12,10),(26,15,10),(364,10,5),(377,12,0),(464,13,5),(71,11,3),(232,11,8),(328,2,6),(358,9,4),(228,13,9),(350,12,1),(395,7,6),(498,11,4)]      # word before an alef that was cut too short: its foot goes back to it (short.py)
def run_(A,i,j):
    while A[j+1]:j+=1
    while i>0 and A[i-1]:i-=1
    return i,j
def feet(p,W,K):
    for q,n,u in FOOT:
        if q!=p or (n,u) not in K or (n,u+1) not in K:continue
        a=K.index((n,u))+1;b=K.index((n,u+1))+1;c,l,st,_=cv2.connectedComponentsWithStats(((W[1:]==a)&(W[:-1]==b)).astype(np.uint8),connectivity=8)
        for k in range(1,c):
            x,y,w=int(st[k][0]),int(st[k][1]),int(st[k][2])
            if not 2<=w<=10:continue
            e=y;i,j=x,x+w-1;g=0
            while e>0:
                z=np.nonzero(W[e,max(0,i-1):j+2]==b)[0]
                if not len(z):break
                s=max(0,i-1);i,j=run_(W[e]==b,s+int(z[0]),s+int(z[-1]))
                if j-i>9:break
                e-=1;g+=1
            if not 12<=g<44:continue
            i,j=x,x+w-1;e=y+1
            for _ in range(47-g):
                z=np.nonzero(W[e,max(0,i-1):j+2]==a)[0]
                if not len(z):break
                s=max(0,i-1);i,j=run_(W[e]==a,s+int(z[0]),s+int(z[-1]))
                if j-i>9:break
                W[e,i:j+1]=b;e+=1
    return W
DOTS={69:(401,25,9,4,'4:35:17'),135:(314,23,9,6,'7:131:13'),165:(109,20,8,6,'9:103:13'),205:(339,33,9,5,'13:7:9'),120:(964,643,8,6,'6:148:7'),238:(718,395,8,5,'17:63:10')}
def smalldots(p,W,K):
    """dots too small to be an ink piece: those of the pause mark on 69, 135, 165 and 205; on 120 and 238 a dot whose meaning is not known"""
    if p in DOTS:
        x,y,w,h,i=DOTS[p];k=next((n,v[2].index(i)) for (q,n),v in LAY.items() if q==p and i in v[2]);s=np.s_[y:y+h,x:x+w];W=W.copy();W[s][(W[s]==0)&(load(p)[s]<200)]=K.index(k)+1
    return W
def byhand(p,W,K):
    W=smalldots(p,feet(p,W,K),K)
    for q,x0,x1,y0,y1,f,t in PIX:
        if q==p and (f is None or f in K) and t in K:w=W[y0:y1+1,x0:x1+1];w[(w>0) if f is None else (w==K.index(f)+1)]=K.index(t)+1
    return W
def tailfix(p,W,K,L):
    """a damma whose thin tail runs into the next letter: the thin tail goes with its ring, up to the thick stroke"""
    st=BD[p][0];W=W.copy();o=[];E7=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
    for k,s in st.items():
        x,y,w,h,ar=s[:5]
        if not(8<=w<=27 and 10<=h<=31 and 70<=ar<=250):continue
        X0,Y0=max(0,x-45),max(0,y-6);w_=W[Y0:y+h+34,X0:x+w+8];l=L[Y0:y+h+34,X0:x+w+8]==k
        a=np.bincount(w_[l]).argmax() if l.any() else 0
        if a==0 or (p,)+tuple(K[a-1]) in NOTAIL:continue
        f=np.pad(l.astype(np.uint8),1);n,_,q,_=cv2.connectedComponentsWithStats(1-f,connectivity=4)
        if n<3 or min(q[1:,4])<2:continue      # no ring
        hy=[q[i][1]+q[i][3]/2 for i in range(1,n) if q[i][4]<200]
        if not hy or min(hy)>.6*h+(y-Y0)+1:continue
        t=cv2.dilate(l.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&(w_!=a)&(w_>0);yy,xx=np.nonzero(t)
        for b in set(w_[t].tolist()):
            if K[b-1][0]!=K[a-1][0]:continue
            m=(w_==b);yb,xb=np.nonzero(t&m)
            if yb.min()<y-Y0+h*.45 or len(yb)>16:continue
            m8=m.astype(np.uint8);core=cv2.dilate(cv2.morphologyEx(m8,cv2.MORPH_OPEN,E7),np.ones((3,3),np.uint8))|cv2.dilate(cv2.morphologyEx(m8,cv2.MORPH_OPEN,np.ones((13,1),np.uint8)),np.ones((1,3),np.uint8));thin=(m&(core==0)).astype(np.uint8)
            n2,l2,s2,_=cv2.connectedComponentsWithStats(thin,connectivity=8);T=np.zeros(m.shape,bool)
            for i in set(l2[t&m].tolist())-{0}:T|=l2==i
            c=int(T.sum())
            if not 6<=c<=170 or not (np.nonzero(T)[1].mean()<xb.mean()+2 and np.nonzero(T)[0].mean()>yb.mean()-2):o.append((p,)+tuple(K[a-1])+(k,-c));continue
            w_[T]=a;o.append((p,)+tuple(K[a-1])+(k,c))
    TAILS[p]=o
    return W
TAILS={}
NOTAIL={(395,1,8),(398,7,5),(415,1,0),(482,13,5),(424,5,8),(435,1,8)}      # looked at: there it is a sign or a letter, no tail
def owner(p,ov=None):
    """W: 0 no ink, else index into K (list of (line,word)); extra notes"""
    R,O,M,INS,BOD=load_marks();L=np.load(H+f'lab/{p:03d}.npz')['L'];st=BD[p][0];own={i:(b[0],b[1]) for i,b in BOD[p].items()};weak={};note=[]
    for i,r in INS[p].items():own[i]=own[r]
    rg=[(st[i],k) for i,k in own.items() if k[1]>=0 and (p,k[0]) in LAY and LAY[(p,k[0])][0]=='text' and LAY[(p,k[0])][2][k[1]][-1]=='E' and st[i][2]>50 and st[i][3]>50]
    for i,k in list(own.items()):      # a digit belongs to its ring
        for q,r in rg:
            if r!=k and q[0]+4<=st[i][0] and st[i][0]+st[i][2]<=q[0]+q[2]-4 and q[1]+4<=st[i][1] and st[i][1]+st[i][3]<=q[1]+q[3]-4:own[i]=r;DG.append((p,k,r))
    ex=[]
    for i,j,c in R[p]:
        if j<0:
            if O[p][i][2] not in('2o','2u','3o','syo','po','ko'):note.append((O[p][i][0],O[p][i][1],'missing sign',O[p][i][2],0))
            continue
        m=M[p][j][0]
        if i>=0:own[m]=O[p][i][:2];weak[m]=c
        else:ex.append(m)
    cs=centres(p);pres=set(np.unique(L).tolist())-{0};K=sorted(set(own.values()));ki={k:a+1 for a,k in enumerate(K)};lut=np.zeros(int(L.max())+1,np.int32)
    for i,k in own.items():lut[i]=ki[k]
    ov=fixes(p) if ov is None else ov
    if ov:
        for i,k in ov.items():
            if i<len(lut):lut[i]=ki[k] if k else 0;ex=[e for e in ex if e!=i]
    W=lut[L]
    for m in ex:
        x,y,w,h,a=st[m];pad=60;ys,xs=max(0,y-pad),max(0,x-pad);sub=W[ys:y+h+pad,xs:x+w+pad];me=L[ys:y+h+pad,xs:x+w+pad]==m
        d=cv2.distanceTransform((~me).astype(np.uint8),cv2.DIST_L2,5);z=np.where(sub>0,d,1e9);j=np.unravel_index(z.argmin(),z.shape)
        if z[j]<1e8:lut[m]=sub[j];note.append(K[sub[j]-1]+('extra ink',m,int(a),round(float(z[j]),1)))
    W=lut[L]
    return byhand(p,tailfix(p,rimfix(p,seamfix(p,W,K),K),K,L),K),K,L,note,weak
COL=np.array([[255,255,255],[0,0,220],[0,150,0],[230,60,0],[0,140,255],[200,0,200],[120,120,0]],np.uint8)
def colour(p):
    W,K,L,note,weak=owner(p);im=np.full(W.shape+(3,),255,np.uint8);c=np.zeros(len(K)+1,int)
    for a,(n,u) in enumerate(K):c[a+1]=1+(u%6)
    im=COL[c[W]];im[(L>0)&(W==0)]=(170,170,170);return im,note
if __name__=='__main__':
    for p in map(int,sys.argv[1:]):
        im,note=colour(p);cv2.imwrite(H+f'c{p}.png',im);print(p,len(note),note[:30])
