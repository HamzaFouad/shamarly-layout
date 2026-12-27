"""pieces that hold ink of two words: cut them at the neck that fits the letters best. Result per page: label picture and the word of each body piece"""
from align import *
from pieces import page,centres,patch,PW
import multiprocessing as mp
def necks(m,mx=17):
    """short cuts through a mask: list of (length, part A, part B)"""
    m=np.pad(m.astype(np.uint8),2);cn,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);out=[];big=max(range(len(cn)),key=lambda i:len(cn[i]) if hi[0][i][3]<0 else 0)
    C=cn[big][:,0].astype(float)
    def pairs(A,B,same):
        d=np.hypot(A[:,None,0]-B[None,:,0],A[:,None,1]-B[None,:,1])
        if same:
            n=len(A);k=np.abs(np.arange(n)[:,None]-np.arange(n)[None]);k=np.minimum(k,n-k);d[(k<4*d+18)]=99;d[np.tril_indices(n)]=99
        r=[]
        for _ in range(14):
            i,j=np.unravel_index(d.argmin(),d.shape)
            if d[i,j]>mx:break
            r.append((d[i,j],A[i],B[j]));near=(np.hypot(*(A-A[i]).T)<9)[:,None]&(np.hypot(*(B-B[j]).T)<9)[None];d[near]=99
            if same:near=(np.hypot(*(A-B[j]).T)<9)[:,None]&(np.hypot(*(B-A[i]).T)<9)[None];d[near]=99
        return r
    cuts=[(d,[(a,b)]) for d,a,b in pairs(C,C,True)]
    for h in range(len(cn)):
        if hi[0][h][3]==big and len(cn[h])>=8:
            r=pairs(cn[h][:,0].astype(float),C,False)[:5]
            for x in range(len(r)):
                for y in range(x):cuts.append((r[x][0]+r[y][0],[r[x][1:],r[y][1:]]))
    for d,sg in cuts:
        z=m.copy()
        for a,b in sg:
            u=(b-a)/(np.hypot(*(b-a))+1e-6);cv2.line(z,tuple(int(round(v)) for v in a-u*1.5),tuple(int(round(v)) for v in b+u*1.5),0,2)
        k,l,s,c=cv2.connectedComponentsWithStats(z,connectivity=4)
        ids=sorted(range(1,k),key=lambda i:-s[i][4])[:2]
        if len(ids)<2 or s[ids[1]][4]<60:continue
        A,B=(l==ids[0]),(l==ids[1]);da=cv2.distanceTransform((~A).astype(np.uint8),cv2.DIST_L2,5);db=cv2.distanceTransform((~B).astype(np.uint8),cv2.DIST_L2,5);A=(m>0)&(da<=db);B=(m>0)&~A
        out.append((d,A[2:-2,2:-2],B[2:-2,2:-2]))
    return out
def bygiven(m,pts,x,y):
    """cut along a line given by hand (page points); A = the right side"""
    z=m.astype(np.uint8);cv2.polylines(z,[np.array([[a-x,b-y] for a,b in pts],np.int32)],False,0,2);k,l,s,c=cv2.connectedComponentsWithStats(z,connectivity=4);q=np.array(pts,float);A=np.zeros(m.shape,bool);B=np.zeros(m.shape,bool)
    for i in range(1,k):
        cx,cy=c[i][0]+x,c[i][1]+y;j=int(np.hypot(q[:,0]-cx,q[:,1]-cy).argmin());bx=np.interp(cy,*zip(*sorted((b,a) for a,b in pts)));(A if cx>bx else B)[l==i]=True
    da=cv2.distanceTransform((~A).astype(np.uint8),cv2.DIST_L2,5);db=cv2.distanceTransform((~B).astype(np.uint8),cv2.DIST_L2,5);return 0,m&(da<=db),m&(da>db)
def pf(M,Xv):
    A,b=M;z=(Xv.astype(np.float32)@A+b)*.6;m=z.max();return z-(m+np.log(np.exp(z-m).sum()))
FOOT=[11]   # where the foot of a free alef stands under the middle of the row (measured below)
def plain(m,x,y,cy,first):
    """two frequent touches with a fixed place: a free alef standing on the tip of the word before; the long tail of fa-ya running back under it"""
    h,w=m.shape
    if first=='فى':
        on=False
        for c in range(w):
            r=np.flatnonzero(m[:,c]);one=len(r)>0 and r[-1]-r[0]+1<=13 and len(r)==r[-1]-r[0]+1
            if one and c>12:on=True
            elif on and c-st0>10:return [[x+c-2,y+int(last[0])-3],[x+c-2,y+int(last[-1])+3]]
            else:on=False
            if one:
                if not on or 'st0' not in locals() or not prev:st0=c
                last=r
            prev=one
        return None
    f=int(cy+FOOT[0]-y)
    if not 20<f<h-3:return None
    r=np.flatnonzero(m[f]);
    if len(r)==0:return None
    e=r[0]
    while e+1<w and m[f,e+1]:e+=1
    if e-r[0]+1>17:return None
    return [[x+int(r[0])-3,y+f+1],[x+int(e)+3,y+f-1]]
def cutpiece(d,L,st,i,cy,toks,models,W,nx,given=None):
    """toks: letter groups with their word; returns [(word,label)]"""
    ws=sorted({u for u,_ in toks});res=[];cur=i;M1,M2=models;sc=[]
    for w in ws[:-1]:
        r=[x for u,x in toks if u==w];lft=[x for u,x in toks if u>w];x,y,ww,h=st[cur][:4];m=L[y:y+h,x:x+ww]==cur;best=None;eR=sum(W[v] for v in r);eL=sum(W[v] for v in lft);tot=eR+eL
        gv=given.pop(0) if given else None
        if gv is None and len(ws)==2 and (toks_alef(lft) or lft==['فى']):
            gv=plain(m,x,y,cy,lft[0])
            if gv is not None:
                _,A,B=bygiven(m,gv,x,y)
                if A.sum()<90 or B.sum()<90 or cv2.connectedComponents(B.astype(np.uint8))[0]!=2:gv=None
        for dd,A,B in (necks(m) if gv is None else [bygiven(m,gv,x,y)]):
            for R_,L_ in((A,B),(B,A)):
                xr=np.flatnonzero(R_.any(0));xl=np.flatnonzero(L_.any(0))
                if xr.mean()<=xl.mean() and xr[-1]<=xl[-1]:continue
                S=L.copy() if 0 else None
                def pt(msk):
                    ys,xs=np.nonzero(msk);X0,Y0=max(0,x-60),max(0,y-150);sub=np.zeros((min(d.shape[0],y+h+150)-Y0,min(d.shape[1],x+ww+60)-X0),np.int32);sub[y-Y0:y-Y0+h,x-X0:x-X0+ww][msk]=1
                    bb=(xs.min()+x-X0,ys.min()+y-Y0,xs.max()-xs.min()+1,ys.max()-ys.min()+1);return patch(d[Y0:Y0+sub.shape[0],X0:X0+sub.shape[1]],sub,1,[None,bb],cy-Y0)
                a=pt(R_);b=pt(L_);v=-pf(M2,a[1])[LI[lc(r[-1])]]-pf(M1,b[0])[FI[fc(lft[0])]]-.5*pf(M1,a[0])[FI[fc(r[0])]]-.5*pf(M2,b[1])[LI[lc(lft[-1])]]
                al_=toks_alef(lft);fy_=lft==['فى'];hl=0 if not al_ else .1*max(0,50-int(np.ptp(np.flatnonzero(L_.any(1)))));v=float(v)+hl+.25*dd+1.2*np.log1p(((xr[-1]-xr[0]-eR)/(8+.25*eR))**2)+(0 if fy_ else 1.2*np.log1p(((xl[-1]-xl[0]-eL)/(8+.25*eL))**2))+(.2*max(0,xr[-1]-xr[0]-eR-4) if fy_ else 0)
                if best is None or v<best[0]:best=(v,R_,L_,dd)
        if best is None:return None
        v,R_,L_,dd=best;nw=nx[0];nx[0]+=2;L[y:y+h,x:x+ww][R_]=nw;L[y:y+h,x:x+ww][L_]=nw+1
        for k,msk in((nw,R_),(nw+1,L_)):
            ys,xs=np.nonzero(msk);st[k]=(int(x+xs.min()),int(y+ys.min()),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1),int(len(xs)))
        res.append((w,nw));cur=nw+1;sc.append(round(v,1))
    res.append((ws[-1],cur));return res,sc
def job(p):
    al,models,W=GG['x'];al=dict(al);HF=GG['hand']
    for q in HF['lines']:
        if q[0]==p:G['fx']=HF['lines'];_,v,m=dp(q);al[q]=(v,m)
    g,d,l,s,c=page(p);L=l.astype(np.int32);st={i:tuple(map(int,s[i])) for i in range(1,len(s))};nx=[len(s)+1];cs=centres(p);W_=[g.shape[1]];SO=set(GG['ok'].get(str(p),[]));body={};note=[];pre={};gone=set()
    tgt={}
    for i,pts,*to in HF['pre'].get(p,[]):      # a piece that touches another: cut it, the smaller part becomes a new piece; "to" names the word of the right and of the left part
        x,y,ww,h=st[i][:4];_,A,B=bygiven(L[y:y+h,x:x+ww]==i,pts,x,y);sw=A.sum()>=B.sum();S_,G_=(B,A) if sw else (A,B);k=nx[0];nx[0]+=1;L[y:y+h,x:x+ww][S_]=k
        assert S_.any() and G_.any(),(p,i,'cut found nothing')
        for v,z_ in((k,S_),(i,G_)):ys,xs=np.nonzero(z_);st[v]=(int(x+xs.min()),int(y+ys.min()),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1),int(len(xs)))
        if to:
            r_,l_=to[0]
            if r_:tgt[i if sw else k]=r_
            if l_:tgt[k if sw else i]=l_
    for X,Y,n,r_,l_ in HF['cutpt'].get(p,[]):  # the same, the place given by one point: the neck nearest to it
        i=at(L,X,Y,st,300);x,y,ww,h=st[i][:4];m=L[y:y+h,x:x+ww]==i;best=None
        for dd,A,B in necks(m,26):
            k3=np.ones((3,3),np.uint8);e=(cv2.dilate(A.astype(np.uint8),k3)>0)&B;ys,xs=np.nonzero(e)
            if len(xs)==0:continue
            v=np.hypot(xs.mean()+x-X,ys.mean()+y-Y)+.4*dd
            if best is None or v<best[0]:best=(v,A,B)
        if not(best and best[0]<16):print('CPERR',p,X,Y,i,st[i],best and best[0]);continue
        _,A,B=best
        if np.nonzero(A)[1].mean()<np.nonzero(B)[1].mean():A,B=B,A
        k=nx[0];nx[0]+=1;L[y:y+h,x:x+ww][B]=k
        for v,z_ in((i,A),(k,B)):ys,xs=np.nonzero(z_);st[v]=(int(x+xs.min()),int(y+ys.min()),int(np.ptp(xs)+1),int(np.ptp(ys)+1),int(len(xs)))
        tgt[i]=(n,r_);tgt[k]=(n,l_)
    small_={}
    for X,Y,n,u in HF['fixpt'].get(p,[]):
        i=at(L,X,Y,st,20);small_[i]=(n,u)
        if u is not None and st[i][4]>=170:tgt[i]=(n,u)
        elif i in tgt:tgt.pop(i)
    for n in range(1,16):
        q=(p,n)
        if q not in al or LAY[q][0]!='text':continue
        t=TK[q];co=cost(q,al[q][1])
        for (a,b,cc),z in zip(al[q][1],co):
            us=sorted({t[k][0] for k in range(a,b)})
            if cc and b==a+1 and len(cc)==1 and a and t[a-1][0]!=us[0] and toks_alef([t[a][1]]) and q not in HF['lines'] and z>13 and (cc[0][4]<34 or cc[0][3]>30 or z>22):
                # not an alef at all: it was a sign. The alef itself hangs on the tip of the word before
                pr_=[x for aa,bb,c2 in al[q][1] if bb==a and c2 for x in c2[-1:]];gv=None
                if pr_ and t[a-1][1][-1:] not in 'اأٱإآدذرزوE' and pr_[0][8] not in gone:
                    x=pr_[0];i_=x[8] if x[8] in st else None
                    if i_ is not None:x,y,ww,h=st[i_][:4];gv=plain(L[y:y+h,x:x+ww]==i_,x,y,cs[n],'ا')
                if gv is not None:
                    _,A,B=bygiven(L[y:y+h,x:x+ww]==i_,gv,x,y);ys,xs=np.nonzero(B)
                    if len(ys)>=110 and np.ptp(ys)>=32 and np.ptp(xs)<=44 and A.sum()>=120 and cv2.connectedComponents(B.astype(np.uint8))[0]==2:
                        k=nx[0];nx[0]+=1;L[y:y+h,x:x+ww][B]=k
                        for a_,z_ in((k,B),(i_,A)):ys,xs=np.nonzero(z_);st[a_]=(int(x+xs.min()),int(y+ys.min()),int(np.ptp(xs)+1),int(np.ptp(ys)+1),int(len(xs)))
                        body[k]=(n,us[0],a,b,9);note.append((n,us[0],'alef2',t[a][1],k));continue
                note.append((n,us[0],'noalef',t[a][1],round(float(z),1)))
            if not cc:
                # a missing first group may hang on the word before, a missing last group on the word after
                u=us[0];ok=False;po=HF['post'].get(q)
                if po and po[1]==u:
                    i=po[0];x,y,ww,h=st[i][:4];_,A,B=bygiven(L[y:y+h,x:x+ww]==i,po[2],x,y);k=nx[0];nx[0]+=1;L[y:y+h,x:x+ww][A]=k
                    for v,z_ in((k,A),(i,B)):ys,xs=np.nonzero(z_);st[v]=(int(x+xs.min()),int(y+ys.min()),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1),int(len(xs)))
                    body[k]=(n,u,a,b,0);continue
                for nb,side in(((a-1),-1),(b,1)):
                    if q not in HF['lines'] and t[a][1] not in SEP and 0<=nb<len(t) and t[nb][0]!=u and t[nb][1]!='E':
                        e=[(i,v) for i,v in body.items() if v[0]==n and v[2]<=nb<v[3]] if side<0 else [(x[8],(n,t[nb][0],aa,bb,0)) for aa,bb,c2 in al[q][1] if aa==nb and c2 and len({t[k][0] for k in range(aa,bb)})==1 for x in c2[:1]]
                        if len(e)!=1:continue
                        i,v=e[0];tk=[t[k] for k in range(v[2],v[3])];sv=dict(st);S_=L.copy()
                        r=cutpiece(d,L,st,i,cs[n],tk+[t[a]] if side<0 else [t[a]]+tk,models,W,nx)
                        if r is None:continue
                        note.append((n,u,'freed',t[a][1],max(r[1])));ok=True;body.pop(i,None);pre[(n,v[1])]=1
                        for uu,ii in r[0]:body[ii]=(n,uu)+((a,b) if uu==u else (v[2],v[3]))+(max(r[1]),)
                        gone.add(i);break
                if not ok:note.append((n,u,'missing',t[a][1],0))
            elif len(us)==1:
                for x in cc:
                    if x[8] not in gone:body[x[8]]=(n,us[0],a,b,round(z,1))
                if z>16:note.append((n,us[0],'bad','+'.join(t[k][1] for k in range(a,b)),round(z,1)))
            else:
                i_=cc[0][8];done_=False
                if i_ in tgt:continue
                if q not in HF['lines']:
                    for side,u_ in((1,us[0]),(-1,us[-1])):
                        tk_=[k for k in range(a,b) if t[k][0]==u_]
                        if len(us)==2 and len(tk_)==1 and t[tk_[0]][1] in SEP:
                            used={x[8] for a2,b2,c2 in al[q][1] for x in c2};j=lonely(st,used|set(body),t[tk_[0]][1],i_,side,cs[n],SO)
                            if j:
                                o_=[u for u in us if u!=u_][0];ks=[k for k in range(a,b) if t[k][0]==o_];body[i_]=(n,o_,ks[0],ks[-1]+1,8);body[j]=(n,u_,tk_[0],tk_[0]+1,8);note.append((n,u_,'found',t[tk_[0]][1],j));done_=True;break
                if done_:continue
                r=cutpiece(d,L,st,cc[0][8],cs[n],[t[k] for k in range(a,b)],models,W,nx,[list(v) for v in HF['cuts'].get((p,cc[0][8]),[])] or None)
                if r is None:note.append((n,us[0],'uncut','+'.join(t[k][1] for k in range(a,b)),0));body[cc[0][8]]=(n,us[0],a,b,99);continue
                for u,i in r[0]:
                    ks=[k for k in range(a,b) if t[k][0]==u];body[i]=(n,u,ks[0],ks[-1]+1,max(r[1]))
                note.append((n,us[0],'cut','+'.join(t[k][1] for k in range(a,b)),max(r[1])))
    # the alef of the next word stands on the tip of the word before, and the match had joined it to its own next letters
    for i,v in list(body.items()):
        q=(p,v[0]);t=TK[q]
        if q in HF['lines'] or v[3]-v[2]<2 or t[v[2]][1] not in ('ٱ','ا','أ') or t[v[2]][0]!=v[1] or v[2]==0 or t[v[2]-1][0]==v[1] or t[v[2]-1][1]=='E':continue
        pr=[j for j,z_ in body.items() if z_[0]==v[0] and z_[3]==v[2]]
        if len(pr)!=1 or t[v[2]-1][1][-1:] in 'اأٱإآدذرزوء':continue
        j=pr[0];x,y,w_,h_=st[j][:4];m=L[y:y+h_,x:x+w_]==j;gv=plain(m,x,y,cs[v[0]],'ا')
        if gv is None:continue
        _,A,B=bygiven(m,gv,x,y);ys,xs=np.nonzero(B)
        if len(ys)<110 or np.ptp(ys)<32 or np.ptp(xs)>44 or A.sum()<120 or cv2.connectedComponents(B.astype(np.uint8))[0]!=2:continue
        k=nx[0];nx[0]+=1;L[y:y+h_,x:x+w_][B]=k
        for a_,z_ in((k,B),(j,A)):ys,xs=np.nonzero(z_);st[a_]=(int(x+xs.min()),int(y+ys.min()),int(np.ptp(xs)+1),int(np.ptp(ys)+1),int(len(xs)))
        body[k]=(v[0],v[1],v[2],v[2]+1,9);note.append((v[0],v[1],'alef',t[v[2]][1],k))
    # the same, found by the shape: a tall thin stroke at the left end of the word before
    for i,v in list(body.items()):
        q=(p,v[0]);t=TK[q];k_=v[2]
        if i not in body or q in HF['lines'] or k_==0 or t[k_][1] not in('ٱ','ا','أ','إ') or t[k_][0]!=v[1] or t[k_-1][0]==v[1] or t[k_-1][1][-1:] in 'اأٱإآدذوءERئحخجعغهة' or (p,v[0],v[1]) in NOT_ALEF:continue
        no_=any(x[:3]==(v[0],v[1],'noalef') for x in note);jn=v[3]-k_>=2
        if not(no_ or jn) and t[k_-1][1][-1:] in 'حخجعغفهمكىرز' or any(x[0]==v[0] and x[1]==v[1] and x[2] in('alef','alef2','freed') for x in note):continue
        pr=[j for j,z_ in body.items() if z_[0]==v[0] and z_[3]==k_]
        if len(pr)!=1:continue
        j=pr[0];x,y,w_,h_=st[j][:4];m=L[y:y+h_,x:x+w_]==j;B=stem(m,y,cs[v[0]])
        if B is None:continue
        A=m&~B;k=nx[0];nx[0]+=1;L[y:y+h_,x:x+w_][B]=k
        for a_,z_ in((k,B),(j,A)):ys,xs=np.nonzero(z_);st[a_]=(int(x+xs.min()),int(y+ys.min()),int(np.ptp(xs)+1),int(np.ptp(ys)+1),int(len(xs)))
        if not jn and (no_ or st[i][3]<34):body.pop(i)
        body[k]=(v[0],v[1],k_,k_+1,9);note.append((v[0],v[1],'alef',t[k_][1],k))
    # a free hamza that was missed, or whose match was a tanween
    for n in cs:
        q=(p,n)
        if q not in al or LAY[q][0]!='text':continue
        t=TK[q]
        for k,(u,x) in enumerate(t):
            if x!='ء':continue
            now=[i for i,v in body.items() if v[0]==n and v[2]<=k<v[3]]
            if now and not(len(now)==1 and body[now[0]][3]-body[now[0]][2]==1 and body[now[0]][4]>7):continue
            r_=[st[i][0] for i,v in body.items() if v[0]==n and v[3]==k and i not in now];l_=[st[i][0]+st[i][2] for i,v in body.items() if v[0]==n and v[2]==k+1 and i not in now]
            if not r_ and not l_:continue
            hi_=min(r_) if r_ else max(l_)+46;lo_=max(l_) if l_ else hi_-46;hi_=max(hi_,lo_+16);best=None
            for i,(X,Y,w_,h_,a_) in st.items():
                if i in body and i not in now or i in SO or not 13<=w_<=26 or not 14<=h_<=22 or not 95<=a_<=250:continue
                cx=X+w_/2;dy_=Y+h_/2-cs[n]
                if not -18<=dy_<=8 or not lo_-14<=cx<=hi_+14 or not (L[Y:Y+h_,X:X+w_]==i).any():continue
                v_=abs(cx-(hi_+lo_)/2)/2+abs(dy_+3)
                if best is None or v_<best[0]:best=(v_,i)
            if best and best[1] not in now:
                for i in now:body.pop(i)
                body[best[1]]=(n,u,k,k+1,9);note.append((n,u,'hamza','ء',best[1]))
    # free pieces that look like a letter: to the word that still misses a letter group there, else to the one whose match had to join two groups
    rg_=[st[i] for i,v in body.items() if v[0] in cs and (p,v[0]) in TK and TK[(p,v[0])][v[2]][1]=='E'];pres=set(np.unique(L).tolist())
    for i in sorted(pres-{0}-set(body)):
        x,y,w_,h_,a_=st[i]
        if i in SO or h_<20 or a_<90 or w_<9 or any(g_[0]<=x and x+w_<=g_[0]+g_[2] and g_[1]<=y and y+h_<=g_[1]+g_[3] for g_ in rg_):continue
        n=min(cs,key=lambda k:abs(cs[k]-y-h_/2));q=(p,n);dy_=y+h_/2-cs[n]
        if q not in al or LAY[q][0]!='text' or not -20<dy_<42:continue
        t=TK[q];cx=x+w_/2;bo=sorted(((v[2],v[3],st[j][0],st[j][0]+st[j][2],v[1]) for j,v in body.items() if v[0]==n),key=lambda v:-(v[2]+v[3]));best=None
        for note_ in note:
            if note_[0]==n and note_[2]=='missing':
                ks=[k for k,z_ in enumerate(t) if z_[0]==note_[1] and z_[1]==note_[3]]
                for k in ks:
                    if any(v[0]<=k<v[1] for v in bo):continue
                    r_=[v for v in bo if v[1]<=k];l_=[v for v in bo if v[0]>k];hi_=r_[-1][2] if r_ else W_[0]
                    lo_=l_[0][3] if l_ else 0;d_=max(0,cx-hi_-12,lo_-cx-12);need=80 if note_[3]=='ء' else 130
                    if d_<30 and a_>=need and (best is None or d_<best[0]):best=(d_,note_[1],k,k+1,'found')
        if best is None and a_>=170:
            for v in bo:
                if v[1]-v[0]>1 and all(t[k][0]==v[4] for k in range(v[0],v[1])):
                    d_=max(0,v[2]-cx-28,cx-v[3]-28)
                    if d_==0 and (best is None or abs(cx-(v[2]+v[3])/2)<best[0]):best=(abs(cx-(v[2]+v[3])/2),v[4],v[0],v[1],'joined')
        if best:body[i]=(n,best[1],best[2],best[3],9);note.append((n,best[1],best[4],t[best[2]][1],i))
    for q,v in HF['lines'].items():
        if q[0]==p:
            for i,us in v.items():
                if len(us)==1 and i in st:
                    u=next(iter(us));ks=[k for k,x in enumerate(TK[q]) if x[0]==u]
                    if body.get(i,(0,0))[:2]!=(q[1],u) and ks:body[i]=(q[1],u,ks[0],ks[-1]+1,0)
    for i,(n,u) in tgt.items():
        ks=[k for k,x in enumerate(TK[(p,n)]) if x[0]==u];body[i]=(n,u,ks[0],ks[-1]+1,0)
    return p,L.astype(np.uint16),st,body,note,small_
def stem(m,y,cy):
    """a tall thin stroke standing at the left end of a piece: mask of it, or None"""
    h,w=m.shape;best=None;f0=int(cy+11-y)
    for f in range(max(24,f0-26),min(h-3,f0+13)):
        r=np.flatnonzero(m[f])
        if len(r)==0:continue
        e=r[0]
        while e+1<w and m[f,e+1]:e+=1
        if e-r[0]+1>17:continue
        z=m.astype(np.uint8);z[f+1,max(0,r[0]-3):e+4]=0;z[f,max(0,r[0]-3):e+4]=0;k,l,s,c=cv2.connectedComponentsWithStats(z,connectivity=4)
        a,b=l[f-1,r[0]:e+1],None;ids=[i for i in np.unique(a) if i]
        if len(ids)!=1:continue
        B=l==ids[0];A=m&~B;ys,xs=np.nonzero(B)
        if ys.max()>f or len(ys)<110 or np.ptp(ys)<33 or np.ptp(xs)>44 or A.sum()<120:continue
        yy=ys>ys.min()+np.ptp(ys)*.33
        if np.ptp(xs[yy])>17 or np.median(np.bincount(ys[yy]-ys[yy].min()))>10 or ys[yy].size/(np.ptp(ys[yy])+1)>11:continue
        xa=np.flatnonzero(A.any(0));lowx=np.nonzero(B[f-8:f])[1]
        if len(lowx)==0 or (np.abs(xa-lowx.mean())<1e9).sum()==0 or lowx.mean()-xa[0]>14:continue      # must stand at the left end
        v=(int(np.ptp(ys))-3*max(0,(e-r[0]+1)-9),f)
        if best is None or v>best[0]:best=(v,B)
    return None if best is None else best[1]
NOT_ALEF={(332,14,1)}   # looked at: that stroke belongs to the word before
GG={}
def toks_alef(l):return len(l)==1 and l[0] in ('ا','أ','ٱ','إ','آ')
def at(L,X,Y,st,amin):
    """the piece at (or nearest to) a point"""
    r=12;y0,x0=max(0,Y-r),max(0,X-r);z=L[y0:Y+r+1,x0:X+r+1];ys,xs=np.nonzero(z);d=np.hypot(xs+x0-X,ys+y0-Y)
    for j in np.argsort(d):
        i=int(z[ys[j],xs[j]])
        if st[i][4]>=amin:return i
    raise ValueError((X,Y,'no piece here'))
def lonely(st,used,tk,i,side,cy,ok):
    """a free small piece at that side of piece i that can be the small letter"""
    x,y,w,h,a=st[i]
    for j,(X,Y,W,H,A) in st.items():
        if j==i or j in used or j in ok or A<(85 if tk=='ء' else 130) or A>520 or H<18 or W<9 or W>70:continue
        if not -20<Y+H/2-cy<42:continue
        c=X+W/2
        if (x+w-8<c<x+w+45) if side>0 else (x-45<c<x+8):return j
SEP={'ء','ه','ة','د','ذ','ر','ز','و','ن','ح','م'}
def hand():
    h=json.load(open(H+'hand.json')) if os.path.exists(H+'hand.json') else {'lines':{},'cuts':{},'post':{},'pre':{}}
    pt={int(p):v for p,v in h.get('cutpt',{}).items()},{int(p):v for p,v in h.get('fixpt',{}).items()}
    return {'lines':{tuple(map(int,k.split('.'))):{int(i):set(u) for i,u in v.items()} for k,v in h['lines'].items()},'cuts':{tuple(map(int,k.split('.'))):v for k,v in h['cuts'].items()},'post':{tuple(map(int,k.split('.'))):v for k,v in h.get('post',{}).items()},'pre':{int(k):v for k,v in h.get('pre',{}).items()},'cutpt':pt[0],'fixpt':pt[1]}
def models():
    if os.path.exists(H+'models.pkl') and os.path.getmtime(H+'models.pkl')>os.path.getmtime(H+'align.pkl'):return pickle.load(open(H+'models.pkl','rb'))
    X=np.array(np.load(H+'patch.npy'));al,G_=pickle.load(open(H+'align.pkl','rb'));per={q:v/len(TK[q]) for q,(v,m) in al.items()};cut=np.quantile(list(per.values()),.95)
    pr={q:[x for x in m if x[2]] for q,(v,m) in al.items() if per[q]<=cut and all(x[2] for x in m)};F=[];L_=[];iF=[];iL=[]
    for q,m in pr.items():
        t=TK[q]
        for a,b,cc in m:iF.append(cc[0][9]);F.append(FI[fc(t[a][1])]);iL.append(cc[-1][9]);L_.append(LI[lc(t[b-1][1])])
    sf=pickle.load(open(H+'soft.pkl','rb'))[.35] if os.path.exists(H+'soft.pkl') else {}
    for z,d in (json.load(open(H+'softdiff.json')) if sf else []):
        if any(None not in v[:2] for v in d.values()):q=tuple(map(int,z.split('.')));al[q]=sf[q]
    o=(al,(lda(X[iF,0].astype(np.float32),np.array(F),len(FC)),lda(X[iL,1].astype(np.float32),np.array(L_),len(LC))),G_);pickle.dump(o,open(H+'models.pkl','wb'));return o
if __name__=='__main__':
    ps=[int(x) for x in sys.argv[1:]] or list(range(1,522));al,M_,G_=models();G['m']=G_;GG['x']=(al,M_,G_[2]);GG['hand']=hand();GG['ok']=json.load(open(H+'signs_ok.json'))
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:o=list(ex.map(job,ps,chunksize=3))
    os.makedirs(H+'lab',exist_ok=True)
    fp=json.load(open(H+'fixpt.json')) if os.path.exists(H+'fixpt.json') and len(ps)<521 else {}
    for r in o:fp[str(r[0])]={str(i):v for i,v in r[5].items()}
    json.dump(fp,open(H+'fixpt.json','w'))
    o=[r[:5] for r in o]
    for p,L,st,b,nt in o:np.savez_compressed(H+f'lab/{p:03d}.npz',L=L)
    old=pickle.load(open(H+'body.pkl','rb')) if len(ps)<521 else {}
    old.update({p:(st,b,nt) for p,L,st,b,nt in o});pickle.dump(old,open(H+'body.pkl','wb'))
    c=collections.Counter(x[2] for r in o for x in r[4]);print(c);json.dump([(r[0],)+tuple(int(v) if isinstance(v,np.integer) else float(v) if isinstance(v,np.floating) else v for v in x) for r in o for x in r[4]],open(H+'notes.json','w'),ensure_ascii=False)
