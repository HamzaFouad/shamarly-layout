"""places where the open end of a letter bowl (noon, ya, lam, ba, ...) touches the next word, large: rims.py PREFIX. blue = the word, orange = the next word"""
import sys;from base import *;import owner as OW
from multiprocessing import Pool
from PIL import Image,ImageDraw
RIM='نىيلسشصضقبتثفك'
def ch(p):
    g=OW.rimfix;h={}
    def t(p,W,K):r=g(p,W,K);h['w']=W;h['r']=r;return r
    OW.rimfix=t;OW.load_marks();W,K,L,_,_=OW.owner(p);OW.rimfix=g;V=h['w'];R=h['r'];v=[]
    for _,n,u,k,c,x,y in OW.RIMS[p]:
        a,b=K.index((n,u))+1,K.index((n,u+1))+1;X0,Y0=max(0,x-32),max(0,y-30);s=np.s_[Y0:Y0+60,X0:X0+66];w=R[s];z=np.full(w.shape+(3,),255,np.uint8);z[w>0]=205;z[w==a]=(60,110,255);z[w==b]=(250,150,40);z[(w==a)&(V[s]!=a)]=(0,0,0);z[(w==b)&(V[s]!=b)]=(210,0,0);v.append((f'{p}.{n}.{u} {k}{c}',int(x),int(y),z))
    return v
def one(p):
    OW.load_marks();W,K,L,_,_=OW.owner(p);ki={k:i+1 for i,k in enumerate(K)};v=[];lt=lambda i:''.join(c for c in TX[i] if c in LET or c=='ا') if i[-1] not in 'ER' else ''
    for (n,u),a in ki.items():
        b=ki.get((n,u+1))
        if not b or u<0 or LAY.get((p,n),[0])[0]!='text':continue
        ids=LAY[(p,n)][2]
        if ids[u][-1] in 'ER' or ids[u+1][-1] in 'ER':continue
        t=lt(ids[u])
        if not t or t[-1] not in RIM:continue
        m=cv2.dilate((W==a).astype(np.uint8),np.ones((3,3),np.uint8))&(W==b);c,l,s,g=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
        for i in range(1,c):
            x,y=map(int,g[i]);X0,Y0=max(0,x-32),max(0,y-30);w=W[Y0:Y0+60,X0:X0+66];z=np.full(w.shape+(3,),255,np.uint8);z[w>0]=205;z[w==a]=(60,110,255);z[w==b]=(250,150,40);v.append((f'{p}.{n}.{u}',x,y,z))
    return v
if __name__=='__main__':
    with Pool(5) as P:v=[a for r in P.imap(ch if len(sys.argv)>2 else one,range(1,522),4) for a in r]
    print(len(v));json.dump([a[:3] for a in v],open('rimsch.json' if len(sys.argv)>2 else 'rims.json','w'));N=12*12
    for s in range(0,len(v),N):
        r=v[s:s+N];o=Image.new('RGB',(12*136,-(-len(r)//12)*134),'white');d=ImageDraw.Draw(o)
        for i,(h,_,_,z) in enumerate(r):X,Y=i%12*136,i//12*134;t=Image.fromarray(z);o.paste(t.resize((t.width*2,t.height*2),0),(X+2,Y+12));d.text((X+2,Y),f'{s+i} {h}',fill=(0,0,200));d.rectangle((X,Y,X+135,Y+133),outline=(170,170,170))
        o.save(f'{sys.argv[1]}{s//N}.png')
