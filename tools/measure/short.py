"""alefs that are too short because the bowl before took their foot: short.py PREFIX"""
import sys;from base import *;import owner as OW
from multiprocessing import Pool
from hooks import cut
from PIL import Image,ImageDraw
def one(p):
    OW.load_marks();W,K,L,_,_=OW.owner(p);ki={k:i+1 for i,k in enumerate(K)};v=[]
    for (n,u),a in ki.items():
        b=ki.get((n,u+1))
        if not b or u<0 or LAY.get((p,n),[0])[0]!='text':continue
        i,j=LAY[(p,n)][2][u:u+2]
        if i[-1] in 'ER' or j[-1] in 'ER' or TX[j][0] not in 'اٱأآإ':continue
        s=((W[1:]==a)&(W[:-1]==b)).astype(np.uint8);c,l,st,ce=cv2.connectedComponentsWithStats(s,connectivity=8)
        for k in range(1,c):
            x0,y,w=int(st[k][0]),int(st[k][1]),int(st[k][2])
            if w>10 or w<2:continue
            e=y;i0,j0=x0,x0+w-1;g=0
            while e>0:
                q=np.nonzero(W[e,max(0,i0-1):j0+2]==b)[0]
                if not len(q):break
                i0,j0=max(0,i0-1)+int(q[0]),max(0,i0-1)+int(q[-1])
                while W[e,j0+1]==b:j0+=1
                while W[e,i0-1]==b:i0-=1
                if j0-i0>9:break
                e-=1;g+=1
            if g>=12:v.append((g,)+cut(W,x0,y-8,a,b,f'{p}.{n}.{u} h{g}{"w" if j0-i0>9 else ""}'))
    return v
if __name__=='__main__':
    with Pool(5) as P:v=[a for r in P.imap(one,range(1,522),4) for a in r]
    v.sort(key=lambda a:a[0]);import collections;print(len(v),sorted(collections.Counter(a[0] for a in v).items()));v=v[:88];o=Image.new('RGB',(11*154,-(-len(v)//11)*140),'white');d=ImageDraw.Draw(o)
    for i,(_,h,z) in enumerate(v):X,Y=i%11*154,i//11*140;t=Image.fromarray(z);o.paste(t.resize((t.width*3//2,t.height*3//2)),(X+2,Y+13));d.text((X+2,Y),h,fill=(0,0,200))
    o.save(sys.argv[1]+'.png')
