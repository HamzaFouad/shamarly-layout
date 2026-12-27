"""upright joints (word right, next word left) and the kaf joints after an alef, large: side.py PREFIX"""
import sys;from base import *;import owner as OW
from multiprocessing import Pool
from PIL import Image,ImageDraw
def tile(p,n,u,W,K,x,y,t):
    a=K.index((n,u))+1;b=K.index((n,u+1))+1;X0,Y0=max(0,x-48),max(0,y-48);w=W[Y0:Y0+84,X0:X0+100];z=np.full(w.shape+(3,),255,np.uint8);z[w>0]=205;z[w==a]=(50,100,255);z[w==b]=(250,150,40);return (f'{p}.{n}.{u} {t}',z)
def one(p):
    OW.load_marks();g=OW.seamfix;h={}
    def f(p,W,K):r=g(p,W,K);h['a']=W;h['b']=r;return r
    OW.seamfix=f;W,K,L,_,_=OW.owner(p);OW.seamfix=g;ki={k:i+1 for i,k in enumerate(K)};v=[];lt=lambda i:''.join(c for c in TX[i] if c in LET or c=='ا') if i[-1] not in 'ER' else ''
    for (n,u),a in ki.items():
        b=ki.get((n,u+1))
        if not b or u<0 or LAY.get((p,n),[0])[0]!='text':continue
        t,q=lt(LAY[(p,n)][2][u]),lt(LAY[(p,n)][2][u+1])
        if not t or not q:continue
        d=(h['a']==b)&(h['b']==a)
        if q[0]=='ك' and t[-1]=='ا' and d.any():
            ys,xs=np.nonzero(d);v.append(tile(p,n,u,W,K,int(xs.mean()),int(ys.min())+20,'K%d'%d.sum()));continue
        s=((W[:,1:]==a)&(W[:,:-1]==b)).astype(np.uint8);c,l,st,ce=cv2.connectedComponentsWithStats(s,connectivity=8);s2=((W[1:]==a)&(W[:-1]==b)).sum()
        for i in range(1,c):
            if st[i][3]>=3 and st[i][3]>st[i][2]:
                x,y=map(int,ce[i])
                if t[-1] in OW.RIM and (W[y-8:y+9,max(0,x-14):x-2]==b).mean()<.75 and q[0] in 'فىيلك' and h['b'][y,max(0,x-20)]==b and len(q)<=3 and q in('في','فى','لي','لى'):continue
                v.append(tile(p,n,u,W,K,x,y,'S'))
    return v
if __name__=='__main__':
    with Pool(5) as P:v=[a for r in P.imap(one,range(1,522),4) for a in r]
    v.sort(key=lambda a:a[0].split()[1][0]);print(len(v),sum('K' in a[0] for a in v));N=8*8
    for s in range(0,len(v),N):
        r=v[s:s+N];o=Image.new('RGB',(8*204,-(-len(r)//8)*184),'white');d=ImageDraw.Draw(o)
        for i,(h,z) in enumerate(r):X,Y=i%8*204,i//8*184;t=Image.fromarray(z);o.paste(t.resize((t.width*2,t.height*2),0),(X+2,Y+13));d.text((X+2,Y),h,fill=(0,0,200));d.rectangle((X,Y,X+203,Y+183),outline=(170,170,170))
        o.save(f'{sys.argv[1]}{s//N}.png')
