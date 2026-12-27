"""small signs given to the line above although the rest of the same sign (its other dots) went to the line below, and the other way round"""
from borders import *
from pieces import centres
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
def job(p):
    W,K,L,_,_=OW.owner(p,OW.fixes(p));cs=centres(p);z=[]
    for i,s in enumerate(ndi.find_objects(L.astype(int)),1):
        if s is None:continue
        m=L[s]==i;a=int(m.sum())
        if not 15<=a<=420:continue
        w=W[s][m];w=w[w>0]
        if len(w)==0:continue
        k=K[np.bincount(w).argmax()-1];z.append((i,(s[1].start+s[1].stop)/2,(s[0].start+s[0].stop)/2,a,k))
    o=[]
    for i,x,y,a,k in z:
        if k[0] not in cs:continue
        near=[q for q in z if q[0]!=i and np.hypot(q[1]-x,(q[2]-y))<17];dy=y-cs[k[0]]
        far=[q for q in near if q[4][0]!=k[0]]
        if a<=230 and far and len(far)==len(near):o.append((p,i,round(x),round(y),a,k,round(dy),far[0][4]))
        elif not -100<dy<62:o.append((p,i,round(x),round(y),a,k,round(dy),None))
    return o
if __name__=='__main__':
    OW.load_marks()
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:o=[x for v in ex.map(job,range(1,522),chunksize=5) for x in v]
    print(len(o));json.dump(o,open(H+'sib.json','w'),default=int)
    from PIL import Image,ImageDraw
    C=10;im=Image.new('RGB',(C*154,((len(o)+C-1)//C)*118),(90,90,90));d=ImageDraw.Draw(im);lp=0
    for j,(p,i,x,y,a,k,dy,f) in enumerate(o):
        if p!=lp:W,K,L,_,_=OW.owner(p,OW.fixes(p));lp=p
        x0=max(0,x-75);y0=max(0,y-52);Z=W[y0:y0+104,x0:x0+150];l=L[y0:y0+104,x0:x0+150];t=np.full((104,150,3),255,np.uint8);S=t[:Z.shape[0],:Z.shape[1]];S[Z>0]=(150,150,150)
        for q,kk in enumerate(K):
            if kk[0]==k[0]:S[Z==q+1]=(0,150,0) if kk==k else (120,190,120)
        S[l==i]=(230,0,0);X,Y=j%C*154,j//C*118;im.paste(Image.fromarray(t),(X,Y+12));d.text((X+2,Y),f'{p}.{k[0]}.{k[1]} #{i}',fill='yellow')
    im.save('sib.png');print(im.size)
