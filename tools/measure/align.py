"""match the letter groups of each line to its ink pieces, right to left; learn the letters from sure lines, then again"""
from base import *
import time
from concurrent.futures import ProcessPoolExecutor
PC=pickle.load(open(H+'pieces.pkl','rb'))
ROW=collections.defaultdict(list);_k=0       # (p,n) -> [(x1,x0,y,w,h,a,dy,ring,label,patch index)]
for p in range(1,522):
    for n,i,x,y,w,h,a,dy,r,b in PC[p]:
        if b:ROW[(p,n)].append((x+w,x,y,w,h,a,dy,r,i,_k));_k+=1
for q in ROW:ROW[q].sort(reverse=True)
BAS=[f'1:1:{k}' for k in (1,2,3,4)]
def tokens(q):
    k,c,it=LAY[q];o=[]
    for u,i in enumerate(it if k=='text' else BAS):
        if i[-1] in 'ER':o.append((u,i[-1]))
        else:o+=[(u,x) for x in paws(TX[i])]
    return o
LINES=[q for q in LAY if LAY[q][0]!='header'];TK={q:tokens(q) for q in LINES}
_c1=collections.Counter(x[:2] for q in LINES for _,x in TK[q] if len(x)>1);_c2=collections.Counter(x[-2:] for q in LINES for _,x in TK[q] if len(x)>1)
def fc(x):return x+'1' if len(x)==1 else (x[:2] if _c1[x[:2]]>=250 else x[0])
def lc(x):return x+'1' if len(x)==1 else (x[-2:] if _c2[x[-2:]]>=250 else x[-1])
FC=sorted({fc(x) for q in LINES for _,x in TK[q]}|{'-'});LC=sorted({lc(x) for q in LINES for _,x in TK[q]}|{'-'});FI={c:i for i,c in enumerate(FC)};LI={c:i for i,c in enumerate(LC)}
def seed():
    """stretches between rings where the plain count of big pieces is the count of letter groups"""
    pr={}
    for q in LINES:
        t=TK[q];b=[c for c in ROW[q] if c[4]>=38 or c[5]>=300 or c[7] or(c[5]>=225 and c[3]>=25 and c[4]>=27 and -8<c[6]<34)]
        ti=[-1]+[j for j,x in enumerate(t) if x[1]=='E']+[len(t)];bi=[-1]+[j for j,c in enumerate(b) if c[7]]+[len(b)]
        if len(ti)!=len(bi):continue
        m=[]
        for k in range(1,len(ti)):
            u=range(ti[k-1]+1,ti[k]);v=b[bi[k-1]+1:bi[k]]
            if len(u)==len(v):m+=[(j,j+1,[c]) for j,c in zip(u,v)]
        if m:pr[q]=m
    return pr
def lda(X,y,K,sh=.15):
    n=np.bincount(y,minlength=K);ok=n>=4;mu=np.zeros((K,X.shape[1]),np.float32);np.add.at(mu,y,X);mu/=np.maximum(n,1)[:,None]
    S=np.zeros((X.shape[1],)*2)
    for a in range(0,len(X),20000):Z=X[a:a+20000]-mu[y[a:a+20000]];S+=Z.T@Z
    S/=len(X);S+=np.eye(len(S))*sh*np.trace(S)/len(S)*1;A=np.linalg.solve(S,mu.T).astype(np.float32);b=-.5*(mu.T*A).sum(0)+.5*np.log(np.maximum(n,1)/len(X));b[~ok]=-1e6
    return A,b.astype(np.float32)
def fit(pr,X):
    F=[];L=[];iF=[];iL=[];used=set();wd=collections.defaultdict(list)
    for q,m in pr.items():
        t=TK[q]
        for a,b,cs in m:
            if not cs:continue
            iF.append(cs[0][9]);F.append(FI[fc(t[a][1])]);iL.append(cs[-1][9]);L.append(LI[lc(t[b-1][1])]);used|={c[9] for c in cs}
            if b==a+1 and len(cs)==1 and len(t[a][1])<=9:wd[t[a][1]].append(cs[0][3])
        for c in ROW[q]:
            if c[9] not in used and (sum(b-a for a,b,_ in m)==len(t) or c[4]<30 and c[5]<240):iF.append(c[9]);F.append(FI['-']);iL.append(c[9]);L.append(LI['-'])
    A1=lda(X[iF,0].astype(np.float32),np.array(F),len(FC));A2=lda(X[iL,1].astype(np.float32),np.array(L),len(LC))
    lt=sorted(LET);li={c:i for i,c in enumerate(lt)};M=[];Y=[]
    for x,v in wd.items():
        if x in 'ER':continue
        r=np.zeros(len(lt)*2+1);r[-1]=1
        for c in x[:-1]:r[li[c]]+=1
        r[len(lt)+li[x[-1]]]=1;w=min(len(v),30)**.5;M.append(r*w);Y.append(np.median(v)*w)
    M=np.array(M);co=np.linalg.solve(M.T@M+np.eye(M.shape[1])*2,M.T@np.array(Y))
    def width(x):
        v=wd.get(x,[])
        if x in 'ER':return 62.
        r=np.zeros(len(lt)*2+1);r[-1]=1
        for c in x[:-1]:r[li[c]]+=1
        r[len(lt)+li[x[-1]]]=1;g=max(8,float(r@co));return (np.median(v)*len(v)+g*3)/(len(v)+3) if v else g
    W={x:float(width(x)) for x in {x for q in LINES for _,x in TK[q]}}
    def lp(A,X_):
        o=np.empty((len(X_),len(A[1])),np.float32)
        for a in range(0,len(X_),20000):
            z=X_[a:a+20000].astype(np.float32)@A[0]+A[1];z*=.6;m=z.max(1,keepdims=True);z-=m+np.log(np.exp(z-m).sum(1,keepdims=True));o[a:a+20000]=z
        return np.maximum(o,-14)
    return lp(A1,X[:,0]),lp(A2,X[:,1]),W
G={}
def dp(q):
    LF,LL,W=G['m'];t=TK[q];cs=ROW[q];T=len(t);C=len(cs);INF=1e9;D=np.full((T+1,C+1),INF).tolist();B=[[None]*(C+1) for _ in range(T+1)];D[0][0]=0
    f=[[-float(LF[c[9],FI[fc(x)]]) for _,x in t] for c in cs];l=[[-float(LL[c[9],LI[lc(x)]]) for _,x in t] for c in cs];w=[W[x] for _,x in t]
    sk=[.5*(-float(LF[c[9],FI['-']])-float(LL[c[9],LI['-']]))+(25 if c[7] else 0)+(18 if c[5]>=450 else 6 if c[4]>=40 else 0) for c in cs]
    def wc(a,b):r=(a-b)/(6+.22*b);return .5*np.log1p(r*r)*1.5+(3 if a<.5*b-4 else 0)
    def m(c,j):
        r=(t[j][1]=='E')!=cs[c][7];return f[c][j]+l[c][j]+wc(cs[c][3],w[j])+(25 if r and cs[c][7] else 8 if r else 0)
    fx=G.get('fx',{}).get(q,{});al_=[fx.get(c[8]) for c in cs]
    def bad(c,a,b):   # words given by hand for a piece
        if al_[c] is None:return 0
        u={t[k][0] for k in range(a,b)};return 0 if (u==al_[c] or (b==a+1 and u<=al_[c] and len(al_[c])==1)) else 200
    if fx:sk=[v if not al_[i] else 300 for i,v in enumerate(sk)]
    def rel(a,b,v,k):
        if v<D[a][b]:D[a][b]=v;B[a][b]=k
    for j in range(T+1):
        for c in range(C+1):
            v=D[j][c]
            if v>=INF:continue
            if c<C:rel(j,c+1,v+sk[c],('s',j,c))
            if j<T:rel(j+1,c,v+18,('x',j,c))
            if j<T and c<C:
                rel(j+1,c+1,v+m(c,j)+bad(c,j,j+1),('m',j,c));u=w[j]
                for z in range(2,12 if fx else 6):
                    if j+z>T or (cs[c][7] and not al_[c]):break
                    u+=w[j+z-1];rel(j+z,c+1,v+3+(3.5*(z-1) if t[j][0]==t[j+z-1][0] else 6*(z-1))+f[c][j]+l[c][j+z-1]+wc(cs[c][3],u)+(9 if any(t[k][1]=='E' for k in range(j,j+z)) else 0)+bad(c,j,j+z),('m',j,c))
            if j<T and c+1<C and not cs[c][7] and not cs[c+1][7]:
                rel(j+1,c+2,v+13+f[c][j]+l[c+1][j]+wc(cs[c][0]-min(cs[c+1][1],cs[c][1]),w[j])+bad(c,j,j+1)+bad(c+1,j,j+1),('b',j,c))
                if j+1<T:rel(j+2,c+2,v+14+m(c+1,j)+m(c,j+1)+bad(c+1,j,j+1)+bad(c,j+1,j+2),('w',j,c))
    j,c=T,C;o=[]
    while j or c:
        k,a,b=B[j][c]
        if k=='m':o.append((a,j,[cs[b]]))
        elif k=='b':o.append((a,j,[cs[b],cs[b+1]]))
        elif k=='w':o+=[(a+1,j,[cs[b]]),(a,a+1,[cs[b+1]])]
        elif k=='x':o.append((a,j,[]))
        j,c=a,b
    return q,D[T][C],o[::-1]
def cost(q,m):
    LF,LL,W=G['m'];t=TK[q];return [(-float(LF[c[0][9],FI[fc(t[a][1])]])-float(LL[c[-1][9],LI[lc(t[b-1][1])]])) if c else 15 for a,b,c in m]
if __name__=='__main__':
    X=np.load(H+'patch.npy',mmap_mode='r');X=np.array(X);pr=seed();print('lines',len(LINES),'seed',len(pr),sum(map(len,pr.values())),'classes',len(FC),len(LC),flush=True)
    for it in range(4):
        t0=time.time();G['m']=fit(pr,X);t1=time.time()
        import multiprocessing as mp
        with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:o=list(ex.map(dp,LINES,chunksize=100))
        al={q:(v,m) for q,v,m in o};kind=collections.Counter('plain' if b-a==1 and len(c)==1 else 'merge' if c and b-a>1 else 'broken' if c else 'missing' for v,m in al.values() for a,b,c in m)
        per=np.array([v/len(TK[q]) for q,(v,m) in al.items()]);print(it,'fit %.0fs dp %.0fs'%(t1-t0,time.time()-t1),dict(kind),'cost per group',np.percentile(per,[50,90,99,100]).round(2),flush=True)
        cut=np.quantile(per,[.5,.75,.9,.95][it]);pr={q:[x for x in m if x[2]] for q,(v,m) in al.items() if v/len(TK[q])<=cut and sum(not x[2] for x in m)==0};print('  train lines',len(pr))
    pickle.dump((al,G['m']),open(H+'align.pkl','wb'))
    bad=sorted(((v/len(TK[q]),q) for q,(v,m) in al.items()),reverse=True)[:40];print([(round(a,1),q) for a,q in bad])
