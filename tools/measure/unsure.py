"""which words we call unsure: a letter never found in the ink, ink over the border of more than 10 px, a dot too few by the shape count, or a reader's open question"""
from base import *
O=pickle.load(open(H+'odd.pkl','rb'))[0];A,ex,got=pickle.load(open(H+'count.pkl','rb'));U=collections.defaultdict(set)
for k,v in O.items():
    for x in v:
        if x[0]=='missing':U[k].add('letter not found')
        if x[0]=='order':U[k].add('order')
import borders as B,owner as OW
for x in json.load(open(H+'wrongside.json')):U[tuple(x)].add('ink over the border')
for k in ex:
    if k[2]>=0 and (got.get(k,{}).get('dot^',0)<ex[k]['dot^'] or got.get(k,{}).get('dotv',0)<ex[k]['dotv']):U[k].add('dot missing')
for k in [(18,2,u) for u,i in enumerate(LAY[(18,2)][2]) if i.endswith('E')]:U[k].add('badly inked')
for p,i in((120,'6:148:7'),(238,'17:63:10')):      # a small dot above the word whose meaning is not known
    U[next((q,n,v[2].index(i)) for (q,n),v in LAY.items() if q==p and i in v[2])].add('unknown dot')
for f in sys.argv[1:]:
    for x in json.load(open(f)):U[tuple(x)].add('reader')
print(len(U),collections.Counter(y for v in U.values() for y in v));json.dump([[*map(int,k),sorted(v)] for k,v in sorted(U.items())],open(H+'unsure.json','w'),ensure_ascii=False)
