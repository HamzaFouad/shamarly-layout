"""a sign of one word that touches a letter of its neighbour: cut it off, so that marks.py can give it to its own word. Run after marks.py, then run marks.py again"""
from split import *
import marks as MK
from PIL import Image,ImageDraw
SOFT={'hz','zo','ws','hb','kk','po','2o','2u','3o','syo','1a','1b','2a','2b','3a','sn','mm','sw','sy','al','md'};MINA={'fa':60,'ka':60,'da':80,'su':60,'sh':80,'ft':100,'kt':100,'dt':120}
def job(p):
    R,O,M=D[0][p],D[1][p],D[2][p];st,body,nt=BD[p];st=dict(st);cs=centres(p);L=None;o=[];nx=max(st)+1;rec=collections.defaultdict(list)
    for i,j,c in R:
        if i>=0 and j>=0:rec[O[i][2]].append(M[j][2]-O[i][5])
    for i,j,c in R:
        if i<0 or j>=0 or O[i][2] not in MINA or O[i][1]<0:continue
        n,u,t,x,sd,cy,cx=O[i];y=cy+GEO.get((t,cx[0]),GEO[(t,)])[1];x+=GEO.get((t,cx[0]),GEO[(t,)])[0]
        if L is None:L=np.load(H+f'lab/{p:03d}.npz')['L'].astype(np.int32)
        y0,y1,x0,x1=int(max(0,y-22)),int(y+23),int(max(0,x-32)),int(x+33);ids=[k for k in np.unique(L[y0:y1,x0:x1]).tolist() if k in body and body[k][:2]!=(n,u) and body[k][1]>=0 and (p,body[k][0]) in LAY and LAY[(p,body[k][0])][2][body[k][1]][-1] not in 'ER' and (body[k][0]!=n or abs(body[k][1]-u)==1)]
        best=None
        for k in ids:
            a,b,w,h=st[k][:4];m=L[b:b+h,a:a+w]==k;tok=TK[(p,body[k][0])][body[k][2]][1];one=body[k][3]-body[k][2]==1
            if (~m).all():continue
            for dd,A,B in necks(m,14):
                if A.sum()<B.sum():A,B=B,A
                s=B.sum()
                if not MINA[t]<=s<=420 or A.sum()<150:continue
                yy,xx=np.nonzero(B)
                if t=='da' and tok in('ا','أ','ٱ','إ') and xx.mean()<np.nonzero(A)[1].mean()+6:continue
                if np.ptp(yy)>42 or np.ptp(xx)>62:continue
                px,py=a+(xx.min()+xx.max())/2-x,b+(yy.min()+yy.max())/2-y
                if abs(px)>30 or abs(py)>20:continue
                v=dd+abs(px)/5+abs(py)/3+(6 if s<90 else 0)
                if best is None or v<best[0]:best=(v,k,A,B,a,b,tok,dd)
        if best:
            v,k,A,B,a,b,tok,dd=best
            if (L[b:b+A.shape[0],a:a+A.shape[1]][A]!=k).any() or not (L[b:b+A.shape[0],a:a+A.shape[1]][B]==k).all():continue
            if APPLY and '%d.%d.%d.%s'%(p,n,u,t) not in GOOD:continue
            q=(p,n,u,t,round(float(v),1),tok,cx[0]);im=np.full(A.shape+(3,),255,np.uint8);im[A]=(90,90,90);im[B]=(220,0,0);o.append((q,im))
            if APPLY:
                L[b:b+A.shape[0],a:a+A.shape[1]][B]=nx
                for a_,z_ in((nx,B),(k,A)):ys,xs=np.nonzero(z_);st[a_]=(int(a+xs.min()),int(b+ys.min()),int(np.ptp(xs)+1),int(np.ptp(ys)+1),int(len(xs)))
                nx+=1
    if APPLY and o:np.savez_compressed(H+f'lab/{p:03d}.npz',L=L.astype(np.uint16))
    return p,st,o
if __name__=='__main__':
    APPLY=sys.argv[1]=='apply';D=pickle.load(open(H+'marks.pkl','rb'));BD=pickle.load(open(H+'body.pkl','rb'));GOOD=set(json.load(open(H+'signcut.json'))) if APPLY else set();r=collections.defaultdict(list)
    for p in range(1,522):
        for i,j,c in D[0][p]:
            if i>=0 and j>=0 and c<3:o=D[1][p][i];m=D[2][p][j];r[(o[2],)].append((m[1]-o[3],m[2]-o[5]));r[(o[2],o[6][0])].append((m[1]-o[3],m[2]-o[5]))
    GEO={k:tuple(np.median(v,0)) for k,v in r.items() if len(v)>=20 or len(k)==1}
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:o=list(ex.map(job,range(1,522),chunksize=6))
    c=[x for r_ in o for x in r_[2]];print(len(c),collections.Counter(x[0][3] for x in c))
    if APPLY:
        z_=[x for r_ in o for x in r_[2]];im=Image.new('RGB',(12*122,8*132),'white');d=ImageDraw.Draw(im)
        for a,(q,z) in enumerate(z_[:96]):
            z=Image.fromarray(z);f=min(1.6,118/z.width,112/z.height);x,y=a%12*122,a//12*132;im.paste(z.resize((max(1,int(z.width*f)),max(1,int(z.height*f)))),(x+2,y+14));d.text((x+2,y),'%d.%d.%d.%s'%q[:4],fill=(0,0,200))
        im.save(H+'signcut_done.png')
        for p,st,v in o:
            if v:BD[p]=(st,)+tuple(BD[p][1:])
        pickle.dump(BD,open(H+'body.pkl','wb'))
    else:
        c.sort(key=lambda x:x[0][4]);json.dump([x[0] for x in c],open(H+'signcand.json','w'),ensure_ascii=False);cols,rows=16,14
        for s in range(0,len(c),cols*rows):
            im=Image.new('RGB',(cols*96,rows*108),'white');d=ImageDraw.Draw(im)
            for a,(q,z) in enumerate(c[s:s+cols*rows]):
                z=Image.fromarray(z);f=min(.9,92/z.width,82/z.height);z=z.resize((max(1,int(z.width*f)),max(1,int(z.height*f))));x,y=a%cols*96,a//cols*108;im.paste(z,(x+2,y+25));d.text((x+2,y),f'{s+a}',fill=(0,0,200));d.text((x+30,y),q[3],fill=(0,0,0));d.text((x+2,y+12),'%d.%d.%d'%q[:3],fill=(0,0,0))
            im.save(f'sg{s//(cols*rows)}.png')
