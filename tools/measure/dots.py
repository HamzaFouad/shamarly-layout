"""words with a dot too many near a word with a dot too few (after count.py): dots.py OUT"""
import sys;from base import *;import owner as OW
from multiprocessing import Pool
from PIL import Image,ImageDraw
C_=np.array([[255,255,255],[215,0,0],[0,140,0],[0,60,230],[210,120,0],[170,0,170],[0,140,140]],np.uint8)
def lst():
    D={tuple(r[:3]):r[3:] for r in json.load(open(H+'dots.json'))}
    if os.environ.get('TOT'):D={k:[v[0]+v[2],v[1]+v[3],0,0] for k,v in D.items()};tx=lambda k:LAY[k[:2]][2][k[2]];o=set()
    for k,v in D.items():
        i=tx(k)
        if i[-1] in 'ER':continue
        w0=sum('\u06d6'<=c<='\u06dc' for c in TX[i])
        for a,b in((0,1),(2,3)):
            if v[b]<v[a]:continue
            if v[b]>v[a]+(0 if os.environ.get('PS') else (w0 and b==1)) and (w0 or not os.environ.get('PS')):
                for d in(-1,1,-2,2):
                    w=D.get((k[0],k[1],k[2]+d))
                    if w and tx((k[0],k[1],k[2]+d))[-1] not in 'ER' and w[b]<w[a]:o.add((k[0],k[1],min(k[2],k[2]+d),max(k[2],k[2]+d)));break
    return sorted(o)
def one(q):
    p,n,a,b=q;OW.load_marks();W,K,L,_,_=OW.owner(p);m=np.isin(W,[K.index((n,u))+1 for u in range(a,b+1) if (n,u) in K]);y,x=np.nonzero(m);w=W[y.min()-3:y.max()+4,max(0,x.min()-6):x.max()+7];lut=np.array([0]+[1+k[1]%6 if k[0]==n else -1 for k in K]);s=lut[w];return q,np.where(s[...,None]>=0,C_[np.maximum(s,0)],np.uint8(205)).astype(np.uint8)
if __name__=='__main__':
    q=lst()
    with Pool(5) as P:v=P.map(one,q)
    x=y=h=0;o=Image.new('RGB',(1900,6000),'white');d=ImageDraw.Draw(o)
    for q,z in v:
        im=Image.fromarray(z);im=im.resize((im.width*3//2,im.height*3//2))
        if x+im.width>1900:x=0;y+=h+16;h=0
        o.paste(im,(x,y+12));d.text((x,y),'.'.join(map(str,q)),fill=(0,0,200));x+=im.width+14;h=max(h,im.height)
    o.crop((0,0,1900,y+h+14)).save(sys.argv[1]);print(len(v))
