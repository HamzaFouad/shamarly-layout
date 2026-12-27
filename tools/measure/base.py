"""shared: pictures, ink pieces, rows, the words of every line (from repo/source and the text)"""
import os
for _v in ("OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS","OMP_NUM_THREADS"):os.environ.setdefault(_v,"1")
import cv2,numpy as np,collections,pickle,sys,json;cv2.setNumThreads(1)
H=os.path.dirname(os.path.abspath(__file__))+'/'
SRC=H+'../repo/source/';P=H+'../quran_android/images/width_1200/page%03d.png';TXT=H+'../text/quran-uthmani.txt'
def load(p):
    im=cv2.imread(P%p,cv2.IMREAD_UNCHANGED)
    if im.ndim==3 and im.shape[2]==4:
        a=im[...,3:].astype(float)/255;g=(im[...,:3]*a+255*(1-a)).max(2)
    else:g=im if im.ndim==2 else im.max(2)
    return g.astype(np.uint8)
def rows(f):return [l.rstrip('\n').split('\t') for l in open(SRC+f,encoding='utf-8') if l.strip() and l[0]!='#']
def items():
    it=[]
    for s,a,w,r in (map(int,x) for x in rows('ayah-words.tsv')):
        if r:it.append(f'{s}:{a}:R')
        it+=[f'{s}:{a}:{k}' for k in range(1,w+1)]+[f'{s}:{a}:E']
    return it
ITEMS=items();IX={x:i for i,x in enumerate(ITEMS)}
LAY=collections.OrderedDict()   # (page,line) -> (kind,centred,[ids])
for p,n,k,s,c,a,b in rows('layout.tsv'):LAY[(int(p),int(n))]=(k,c=='1',ITEMS[IX[a]:IX[b]+1] if k=='text' else [])
PA=set('ۖۗۘۙۚۛۜ')
def words():
    T={}
    for l in open(TXT,encoding='utf-8'):
        if l[0]=='#' or '|' not in l:continue
        s,a,t=l.rstrip('\n').split('|',2);o=[]
        for w in t.split(' '):
            if not w or w in '۞۩':continue
            if all(c in PA for c in w):o[-1]+=w
            else:o.append(w)
        if a=='1' and s not in('1','9') and len(o)>4 and f'{s}:1:{len(o)}' not in IX:o=o[4:]
        for i,w in enumerate(o):T[f'{s}:{a}:{i+1}']=w
    return T
TX=words()
NOJOIN=set('اأإآٱدذرزوؤةىء')
LET=set('ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإؤئآٱ')
def paws(w):
    """joined letter groups of a word, letters only. A hamza sign carried on a stretched line is a mark; ى inside a word joins"""
    L=[];j=False
    for i,c in enumerate(w):
        if c in LET:L.append(c)
        elif c=='ـ' and L:L[-1]=L[-1][0]+'ـ'
    o=[];cur=''
    for i,c in enumerate(L):
        x=c[0]
        if x=='ء' and cur:o.append(cur);cur=''   # hamza alone on the line
        cur+=x
        if x=='ى' and i+1<len(L):continue
        if x in NOJOIN:o.append(cur);cur=''
    if cur:o.append(cur)
    return o
def comps(p):
    g=load(p);d=(g<150).astype(np.uint8);k,l,s,c=cv2.connectedComponentsWithStats(d,connectivity=8);return g,d,l,s
if __name__=='__main__':
    miss=[i for i in ITEMS if i[-1] not in 'ER' and i not in TX];print(len(ITEMS),len(TX),'missing',len(miss),[k for k in TX if k not in IX][:5])
    c=collections.Counter(x for w in TX.values() for x in paws(w));print(len(c),sum(c.values()),c.most_common(60));print(sum(1 for v in c.values() if v<3))
    print([paws(TX[f'2:5:{k}']) for k in range(1,9)])
