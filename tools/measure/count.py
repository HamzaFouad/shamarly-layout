"""names every small sign by its shape (learned from the sure ones), counts the shapes of every word and compares with its spelling; lists signs whose word has one too many while the word beside it lacks just that"""
from marks import *
import marks as MK
R_,O_,M_,INS_,BOD_=pickle.load(open(H+'marks.pkl','rb'))
from borders import *
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp,time
CL=['d1','d2','d3','fa','da','dt','su','sh','hz','al','md','ws','pz']
T2={'1a':'d1','1b':'d1','2a':'d2','2b':'d2','3a':'d3','fa':'fa','ka':'fa','ft':'fa','kt':'fa','da':'da','dt':'dt','su':'su','sh':'sh','hz':'hz','hb':'hz','al':'al','md':'md','ws':'ws'}
def job(p):
    W,K,L,_,_=OW.owner(p,OW.fixes(p));cs=centres(p);sl=ndi.find_objects(L.astype(int));lab={M_[p][j][0]:(O_[p][i][2],float(c)) for i,j,c in R_[p] if i>=0 and j>=0};o=[]
    for i,s in enumerate(sl,1):
        if s is None:continue
        h=s[0].stop-s[0].start;w=s[1].stop-s[1].start
        if h>46 or w>62:continue
        m=L[s]==i;a=int(m.sum())
        if a<22 or a>420:continue
        v=W[s][m];v=v[v>0];k=K[np.bincount(v).argmax()-1] if len(v) else None
        if k is None or k[0] not in cs:continue
        im=np.zeros((46,62),np.float32);y=(46-h)//2;x=(62-w)//2;im[y:y+h,x:x+w]=m;im=cv2.GaussianBlur(im,(0,0),1.6)[::2,::2]
        o.append((p,i,k,(s[1].start+s[1].stop)/2,(s[0].start+s[0].stop)/2-cs[k[0]],a,h,lab.get(i),(im*255).astype(np.uint8)))
    return o
if __name__=='__main__':
    t0=time.time();OW.load_marks()
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:A=[x for v in ex.map(job,range(1,522),chunksize=5) for x in v]
    X=np.array([x[8] for x in A],np.float32).reshape(len(A),-1)/255;ar=np.array([x[5] for x in A]);print(len(A),round(time.time()-t0))
    md=np.median([x[5] for x in A if x[7] and x[7][0]=='1a']);mda=np.median([x[5] for x in A if x[7] and x[7][0]=='da']);rng=np.random.default_rng(5);y=np.full(len(A),-1)
    for i,x in enumerate(A):
        if x[7] and x[7][0] in T2 and x[7][1]<(9 if x[7][0] in('dt','3a') else 2.2):
            c=T2[x[7][0]]
            if c=='d2' and x[5]<1.5*md:c='d1'
            if c=='d3' and x[5]<2.3*md:continue
            if c=='d1' and x[5]>1.45*md:continue
            if c=='dt' and x[5]<1.6*mda:continue
            y[i]=CL.index(c)
    print({CL[c]:int((y==c).sum()) for c in range(13)})
    tr=np.concatenate([rng.permutation(np.nonzero(y==c)[0])[:900] for c in range(13)]);mu=X[tr].mean(0);U=np.linalg.svd(X[tr]-mu,full_matrices=False)[2][:50];Z=((X-mu)@U.T).astype(np.float32);Q=Z[tr];yt=y[tr]
    # clean the examples once, then name everything
    for _ in range(2):
        D=((Q**2).sum(1)[:,None]+(Q**2).sum(1)-2*Q@Q.T);np.fill_diagonal(D,1e9);n=np.argpartition(D,7,1)[:,:7];g=np.array([np.bincount(yt[r],minlength=13).argmax() for r in n]);ok=g==yt;print('agree',ok.mean().round(3));Q=Q[ok];yt=yt[ok]
    name=np.zeros(len(A),int);conf=np.zeros(len(A))
    for z in range(0,len(A),20000):
        q=Z[z:z+20000];D=(q**2).sum(1)[:,None]+(Q**2).sum(1)-2*q@Q.T;n=np.argpartition(D,7,1)[:,:7];B=np.stack([(yt[n]==c).sum(1) for c in range(13)],1);name[z:z+20000]=B.argmax(1);conf[z:z+20000]=B.max(1)/7
    ex=collections.defaultdict(collections.Counter);got=collections.defaultdict(collections.Counter);N={'d1':1,'d2':2,'d3':3}
    def cls(c,below):
        if c in N:return 'dot'+('v' if below else '^'),N[c]
        if c=='fa':return 'fa'+('v' if below else '^'),1
        if c=='dt':return 'da',2
        return c,1
    for p in O_:
        for n,u,s,*_ in O_[p]:
            k=(p,n,u);e=ex[k]
            if s in('1a','2a','3a'):e['dot^']+=int(s[0])
            elif s in('1b','2b'):e['dotv']+=int(s[0])
            elif s in('fa','ft','fto'):e['fa^']+=1
            elif s in('ka','kt','kto'):e['fav']+=1
            elif s in('da','dt','dto'):e['da']+=1
            elif s in T2 or s=='mm':e[T2.get(s,s)]+=1
    for k in ex:
        if k[2]>=0:ex[k]['hz']+=TX[LAY[k[:2]][2][k[2]]].count('ء')
    P=[]
    for i,x in enumerate(A):
        c,v=cls(CL[name[i]],x[4]>0);P.append((c,v));got[(x[0],)+x[2]][c]+=v
    json.dump([[*k,ex[k]['dot^'],got[k]['dot^'],ex[k]['dotv'],got[k]['dotv']] for k in sorted(set(ex)|set(got)) if k[2]>=0],open(H+'dots.json','w'))
    ks=[k for k in ex if k[2]>=0];C=['dot^','dotv','fa^','fav','da','su','sh','hz','al','md','ws']
    print({c:(sum(got[k][c]==ex[k][c] for k in ks)/len(ks)).__round__(4) for c in C})
    xs=collections.defaultdict(lambda:[9999,-1]);o=[]
    for i,x in enumerate(A):k=(x[0],)+x[2];
    for i,x in enumerate(A):
        k=(x[0],)+x[2];c,v=P[i]
        if k not in ex or c not in C:continue
        s=got[k][c]-ex[k][c]
        if s<v:continue
        for u in(k[2]-1,k[2]+1):
            q=(k[0],k[1],u)
            if q in ex and ex[q][c]-got[q][c]>=v:o.append((float(conf[i]),x[0],x[2],(k[1],u),x[1],c));break
    print(len(o),collections.Counter(z[5] for z in o));o.sort(key=lambda z:(-z[0]));json.dump([[z[1],z[2],z[3],int(z[4]),z[5]] for z in o],open(H+'count.json','w'),default=int)
    pickle.dump(([(x[0],x[1],x[2],x[3],x[4],x[5],P[i],float(conf[i])) for i,x in enumerate(A)],dict(ex),dict(got)),open(H+'count.pkl','wb'));print(round(time.time()-t0))
