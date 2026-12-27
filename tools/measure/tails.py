"""look at what owner.tailfix changes: tails.py PREFIX ; black = damma's word, red = tail given back, orange = other word"""
import sys;from base import *;import owner as OW
from multiprocessing import Pool
from PIL import Image,ImageDraw
def one(p):
    g=OW.tailfix;h={}
    def t(p,W,K,L):r=g(p,W,K,L);h['w']=W;return r
    OW.tailfix=t;OW.load_marks();W,K,L,_,_=OW.owner(p);OW.tailfix=g;V=h['w'];v=[]
    for q,n,u,k,c in OW.TAILS[p]:
        x,y,w,hh=OW.BD[p][0][k][:4];X0,Y0=max(0,x-35),max(0,y-15);s=np.s_[Y0:Y0+66,X0:X0+75];i=K.index((n,u))+1;z=np.full(W[s].shape+(3,),255,np.uint8);z[W[s]>0]=(250,170,60);z[W[s]==i]=(90,140,255);z[L[s]==k]=0;z[(W[s]==i)&(V[s]!=i)]=(230,0,0);v.append((c,f'{p}.{n}.{u} {c}',z))
    return v
if __name__=='__main__':
    with Pool(5) as P:v=[a for r in P.imap(one,range(1,522) if len(sys.argv)<3 else map(int,sys.argv[2:]),4) for a in r]
    print(len(v),'given back',sum(a[0]>0 for a in v),'not touched',sum(a[0]<0 for a in v))
    for nm,u in(('y',[a for a in v if a[0]>0]),('n',[a for a in v if a[0]<0])):
        for s in range(0,len(u),150):
            r=u[s:s+150];o=Image.new('RGB',(15*128,-(-len(r)//15)*124),'white');d=ImageDraw.Draw(o)
            for i,(c,h,z) in enumerate(r):
                X,Y=i%15*128,i//15*124;t=Image.fromarray(z);t=t.resize((int(t.width*1.65),int(t.height*1.65)));o.paste(t,(X+2,Y+13));d.text((X+2,Y+1),h,fill=(0,0,200));d.rectangle((X,Y,X+127,Y+123),outline=(190,190,190))
            o.save(f'{sys.argv[1]}{nm}{s//150}.png')
