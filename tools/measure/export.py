"""writes word-positions.json from our borders, reads it back and rebuilds every word region from the file alone"""
from base import *
import borders as B,owner as OW,hashlib
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
OUT=H+'word-positions.json'
def r_(v,n):
    v=round(float(v),n);return 0 if v==0 else (int(v) if v==int(v) else v)
def pagejson(p,uns):
    r=pickle.load(open(H+f'bd/{p:03d}.pkl','rb'));Hh,Ww=r['size'];L=[]
    for n in range(1,16):
        q=(p,n)
        if q not in LAY or n not in r['box']:continue
        kind=LAY[q][0];X0,X1,Y0,Y1=r['box'][n];ln=X1-X0;ht=Y1-Y0;fx=lambda x:r_((X1-x)/ln,4);fy=lambda y:r_((y-Y0)/ht,4)
        o={'line':n,'kind':kind,'top':r_(Y0/Hh,5),'height':r_(ht/Hh,5),'left':r_(X0/Ww,5),'right':r_(X1/Ww,5)}
        if kind=='text':
            ids=LAY[q][2];w=[];b=[]
            for u,i in enumerate(ids):
                e=r['ext'].get((n,u))
                if e is None:raise ValueError((p,n,u,'no ink'))
                w.append({'id':i,'start':fx(e[1]),'width':r_((e[1]-e[0])/ln,4),'sure':(p,n,u) not in uns})
                if u:
                    v=r['wb'][(n,u-1)];b.append(fx(v) if not isinstance(v,list) else [[fx(x),fy(y)] for x,y in v])
            o['words']=w;o['borders']=b
        t=[v for k,v in r['rb'].items() if k[0]==n]
        if t and t[0]:o['below']=[[fx(x),fy(y)] for x,y in t[0]]
        L.append(o)
    return {'page':p,'lines':L}
def back(pg,size):
    """the same records as bd/, made from the file only"""
    Hh,Ww=size;box={};ext={};wb={};rb={};ns=[l['line'] for l in pg['lines']]
    for l in pg['lines']:
        n=l['line'];X0,X1=round(l['left']*Ww),round(l['right']*Ww);Y0=round(l['top']*Hh);Y1=round((l['top']+l['height'])*Hh);box[n]=(X0,X1,Y0,Y1);ln=X1-X0;ht=Y1-Y0
        for u,w in enumerate(l.get('words',[])):ext[(n,u)]=(X1-(w['start']+w['width'])*ln,X1-w['start']*ln)
        for u,b in enumerate(l.get('borders',[])):wb[(n,u)]=X1-b*ln if not isinstance(b,list) else [(X1-x*ln,Y0+y*ht) for x,y in b]
        nx=[m for m in ns if m>n]
        if 'below' in l:rb[(n,nx[0])]=[(X1-x*ln,Y0+y*ht) for x,y in l['below']]
    return dict(size=size,box=box,ext=ext,wb=wb,rb=rb)
def job(a):
    p,pg=a;W,K,*_=OW.owner(p);r=back(pg,W.shape);ki={k:i+1 for i,k in enumerate(K)};o=[]
    for (n,u) in r['ext']:
        m,y0=B.region(p,r,n,u,True);Z=W[y0:y0+len(m)];w=ki[(n,u)];a=int(((Z==w)&~m).sum());b=int(((Z>0)&(Z!=w)&m).sum());c=int((W==w).sum())-int((Z==w).sum());o.append((p,n,u,a+c,b))
    return o
def write(uns):
    head={'name':'shamarly-word-positions','version':'0.1.0','status':'pre-release','warning':'Not yet approved by human reviewers. Do not ship it to readers yet.','license':'CC-BY-4.0','credit':'Shamarly page layout by Tasmee (tasmee.net), CC BY 4.0','print':"Only for the classic Shamarly print written by Muhammad Saad Ibrahim al-Haddad, 521 pages. Not for King Fahd letters: their widths come from their fonts.",
     'units':'top, height, left, right: parts of the page picture. start, width and border x: parts of the line length, measured from the right end of the line. border y: parts of the line height, from the top.'}
    pages=[pagejson(p,uns) for p in range(1,522)];d=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'))
    with open(OUT,'w',encoding='utf-8',newline='\n') as f:
        f.write('{\n'+''.join(f'{json.dumps(k)}: {json.dumps(v,ensure_ascii=False)},\n' for k,v in head.items())+'"pages": [\n')
        f.write(',\n'.join('{"page":%d,"lines":[\n%s\n]}'%(g['page'],',\n'.join(d(l) for l in g['lines'])) for g in pages));f.write('\n]\n}\n')
if __name__=='__main__':
    uns=set(map(tuple,(x[:3] for x in json.load(open(H+'unsure.json'))))) if os.path.exists(H+'unsure.json') else set();write(uns);D=json.load(open(OUT));OW.load_marks()
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:o=[x for v in ex.map(job,[(g['page'],g) for g in D['pages']],chunksize=6) for x in v]
    json.dump([[int(z) for z in x[:3]] for x in o if x[3]+x[4]>10],open(H+'wrongside.json','w'))
    print('bytes',os.path.getsize(OUT),'words+signs',len(o),'uncertain',len(uns),'ink on the wrong side, from the file: >10 px',sum(x[3]+x[4]>10 for x in o),'>40',sum(x[3]+x[4]>40 for x in o),sorted(o,key=lambda x:-x[3]-x[4])[:6])
