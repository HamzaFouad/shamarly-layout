"""signs that stand outside the letters of their own word and well inside the letters of a neighbour (same line), by the picture alone; tiles G0.png.."""
from borders import *
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
from pieces import centres
def job(p):
    W,K,L,_,_=OW.owner(p,OW.fixes(p));cs=centres(p);sl=ndi.find_objects(L.astype(int));P=[];col={}
    for i,s in enumerate(sl,1):
        if s is None:continue
        m=L[s]==i;w=W[s][m];w=w[w>0]
        if len(w)<12:continue
        k=K[np.bincount(w).argmax()-1]
        if k[1]<0 or k[0] not in cs:continue
        a=int(m.sum());h=s[0].stop-s[0].start;wd=s[1].stop-s[1].start;cy=(s[0].start+s[0].stop)/2-cs[k[0]]
        big=a>=300 or (h>=30 and a>=170)
        P.append((i,k,s[1].start,s[1].stop,s[0].start,s[0].stop,a,cy,big))
        if big:col.setdefault(k,[]).append((s[1].start,s[1].stop))
    def out(k,x):      # how far x is from the letters of word k (0: inside)
        return min([max(0,a-x,x-b) for a,b in col.get(k,[])] or [999])
    def deep(k,x):return max([min(x-a,b-x) for a,b in col.get(k,[])] or [-999])
    o=[]
    for i,k,x0,x1,y0,y1,a,cy,big in P:
        if big:continue
        x=(x0+x1)/2;own=out(k,x)
        if own<7:continue
        for u in(k[1]-1,k[1]+1):
            q=(k[0],u);dp=deep(q,x)
            if q in col and dp>5 and own+dp>16:
                v=own+min(dp,20);cx=int(x);yy=int((y0+y1)/2);X0=max(0,cx-68);Y0=max(0,int(cs[k[0]])-62 if abs(cy)<62 else yy-50);Z=W[Y0:Y0+100,X0:X0+136];l=L[Y0:Y0+100,X0:X0+136];im=np.full((100,136,3),255,np.uint8);S=im[:Z.shape[0],:Z.shape[1]];S[Z>0]=(190,190,190)
                for z,kk in enumerate(K):
                    if kk==k:S[Z==z+1]=(0,150,0)
                    elif kk==q:S[Z==z+1]=(60,110,235)
                S[l==i]=(230,0,0);o.append((v,p,k,q,i,im));break
    return o
if __name__=='__main__':
    OW.load_marks()
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:o=[x for v in ex.map(job,range(1,522),chunksize=5) for x in v]
    o.sort(key=lambda x:-x[0]);print(len(o),[round(o[i][0]) for i in range(0,len(o),200)]);json.dump([[x[1],x[2],x[3],int(x[4])] for x in o],open(H+'signg.json','w'),default=int)
    N=176;C=11
    for z in range(0,len(o),N):
        q=o[z:z+N];im=Image.new('RGB',(C*140,((len(q)+C-1)//C)*114),(90,90,90));d=ImageDraw.Draw(im)
        for j,x in enumerate(q):X,Y=j%C*140,j//C*114;im.paste(Image.fromarray(x[5]),(X,Y+12));d.text((X+2,Y),f'{x[1]}.{x[2][0]}.{x[2][1]}>{x[3][1]}#{x[4]}',fill='yellow')
        im.save(H+f'G{z//N}.png')
