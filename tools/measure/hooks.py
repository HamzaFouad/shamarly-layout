"""two kinds, large: R = every joint of a word that ends in ra, zay, waw, dal, dhal with the next word; T = a loose piece near the ink of the line above: hooks.py PREFIX"""
import sys;from base import *;import owner as OW
from multiprocessing import Pool
from PIL import Image,ImageDraw
def cut(W,x,y,a,b,h):
    X0,Y0=max(0,x-50),max(0,y-42);w=W[Y0:Y0+84,X0:X0+100];z=np.full(w.shape+(3,),255,np.uint8);z[w>0]=205;z[w==a]=(50,100,255);z[w==b]=(250,150,40);return h,z
def one(p):
    OW.load_marks();W,K,L,_,_=OW.owner(p);ki={k:i+1 for i,k in enumerate(K)};v=[]
    for (n,u),a in ki.items():
        b=ki.get((n,u+1))
        if not b or u<0 or LAY.get((p,n),[0])[0]!='text':continue
        i=LAY[(p,n)][2][u];t='' if i[-1] in 'ER' else ''.join(c for c in TX[i] if c in LET or c=='ا')
        if not t or t[-1] not in 'رزودذ':continue
        s=np.zeros(W.shape,np.uint8);s[:,1:]|=((W[:,1:]==a)&(W[:,:-1]==b));s[1:]|=((W[1:]==a)&(W[:-1]==b));s[:-1]|=((W[:-1]==a)&(W[1:]==b))
        c,l,st,ce=cv2.connectedComponentsWithStats(s,connectivity=8)
        for j in range(1,c):v.append(('R',)+cut(W,int(ce[j][0]),int(ce[j][1]),a,b,f'{p}.{n}.{u} R{st[j][2]}x{st[j][3]}'))
    c,l,st,ce=cv2.connectedComponentsWithStats((W>0).astype(np.uint8),connectivity=8);ln=np.array([-9]+[k[0] for k in K])
    for j in range(1,c):
        x,y,w,h,m=st[j]
        if m<40:continue
        s=np.s_[max(0,y-9):y+h+9,max(0,x-9):x+w+9];g=W[s];me=l[s]==j;o=np.unique(g[me])
        if len(o)!=1:continue
        n=ln[o[0]];ot=(g>0)&~me;up=ot&(ln[g]==n-1);own=ot&(g==o[0])
        if not up.any():continue
        dt=cv2.distanceTransform((~me).astype(np.uint8),cv2.DIST_L2,3);d=dt[up].min();e=dt[own].min() if own.any() else 99
        if d<=4 and e>d and h>=8:
            k=g[up][np.argmin(dt[up])];v.append(('T',)+cut(W,int(x+w//2),int(y+4),o[0],k,f'{p}.{n}.{K[o[0]-1][1]} T{d:.0f}/{e:.0f}'))
    return v
if __name__=='__main__':
    with Pool(5) as P:v=[a for r in P.imap(one,range(1,522),4) for a in r]
    v.sort(key=lambda a:a[0]);print(len(v),sum(a[0]=='T' for a in v));N=88
    for s in range(0,len(v),N):
        r=v[s:s+N];o=Image.new('RGB',(11*154,-(-len(r)//11)*140),'white');d=ImageDraw.Draw(o)
        for i,(_,h,z) in enumerate(r):X,Y=i%11*154,i//11*140;t=Image.fromarray(z);o.paste(t.resize((t.width*3//2,t.height*3//2)),(X+2,Y+13));d.text((X+2,Y),h,fill=(0,0,200));d.rectangle((X,Y,X+153,Y+139),outline=(170,170,170))
        o.save(f'{sys.argv[1]}{s//N}.png')
