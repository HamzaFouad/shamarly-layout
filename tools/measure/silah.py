"""the left end of every word that ends in a small waw or ya with maddah: silah.py PREFIX. blue = the word, orange = next, green = word before"""
import sys,json;from base import *;import owner as OW
from multiprocessing import Pool
from PIL import Image,ImageDraw
J=json.load(open('silah.json'))
def one(p):
    OW.load_marks();W,K,L,_,_=OW.owner(p);v=[]
    for q,n,u,t in J:
        if q!=p:continue
        a=K.index((n,u))+1;ys,xs=np.nonzero(W==a);X=max(0,int(xs.min())-28);Y=max(0,int(ys.min()));w=W[Y:Y+104,X:X+88];z=np.full(w.shape+(3,),255,np.uint8);z[w>0]=205;z[w==a]=(40,90,255)
        for d,c in((1,(250,150,40)),(-1,(0,160,60))):
            if (n,u+d) in K:z[w==K.index((n,u+d))+1]=c
        v.append((f'{p}.{n}.{u}',z))
    return v
if __name__=='__main__':
    with Pool(5) as P:v=[a for r in P.imap(one,sorted({j[0] for j in J}),4) for a in r]
    print(len(v))
    for s in range(0,len(v),108):
        r=v[s:s+108];o=Image.new('RGB',(12*136,-(-len(r)//12)*172),'white');d=ImageDraw.Draw(o)
        for i,(h,z) in enumerate(r):X,Y=i%12*136,i//12*172;t=Image.fromarray(z);o.paste(t.resize((int(t.width*1.5),int(t.height*1.5))),(X+2,Y+13));d.text((X+2,Y),h,fill=(0,0,200));d.rectangle((X,Y,X+135,Y+171),outline=(170,170,170))
        o.save(f'{sys.argv[1]}{s//108}.png')
