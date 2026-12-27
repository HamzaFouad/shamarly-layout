"""every place where the ink of two words touches: large tiles, to see if the cut is right. seams.py PREFIX"""
import sys;P_=sys.argv[1];from base import *;import owner as OW,multiprocessing as mp
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
C_=np.array([[255,255,255],[215,0,0],[0,140,0],[0,60,230],[215,125,0],[170,0,170],[0,140,140]],np.uint8)
def job(p):
    OW.load_marks();W,K,L,_,_=OW.owner(p);A=[]
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        a=W[:W.shape[0]-dy,max(0,-dx):W.shape[1]-max(0,dx)];b=W[dy:,max(0,dx):W.shape[1]+min(0,dx)];ys,xs=np.nonzero((a>0)&(b>0)&(a!=b))
        for y,x in zip(ys.tolist(),xs.tolist()):A.append((min(a[y,x],b[y,x]),max(a[y,x],b[y,x]),x+max(0,-dx),y))
    g=collections.defaultdict(list)
    for a,b,x,y in A:
        for q in g[(a,b)]:
            if abs(q[0][0]-x)<30 and abs(q[0][1]-y)<30:q.append((x,y));break
        else:g[(a,b)].append([(x,y)])
    lut=np.array([0]+[1+(k[1]+3*k[0])%6 for k in K]);o=[]
    for (a,b),v in g.items():
        for q in v:
            X,Y=np.mean(q,0).astype(int);Y0,X0=max(0,Y-45),max(0,X-60);w=W[Y0:Y0+90,X0:X0+120];z=C_[lut[w]];z[(w>0)&(w!=a)&(w!=b)]=(205,205,205);o.append((p,K[a-1],K[b-1],int(X),int(Y),len(q),z))
    return o
if __name__=='__main__':
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:o=[a for r in ex.map(job,range(1,522),chunksize=6) for a in r]
    print(len(o));json.dump([[a[0],list(map(int,a[1])),list(map(int,a[2])),a[3],a[4],a[5]] for a in o],open(H+'seams.json','w'));cs,rs=11,12;per=cs*rs
    for s in range(0,len(o),per):
        im=Image.new('RGB',(cs*172,rs*140),'white');d=ImageDraw.Draw(im)
        for i,(p,a,b,X,Y,n,z) in enumerate(o[s:s+per]):x,y=i%cs*172,i//cs*140;z=Image.fromarray(z);im.paste(z.resize((int(z.width*1.4),int(z.height*1.4)),0),(x+2,y+13));d.text((x+2,y+1),f'{s+i} {p}.{a[0]}.{min(a[1],b[1])}',fill=(0,0,0));d.rectangle((x,y,x+171,y+139),outline=(170,170,170))
        im.save(f'{P_}{s//per:02d}.png')
