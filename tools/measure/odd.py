"""the program's own checks: a list of reasons for doubt for every word"""
from base import *
import owner as OW
sys.path.insert(1,H+'../work')
import lib
SOFT={'hz','zo','ws','hb','kk'}   # signs that are often written onto the letter itself
def main():
    UN={f'{u[0]}:{u[1]}:{u[2]}':u for u in lib.units()};A={k:lib.adv(u)/1000 for k,u in UN.items()}
    wh=collections.defaultdict(list);D=collections.defaultdict(list);W={}
    for p in range(1,522):
        r=pickle.load(open(H+f'bd/{p:03d}.pkl','rb'));st,body,nt=OW.BD[p]
        for n in range(1,16):
            q=(p,n)
            if q not in LAY or LAY[q][0]!='text':continue
            ids=LAY[q][2];e=[r['ext'].get((n,u)) for u in range(len(ids))]
            for u,i in enumerate(ids):
                k=(p,n,u)
                if e[u] is None:D[k].append(('no ink',99));continue
                if i[-1] not in 'ER' and i in A:W[k]=((e[u][1]-e[u][0]),A[i]);wh[i].append(k)
                if u and e[u-1] and not(e[u][1]<=e[u-1][1]+14 and e[u][0]<e[u-1][0]+4):D[k].append(('order',e[u][1]-e[u-1][1]))
        for (n,u),(a,b) in r['wrong'].items():
            if a+b>12:D[(p,n,u)].append(('ink over the border',a+b))
        for i,(n,u,a,b,z) in body.items():
            if u>=0 and z>13:D[(p,n,u)].append(('letters',round(float(z),1)))
        for n,u,kind,x,z in nt:
            if kind in('missing','uncut'):D[(p,n,u)].append((kind,x))
            if kind in('cut','freed') and z>30:D[(p,n,u)].append((kind,round(float(z),1)))
        K,note,weak=[],r['note'],r['weak'];R,O,M,INS,BOD=OW.load_marks();own={M[p][j][0]:O[p][i] for i,j,c in R[p] if i>=0 and j>=0}
        for x in note:
            if x[1]<0:continue
            if x[2]=='extra ink':
                if x[4]>=25:D[(p,)+x[:2]].append(('extra ink',x[4]))
            elif x[3] not in SOFT:D[(p,)+x[:2]].append(('missing sign',x[3]))
        for m,c in weak.items():
            o=own[m]
            if c>7 and o[1]>=0:D[(p,o[0],o[1])].append(('sign far',round(float(c),1)))
    x=np.array([[a,b] for a,b in W.values()]);b=np.polyfit(x[:,1],x[:,0],1);res={k:np.log(a/(b[0]*c+b[1])) for k,(a,c) in W.items()}
    s=1.48*np.median(np.abs(np.array(list(res.values()))));print('width: px = %.0f x letter size + %.0f, spread %.2f'%(b[0],b[1],s))
    for k,v in res.items():
        if v>4.5*s or v<-3.2*s:D[k].append(('width',round(float(np.exp(v)),2)))
    pickle.dump((dict(D),res),open(H+'odd.pkl','wb'));c=collections.Counter(x[0] for v in D.values() for x in {y[0]:y for y in v}.values());print('words with a doubt',len(D),dict(c));return D
if __name__=='__main__':
    D=main()
