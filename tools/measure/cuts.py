"""every place where one ink piece holds two words: cuts.py -> list; tiles K0.png.. ; red = right word, blue = left word, seen in our present cut"""
from borders import *
from pieces import page as PG
from PIL import Image,ImageDraw
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
def job(p):
    W,K,L,_,_=OW.owner(p,OW.fixes(p));l=PG(p)[2];o=[];sl=ndi.find_objects(l.astype(int))
    for i,s in enumerate(sl,1):
        m=(l[s]==i)&(W[s]>0);w=W[s][m]
        if len(w)<200:continue
        c=np.bincount(w);ks=[j for j in np.argsort(-c) if c[j]>=25]
        if len(ks)<2:continue
        ks=[(K[j-1],j) for j in ks];ks.sort()
        for (a,ja),(b,jb) in zip(ks,ks[1:]):
            A=(W[s]==ja)&m;B=(W[s]==jb)&m;e=(cv2.dilate(A.astype(np.uint8),np.ones((5,5),np.uint8))>0)&B;ys,xs=np.nonzero(e)
            if len(xs)==0:continue
            if a[1]<0 and b[1]<0:continue
            cx=int(xs.mean())+s[1].start;cy=int(ys.mean())+s[0].start;w_,h_=150,104;x0=max(0,cx-75);y0=max(0,cy-60);Z=W[y0:y0+h_,x0:x0+w_];im=np.full((h_,w_,3),255,np.uint8);S=im[:Z.shape[0],:Z.shape[1]];S[Z>0]=(175,175,175);S[Z==ja]=(225,0,0);S[Z==jb]=(0,70,230)
            for k,kk in enumerate(K):
                if kk[0]==a[0] and kk in((a[0],a[1]-1),(a[0],b[1]+1)):S[Z==k+1]=(120,150,120)
            o.append((p,a,b,cx,cy,i,im))
    return o
if __name__=='__main__':
    OW.load_marks()
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:o=[x for v in ex.map(job,range(1,522),chunksize=5) for x in v]
    print(len(o),'places');json.dump([x[:6] for x in o],open(H+'cuts.json','w'))
    N=160;C=10
    for z in range(0,len(o),N):
        q=o[z:z+N];im=Image.new('RGB',(C*154,((len(q)+C-1)//C)*118),(90,90,90));d=ImageDraw.Draw(im)
        for j,x in enumerate(q):X,Y=j%C*154,j//C*118;im.paste(Image.fromarray(x[6]),(X,Y+12));d.text((X+2,Y),f'{x[0]}.{x[1][0]}.{x[1][1]}-{x[2][1]}',fill='yellow')
        im.save(H+f'K{z//N}.png')
