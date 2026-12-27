"""borders between words and between lines: straight where nothing is cut, else a line of a few points between the ink"""
from base import *
from scipy import ndimage as ndi
from scipy.sparse.csgraph import dijkstra
import owner as OW
INF=10**6
def tunnel(lo,hi,want=None):
    """lo<t<hi for every step: fewest points (step,t). lo,hi arrays; returns None if shut"""
    n=len(lo);
    if (lo+1>hi-1).any():
        if (lo>=hi).any():return None
    m=np.minimum(2.,np.maximum(.0,(hi-lo-1)/2.));lo=lo+m+.0;hi=hi-m
    if lo.max()<=hi.min():
        t=(max(lo.max(),want-60 if want is not None else lo.max())+hi.min())/2 if 0 else (lo.max()+hi.min())/2;return [(0,t),(n-1,t)]
    pts=[];s=0;l,h=lo[0],hi[0];k=1          # the first point may slide: start with the longest flat run
    while k<n and max(l,lo[k])<=min(h,hi[k]):l=max(l,lo[k]);h=min(h,hi[k]);k+=1
    t=(l+h)/2;pts=[(0,t),(k-1,t)]
    while pts[-1][0]<n-1:
        s,t=pts[-1];a,b=-INF,INF;k=s+1;best=None
        while k<n:
            a2=max(a,(lo[k]-t)/(k-s));b2=min(b,(hi[k]-t)/(k-s))
            if a2>b2:break
            a,b=a2,b2;k+=1
        c=0. if a<=0<=b else (a+b)/2;e=k-1
        if e==s:e=s+1;y=min(max(t,lo[e]),hi[e]);pts.append((e,(y+min(max(t,lo[e]),hi[e]))/2));continue
        y=t+c*(e-s);pts.append((e,min(max(y,lo[e]),hi[e])))
    return pts
def general1(A,B):
    """A must stay on the first side (right for words, top for lines). Work picture is turned so that A is on top. Returns points (x,y) in the turned picture"""
    h,w=A.shape;A=A.copy();B=B.copy();A[0,:]=True;B[-1,:]=True;B&=~A
    inkA,inkB=A.copy(),B.copy()
    def region(A,B):
        _,ix=ndi.distance_transform_edt(~(A|B),return_indices=True);return A[ix[0],ix[1]]
    for it in range(8):
        R=region(A,B);la,na=ndi.label(R);lb,nb=ndi.label(~R);bad=[(0,la,i) for i in range(1,na+1) if i!=la[0,0] and (inkA&(la==i)).any()]+[(1,lb,i) for i in range(1,nb+1) if i!=lb[-1,0] and (inkB&(lb==i)).any()]
        if not bad:break
        for side,l,i in bad:
            foe=inkB if side==0 else inkA;foe2=B if side==0 else A;main=l==(l[0,0] if side==0 else l[-1,0]);c=np.where(foe,300.,np.where(foe2,40.,1.))
            from heapq import heappush,heappop
            src=np.argwhere(l==i);D=np.full((h,w),1e9);pr={};q=[]
            for y,x in src:D[y,x]=0;q.append((0.,int(y),int(x)))
            end=None
            while q:
                d,y,x=heappop(q)
                if d>D[y,x]:continue
                if main[y,x]:end=(y,x);break
                for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
                    a,b=y+dy,x+dx
                    if 0<=a<h and 0<=b<w and d+c[a,b]<D[a,b]:D[a,b]=d+c[a,b];pr[(a,b)]=(y,x);heappush(q,(d+c[a,b],a,b))
            if end is None:continue
            z=np.zeros((h,w),np.uint8);
            while end in pr and D[end]>0:z[end]=1;end=pr[end]
            z=z.astype(bool)
            if side==0:A|=z;B&=~z
            else:B|=z;A&=~z
    return trace(region(A,B),inkA,inkB)
def trace(R,inkA,inkB):
    h,w=R.shape;la,na=ndi.label(R);R=la==la[0,0];lb,nb=ndi.label(~R);R=lb!=lb[-1,0]
    # walk along the edge between the two sides, from the left side to the right side; pixel i covers i..i+1
    Q=np.zeros((h+2,w+2),bool);Q[1:-1,1:-1]=R;Q[0]=True;mid=h//2+1;Q[:mid,0]=True;Q[:mid,-1]=True;Q[-1]=False
    x,y=0,mid;dx,dy=1,0;path=[(0,mid)]
    for _ in range(40*(h+w)):
        x+=dx;y+=dy;path.append((x,y))
        if x>=w+2:break
        # pixel ahead on the left hand (upper side when going right) and on the right hand
        ax,ay=(x if dx>0 or (dx==0 and dy<0 and False) else x-1),0
        if dx==1:l_,r_=(y-1,x),(y,x)
        elif dx==-1:l_,r_=(y,x-1),(y-1,x-1)
        elif dy==1:l_,r_=(y,x),(y,x-1)
        else:l_,r_=(y-1,x-1),(y-1,x)
        L_=Q[l_] if 0<=l_[0]<h+2 and 0<=l_[1]<w+2 else l_[0]<mid;R_=Q[r_] if 0<=r_[0]<h+2 and 0<=r_[1]<w+2 else r_[0]<mid
        if L_ and not R_:pass
        elif L_ and R_:dx,dy=-dy,dx       # turn right
        elif not L_ and not R_:dx,dy=dy,-dx   # turn left
        else:dx,dy=dy,-dx
    path=np.array(path,float)-1;path[:,0]=np.clip(path[:,0],0,w)
    def wrong(pt):
        z=np.zeros((h,w),np.uint8);poly=np.vstack([[[-1,-1]],[[-1,pt[0][1]]],pt,[[w+1,pt[-1][1]]],[[w+1,-1]]])-.5;cv2.fillPoly(z,[np.round(poly*16).astype(np.int32)],1,shift=4);z=z>0;return int((inkA[1:-1]&~z[1:-1]).sum()+(inkB[1:-1]&z[1:-1]).sum())
    base=wrong(path);best=path
    for e in(1,1.5,2,3,4,6,8):
        q=cv2.approxPolyDP(path.astype(np.float32).reshape(-1,1,2),e,False)[:,0]
        if wrong(q)<=base+3:best=q
    return [tuple(map(float,q)) for q in best],wrong(best)
def tree(M,wall,start):
    """join all pieces of M (and start) by thin paths that never cross the wall and never close a ring"""
    from heapq import heappush,heappop
    h,w=M.shape;M=M|start;c=1.+30./(1+cv2.distanceTransform((~wall).astype(np.uint8),cv2.DIST_L2,3));c[:,:2]+=60;c[:,-2:]+=60
    for _ in range(60):
        l,n=ndi.label(M);m0=l[start][0];rest=M&(l!=m0)
        if not rest.any():break
        D=np.full((h,w),1e9);pr={};q=[(0.,int(y),int(x)) for y,x in np.argwhere(l==m0)];end=None
        for d,y,x in q:D[y,x]=0
        while q:
            d,y,x=heappop(q)
            if d>D[y,x]:continue
            if rest[y,x]:end=(y,x);break
            for a,b in((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                if 0<=a<h and 0<=b<w and not wall[a,b] and d+c[a,b]<D[a,b]:D[a,b]=d+c[a,b];pr[(a,b)]=(y,x);heappush(q,(D[a,b],a,b))
        if end is None:break          # shut in by the other ink: stays outside
        while end in pr and D[end]>0:M[end]=True;end=pr[end]
    return M
def general2(A,B):
    """second way, for ink that is hooked into each other: A as a tree, then B as a tree in what is left"""
    A=A.copy();B=B.copy();A[0]=True;B[-1]=True;B&=~A;up=lambda m:np.kron(m,np.ones((2,2),bool));a,b=up(A),up(B);top=np.zeros_like(a);top[0]=True;bot=np.zeros_like(a);bot[-1]=True
    ta=tree(a,b,top);tb=tree(b,ta,bot);_,ix=ndi.distance_transform_edt(~(ta|tb),return_indices=True);R=ta[ix[0],ix[1]]
    pt,w=trace(R,a,b);return [(x/2,y/2) for x,y in pt],w/4
def general(A,B,axis):
    g,w=general1(A,B)
    if w>8:
        g2,w2=general2(A,B)
        if w2<w-3:return g2
    return g
K3=np.ones((3,3),np.uint8)
def score(pt,A,B,A1,B1):
    """ink on the wrong side counts 4, its grey edge 1, a point of the line 0.7"""
    h,w=A.shape;z=np.zeros((h,w),np.uint8);poly=np.vstack([[[-9,-9]],[[-9,pt[0][1]]],pt,[[w+9,pt[-1][1]]],[[w+9,-9]]])-.5;cv2.fillPoly(z,[np.round(poly*16).astype(np.int32)],1,shift=4);z=z>0
    return 4*int((A&~z).sum()+(B&z).sum())+int((A1&~z).sum()+(B1&z).sum())+.7*len(pt)
def airy(A,B,first=None):
    """border under A and over B (picture turned so), with air round the ink where there is room. first: a border found before. Points (x,y)"""
    h,w=A.shape;a=A.astype(np.uint8);b=B.astype(np.uint8);A1=(cv2.dilate(a,K3)>0)&~B;B1=(cv2.dilate(b,K3)>0)&~A;x=A1&B1;A1&=~x;B1&=~x;A1&=~A;B1&=~B;best=None
    if first is not None:best=(score(first,A,B,A1,B1),first)
    for m in((2,1) if first is not None else(2,1,0)):
        if best and best[0]<2.5:break
        A2,B2=(cv2.dilate(a,K3,iterations=m)>0)&~(cv2.dilate(b,K3)>0) if m else A,(cv2.dilate(b,K3,iterations=m)>0)&~(cv2.dilate(a,K3)>0) if m else B
        A2=A2|A;B2=B2|B;x=A2&B2;A2&=~(x&~A);B2&=~(x&~B)
        lo=np.where(A2.any(0),h-1-A2[::-1].argmax(0),-1).astype(float);hi=np.where(B2.any(0),B2.argmax(0),h).astype(float);t=tunnel(lo,hi)
        g=[(x+.5,y+.5) for x,y in t] if t else [(x,y) for x,y in general(A2,B2,0)];v=score(g,A,B,A1,B1)
        if best is None or v<best[0]-.01:best=(v,g)
    return best
def lineborder(W1,A,B,y0,y1):
    """rows of the page y0..y1; A,B = masks of the ink above and below"""
    h,w=A.shape;lo=np.where(A.any(0),h-1-A[::-1].argmax(0),-1).astype(float);hi=np.where(B.any(0),B.argmax(0),h).astype(float);t=tunnel(lo,hi)
    g=[(x+.5,y+.5) for x,y in t] if t else [(x,y) for x,y in general(A,B,0)];g=airy(A,B,g)[1]
    return [(x,y+y0) for x,y in g],0 if t else 1
def page(p,ov=None):
    W,K,L,note,weak=OW.owner(p,ov);Hh,Ww=W.shape;ln=np.array([0]+[k[0] for k in K]);wd=np.array([0]+[k[1] for k in K]);N=ln[W];ns=[n for n in range(1,16) if (p,n) in LAY and LAY[(p,n)][0]!='header'];o={};sl=cv2.boundingRect
    ext={}
    ob=ndi.find_objects(W)
    for a,k in enumerate(K):
        s=ob[a]
        if s:ext[k]=(s[1].start,s[1].stop,s[0].start,s[0].stop,int((W[s]==a+1).sum()))
    box={}
    for n in ns:
        e=[v for k,v in ext.items() if k[0]==n]
        if e:box[n]=(min(v[0] for v in e),max(v[1] for v in e),min(v[2] for v in e),max(v[3] for v in e))
    rb={};nf=0
    for a,b in zip(ns,ns[1:]):
        if a not in box or b not in box:continue
        if b-a>1 or box[a][3]<box[b][2]:rb[(a,b)]=None;continue   # clear strip between them
        y0,y1=box[b][2]-3,box[a][3]+3;x0,x1=0,Ww;S=N[y0:y1];r,f=lineborder(None,(S==a),(S==b),y0,y1);rb[(a,b)]=r;nf+=f
    wb={}
    for n in ns:
        if n not in box:continue
        us=sorted(k[1] for k in ext if k[0]==n) if LAY[(p,n)][0]=='text' else [];X0,X1,Y0,Y1=box[n];S=np.where(N[Y0:Y1,X0:X1]==n,wd[W[Y0:Y1,X0:X1]]+1,0)
        for u,v in zip(us,us[1:]):
            r=(S>0)&(S<=u+1);l=S>=v+1;h=Y1-Y0;w=X1-X0
            hiL=np.where(l.any(1),w-1-l[:,::-1].argmax(1),-1).astype(float);loR=np.where(r.any(1),r.argmax(1),w).astype(float)
            t=tunnel(hiL,loR)
            if t and t[0][1]==t[-1][1] and len(t)==2:wb[(n,u)]=t[0][1]+.5+X0;continue
            a=max(0,min(int(loR.min()),int(hiL.max()))-25);b=min(w,max(int(loR.min()),int(hiL.max()))+25);z2=np.zeros((2,h),bool)
            A=np.vstack([z2,r[:,a:b][:,::-1].T,z2]);B=np.vstack([z2,l[:,a:b][:,::-1].T,z2])
            if t:g=[(y+.5,b-(x+.5)+2) for y,x in t]
            else:nf+=1;g=general(A,B,0)
            g=airy(A,B,g)[1];wb[(n,u)]=[(b-(y-2)+X0,x+Y0) for x,y in g]
    return dict(size=(Hh,Ww),ext=ext,box=box,rb=rb,wb=wb,note=note,general=nf,weak=weak)
def region(p,r,n,u,band=False):
    """mask of one word, made only from the borders, as a reader of the file would do it"""
    Hh,Ww=r['size'];X0,X1,Y0,Y1=r['box'][n];us=sorted(k[1] for k in r['ext'] if k[0]==n);i=us.index(u);h=Y1-Y0
    ends=lambda b:b if isinstance(b,list) else [(b,Y0),(b,Y1)]
    R=ends(r['wb'][(n,us[i-1])]) if i else [(X1+1,Y0),(X1+1,Y1)];Lf=ends(r['wb'][(n,u)]) if i+1<len(us) else [(X0-1,Y0),(X0-1,Y1)]
    def fill(q):
        m=np.zeros((h,Ww),np.uint8);cv2.fillPoly(m,[np.round((np.array(q,float)-[.5,Y0+.5])*16).astype(np.int32)],1,shift=4);return m>0
    def half(b):return fill([(-5,b[0][1]-1),(b[0][0],b[0][1]-1)]+list(b)+[(b[-1][0],b[-1][1]+1),(-5,b[-1][1]+1)])   # everything left of a border
    m=half(R)&~half(Lf)
    for (a,b),t in r['rb'].items():
        if t is None or n not in(a,b):continue
        q=fill([(-1,Y0-300),(-1,t[0][1])]+list(t)+[(Ww+1,t[-1][1]),(Ww+1,Y0-300)]);m&=q if n==a else ~q
    if band:return m,Y0
    z=np.zeros((Hh,Ww),bool);z[Y0:Y1]=m;return z
def job(p):
    try:
        r=page(p);W,K,*_=OW.owner(p,OW.fixes(p));ki={k:i+1 for i,k in enumerate(K)};r['wrong']={}
        for (n,u) in r['ext']:
            if u<0:continue
            m,y0=region(p,r,n,u,True);w=ki[(n,u)];Z=W[y0:y0+len(m)];a=int(((Z==w)&~m).sum());b=int(((Z>0)&(Z!=w)&m).sum())
            if a+b:r['wrong'][(n,u)]=(a,b)
        return p,r
    except Exception as e:
        import traceback;return p,traceback.format_exc()
if __name__=='__main__':
    import time
    ps=[int(x) for x in sys.argv[1:]]
    OW.load_marks()
    if ps:
        for p in ps:
            t=time.time();r=page(p);W,K,*_=OW.owner(p);ki={k:i+1 for i,k in enumerate(K)};bad=[]
            print(p,'%.1fs'%(time.time()-t),'straight',sum(not isinstance(v,list) for v in r['wb'].values()),'bent',sum(isinstance(v,list) for v in r['wb'].values()),'points',collections.Counter(len(v) for v in r['wb'].values() if isinstance(v,list)),'general',r['general'],'line points',[len(v) for v in r['rb'].values() if v])
            for (n,u) in r['ext']:
                if u<0:continue
                m=region(p,r,n,u);w=ki[(n,u)];o=(W==w)&~m;f=(W>0)&(W!=w)&m
                if o.sum()+f.sum()>6:bad.append((n,u,int(o.sum()),int(f.sum())))
            print('ink on the wrong side',bad,'%.1fs'%(time.time()-t))
    else:
        import multiprocessing as mp;from concurrent.futures import ProcessPoolExecutor
        os.makedirs(H+'bd',exist_ok=True);ps=list(range(1,522));err=0;nf=0;wr=[]
        with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:
            for p,r in ex.map(job,ps,chunksize=4):
                if isinstance(r,str):err+=1;print(p,r[-300:]);continue
                nf+=r['general'];wr+=[(a+b,p,k,a,b) for k,(a,b) in r['wrong'].items()];pickle.dump(r,open(H+f'bd/{p:03d}.pkl','wb'))
        print('done, errors',err,'general',nf);wr.sort(reverse=True);print('words with ink on the wrong side: >0',len(wr),'>10',sum(w[0]>10 for w in wr),'>40',sum(w[0]>40 for w in wr),'>150',sum(w[0]>150 for w in wr));print(wr[:25])
