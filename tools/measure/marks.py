"""every vowel sign, dot and pause mark to its word: the text says which signs each letter has; match them to the small pieces of the whole page at once"""
from align import TK,BAS,lda
from base import *
from pieces import centres
from scipy.optimize import linear_sum_assignment as lsa
import multiprocessing as mp
from scipy.sparse import csr_matrix as csr
from scipy.sparse.csgraph import min_weight_full_bipartite_matching as mwf
BD=pickle.load(open(H+'body.pkl','rb'));AL=pickle.load(open(H+'align.pkl','rb'))[0]
PM={}
for r in open(H+'../panel/for-repo/pause-marks.tsv',encoding='utf-8'):
    if r[0]!='#':f=r.split('\t');PM[f[2]]=f[3]
D1=dict(zip('بج','..'));DOT={'ب':('1b',),'ج':('1b',),'ت':('2a','2o'),'ث':('3a','3o','3o'),'خ':('1a',),'ذ':('1a',),'ز':('1a',),'ش':('3a','3o','3o'),'ض':('1a',),'ظ':('1a',),'غ':('1a',),'ف':('1a',),'ق':('2a','2o'),'ن':('1a',),'ي':('2b','2u'),'ة':('2a','2o'),'أ':('hz',),'إ':('hb',),'ؤ':('hz',),'ئ':('hz',),'ٱ':('ws',),'آ':('md',)}
SG={'َ':('fa',),'ِ':('ka',),'ُ':('da',),'ْ':('su',),'ّ':('sh',),'ً':('ft','fto'),'ٍ':('kt','kto'),'ٌ':('dt','dto'),'ٰ':('al',),'ٓ':('md',),'ٔ':('hz',),'ۥ':('sw',),'ۦ':('sy','syo'),'ۧ':('sy',),'۟':('zo',),'۠':('zo',),'ۢ':('mm',),'ۭ':('mm',),'ۜ':('sn',)}
OPT={'2o','2u','3o','syo','po','ko'}
GRP={'ft':'fa','fto':'fa','kt':'ka','kto':'ka','dt':'da','dto':'da','1b':'1a','2b':'2a','2o':'1a','2u':'1a','3o':'1a','hb':'hz'}   # signs of the same shape
DOTS=('2o','2u','3o')   # a second dot standing alone: must be as small as a dot
def wtok(w):
    """[(letter group number, place in it 0..1 from the right, sign)]"""
    ps=paws(w);g=0;k=0;o=[];cur=(0,.5);al_=''.join(ps);ix_=-1;cx='';stk=0
    for i,c in enumerate(w):
        if c in LET:
            if g<len(ps) and k>=len(ps[g]):g+=1;k=0
            cur=(g,(k+.5)/len(ps[g]));k+=1;ix_+=1;pv=ps[g][k-2] if k>1 else '|';nx_=ps[g][k] if k<len(ps[g]) else '|';cx=(c,pv,nx_)
            for t in DOT.get(c,()):o.append(cur+(t,cx))
            if c=='ك' and k==len(ps[g]):o.append(cur+('kk',cx))
        elif c in SG:
            for t in SG[c]:o.append(cur+(t,cx))
    return o
def marktokens(p):
    st,body,nt=BD[p];cs=centres(p);O=[];bx={}
    bodies=dict(body)
    for n in range(1,16):
        q=(p,n)
        if q in LAY and LAY[q][0]=='basmala':
            for a,b,cc in AL[q][1]:
                for x in cc:bodies[x[8]]=(n,-1-TK[q][a][0],a,b,0)
    for i,(n,u,a,b,z) in bodies.items():
        for k in range(a,b):
            v=bx.setdefault((n,k),[9999,-1,b-a,k-a]);x,y,w,h=st[i][:4];v[0]=min(v[0],x);v[1]=max(v[1],x+w)
    for n in range(1,16):
        q=(p,n)
        if q not in LAY or LAY[q][0]=='header':continue
        t=TK[q];ids=LAY[q][2] if LAY[q][0]=='text' else BAS;first={}
        for k,(u,x) in enumerate(t):first.setdefault(u,k)
        for u,i in enumerate(ids):
            if i[-1] in 'ER':continue
            sgn=1 if LAY[q][0]=='text' else -1;key=u if sgn>0 else -1-u
            ws=wtok(TX[i])
            if sgn>0 and i in PM:ws.append((len(paws(TX[i]))-1,.95,'p'+PM[i],('','','')));ws.append((len(paws(TX[i]))-1,.95,'po',('','','')))
            for g,f,s,cx in ws:
                k=first[u]+g;b=bx.get((n,k))
                if b is None:   # its piece was not found: between the neighbours
                    r=[bx[(n,j)][0] for j in range(k-1,-1,-1) if (n,j) in bx][:1];l=[bx[(n,j)][1] for j in range(k+1,len(t)) if (n,j) in bx][:1];r=r or [1160];l=l or [40];x=(r[0]+l[0])/2;sd=max(30,(r[0]-l[0])/2)
                else:w=(b[1]-b[0])/b[2];x=b[1]-w*(b[3]+f);sd=11+.22*(b[1]-b[0])/max(1,b[2])*(1 if b[2]>1 or len(t[k][1])>1 else .4)
                O.append((n,key,s,x,sd,cs[n],cx))
    return O,bodies
def small(p):
    L=np.load(H+f'lab/{p:03d}.npz')['L'];st,body,nt=BD[p];O,bodies=marktokens(p);cs=centres(p);Hh,W_=L.shape;rg=[(st[i][:4],i) for i,b in bodies.items() if b[1]>=0 and LAY[(p,b[0])][2][b[1]][-1]=='E'] if True else 0
    M=[];F=[];ins={};lo,hi=(min(cs.values())-95,max(cs.values())+95)
    cutparent=set()
    present=set(np.unique(L).tolist())
    for i,(x,y,w,h,a) in st.items():
        if i in bodies or i not in present or a<4:continue
        if x<=1 and w<5 or x+w>=W_-1 and w<5 or y+h>=Hh-2 and h<5 or y<=1 and h<4:continue
        if not lo<y+h/2<hi or w>400 or h>150:continue
        if p<=2 and not(270<x and x+w<950):continue
        r=[j for b,j in rg if b[0]-1<=x and x+w<=b[0]+b[2]+1 and b[1]-1<=y and y+h<=b[1]+b[3]+1]
        if r:ins[i]=r[0];continue
        m=(L[y:y+h,x:x+w]==i).astype(np.float32);z=np.zeros((52,52),np.float32);cx,cy=x+w/2,y+h/2
        yy,xx=np.nonzero(m);u=np.clip(xx+26-w//2,0,51);v=np.clip(yy+26-h//2,0,51);z[v,u]=1;z=cv2.resize(z,(13,13),interpolation=cv2.INTER_AREA);M.append((i,cx,cy,a,w,h));F.append(np.r_[z.ravel(),w/20,h/20,np.log(a)/3])
    return p,O,M,np.array(F,np.float32).reshape(len(F),-1),ins,bodies
G={}
def assign(a):
    p,off=a;O,M=G['O'][p],G['M'][p]
    if not O or not M:return p,[]
    mx=np.array([m[1] for m in M]);my=np.array([m[2] for m in M])
    T=np.array([G['ti'][o[2]] for o in O]);ox=np.array([o[3] for o in O]);sd=np.array([o[4] for o in O]);oy=np.array([o[5] for o in O]);dxm,ym,ys,xs=G['geo'][p].T
    dx=(mx[None]-ox[:,None]-dxm[:,None])/np.minimum(sd,sd*.25+xs)[:,None];dy=(my[None]-oy[:,None]-ym[:,None])/ys[:,None];c=1.5*np.log1p(dx*dx*.6)+3*np.maximum(0,np.abs(dx)-2.5)+np.minimum(.4*dy*dy,2*np.abs(dy))
    if G['lp'] is not None:c=c+G['lp'][off:off+len(M)][:,T].T
    MISS=np.array([G['ms'][o[2]] for o in O]);ar=np.array([q[3] for q in M]);n,m=c.shape;isd=np.array([o[2] in DOTS for o in O]);I,J=np.nonzero((np.abs(dx)<=7)&(np.abs(dy)<=7)&~(isd[:,None]&(ar[None]>118)))
    r_=np.r_[I,np.arange(n),n+np.arange(m),n+J];k_=np.r_[J,m+np.arange(n),np.arange(m),m+I];v_=np.r_[c[I,J],MISS,np.where(ar<25,3.,11.),np.zeros(len(I))]+20.
    r,k=mwf(csr((v_,(r_,k_)),shape=(n+m,n+m)));return p,[(int(i),int(j),float(c[i,j])) if i<n and j<m else (int(i),-1,0.) if i<n else (-1,int(j),0.) for i,j in zip(r,k) if i<n or j<m]
def second(a):
    """signs left over: to a near word that still misses one, if the kind fits"""
    p,off,r=a;O,M=G['O'][p],G['M'][p];fr=[i for i,j,c in r if j<0];o=[]
    for i,j,c in r:
        if i>=0:continue
        m=M[j];best=None
        if m[3]>=25:
            for k in fr:
                w=O[k];g=G['geo'][p][k];dx=abs(m[1]-w[3]-g[0]);dy=abs(m[2]-w[5]-g[1])
                if dx>75 or dy>45 or w[2] in DOTS and m[3]>118:continue
                v=float(G['lp'][off+j,G['ti'][w[2]]])+dx/10+dy/6+(1 if w[2] in OPT else 0)
                if best is None or v<best[0]:best=(v,k)
        if best and best[0]<13:o.append((best[1],j,10+best[0]));fr.remove(best[1])
    d={x[1] for x in o};k={x[0] for x in o};return p,[x for x in r if not(x[0]<0 and x[1] in d) and not(x[1]<0 and x[0] in k)]+o
def uncross(p,r):
    """two signs of the same shape and height in one line, given to two words in the wrong order: change them over"""
    O,M=G['O'][p],G['M'][p];r=[list(x) for x in r];n_=0;by=collections.defaultdict(list)
    for a,(i,j,c) in enumerate(r):
        if i>=0 and j>=0 and O[i][1]>=0:by[(O[i][0],GRP.get(O[i][2],O[i][2]))].append(a)
    for v in by.values():
        for _ in range(12):
            done=True
            for a in v:
                for b in v:
                    i,j=r[a][:2];k,l=r[b][:2]
                    if O[i][1]<O[k][1] and O[k][1]-O[i][1]<=2 and M[j][1]<M[l][1]-3 and abs(M[j][2]-M[l][2])<30 and abs(O[i][5]+G['geo'][p][i][1]-O[k][5]-G['geo'][p][k][1])<30:r[a][1],r[b][1]=l,j;done=False;n_+=1;SW.append((p,O[i][0],O[i][1],O[k][1],O[i][2],O[k][2],M[j][0],M[l][0]))
            if done:break
    return [tuple(x) for x in r],n_
SW=[]
if __name__=='__main__':
    cx=mp.get_context('fork')
    with ProcessPoolExecutor(4,mp_context=cx) if 0 else __import__('concurrent.futures').futures.ProcessPoolExecutor(4,mp_context=cx) as ex:o=list(ex.map(small,range(1,522),chunksize=6))
    X=np.concatenate([r[3].reshape(-1,172) for r in o]);G['O']={r[0]:r[1] for r in o};G['M']={r[0]:r[2] for r in o};off={};k=0
    for r in o:off[r[0]]=k;k+=len(r[2])
    ty=sorted({t[2] for r in o for t in r[1]});gt=sorted({GRP.get(t,t) for t in ty});g_=np.array([gt.index(GRP.get(t,t)) for t in ty]);G['ti']={t:i for i,t in enumerate(ty)};print('signs in the text',sum(len(r[1]) for r in o),'small pieces',k,ty)
    below={'kto':46,'fto':-48,'dto':-42,'2u':30,'syo':25,'1b':25,'2b':30,'ka':38,'kt':38,'hb':45,'sy':25,'sw':25};g0={t:[0,below.get(t,-55 if t[0]=='p' else -32),18 if t[0]!='p' else 15,99] for t in ty};G['geo']={p:np.array([g0[o[2]] for o in O],float).reshape(-1,4) for p,O in G['O'].items()};G['lp']=None;G['ms']={t:3. if t in OPT else 6. for t in ty}
    from concurrent.futures import ProcessPoolExecutor
    for it in range(3):
        with ProcessPoolExecutor(4,mp_context=cx) as ex:R=dict(ex.map(assign,off.items(),chunksize=8))
        ix=[];Y=[];dx=[];dy=[];ms=collections.Counter();ex_=0;cc=[]
        for p,r in R.items():
            for i,j,c in r:
                if i>=0 and j>=0:
                    O_=G['O'][p][i];m=G['M'][p][j];ix.append(off[p]+j);Y.append(G['ti'][O_[2]]);dx.append(m[1]-O_[3]);dy.append(m[2]-O_[5]);cc.append(c)
                elif i>=0:
                    if G['O'][p][i][2] not in OPT:ms[G['O'][p][i][2]]+=1
                else:ex_+=G['M'][p][j][3]>=25
        Y=np.array(Y);dx=np.array(dx);dy=np.array(dy);print(it,'matched',len(Y),'missing',sum(ms.values()),ms.most_common(12),'extra',ex_,'cost',np.percentile(cc,[50,90,99]).round(1),flush=True)
        tot=collections.Counter(o[2] for v in G['O'].values() for o in v);G['ms']={t:3. if t in OPT else float(np.clip(1.5-1.3*np.log((ms[t]+3)/(tot[t]+10)),4,11)) for t in ty}
        rec=collections.defaultdict(list);n_=0
        for p,r in R.items():
            for i,j,c in r:
                if i>=0 and j>=0:
                    O_=G['O'][p][i];v=(dx[n_],dy[n_]);n_+=1;t,cx_=O_[2],O_[6];rec[(t,)].append(v);rec[(t,cx_[0],cx_[1]=='|',cx_[2]=='|')].append(v);rec[(t,)+cx_].append(v)
        md={}
        for k,v in rec.items():
            if len(v)>=(12 if len(k)==1 else 30):
                v=np.array(v);m_=np.median(v,0);q=1.48*np.median(np.abs(v-m_),0);md[k]=(m_[0],m_[1],min(12.,max(4.5,q[1]*1.15)),min(16.,max(5.,q[0]*1.3)))
        def geo(o):
            t,c=o[2],o[6]
            for k in((t,)+c,(t,c[0],c[1]=='|',c[2]=='|'),(t,)):
                if k in md:return md[k]
            return tuple(g0[t])
        G['geo']={p:np.array([geo(o) for o in O],float).reshape(-1,4) for p,O in G['O'].items()}
        good=np.array(cc)<np.quantile(cc,.93);A,b=lda(X[np.array(ix)[good]],g_[Y[good]],len(gt),.02);z=(X@A+b)*.7;m=z.max(1,keepdims=True);z=z-m-np.log(np.exp(z-m).sum(1,keepdims=True));G['lp']=np.minimum(-z,9)[:,g_]
    n0=sum(x[0]<0 for r in R.values() for x in r);R=dict(second((p,off[p],r)) for p,r in R.items());print('left over',n0,'after the second look',sum(x[0]<0 for r in R.values() for x in r))
    R={p:uncross(p,r)[0] for p,r in R.items()};print('put in order',len(SW));json.dump(SW,open(H+'swaps.json','w'))
    pickle.dump((R,G['O'],G['M'],{r[0]:r[4] for r in o},{r[0]:r[5] for r in o}),open(H+'marks.pkl','wb'))
