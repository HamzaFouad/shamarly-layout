"""every sign that the text wants and no free piece of ink was found for: it may be joined to a letter, a sign or a ring of a neighbour. Tiles: the word black, neighbours in colour, a circle where the sign should stand: miss.py [draw]"""
import sys;from marks import *
R,O,M,INS,BOD=pickle.load(open(H+'marks.pkl','rb'));U={tuple(k[:3]) for k in json.load(open(H+'unsure.json'))};c=[]
g=collections.defaultdict(list)
for p in R:
    for i,j,x in R[p]:
        if i>=0 and j>=0:o=O[p][i];m=M[p][j];g[o[2]].append((m[1]-o[3],m[2]-o[5]))
g={k:np.median(v,0) for k,v in g.items()}
for p in R:
    for i,j,x in R[p]:
        if i>=0 and j<0 and O[p][i][2] not in OPT and O[p][i][1]>=0:o=O[p][i];dx,dy=g.get(o[2],(0,0));c.append((p,o[0],o[1],o[2],round(float(o[3]+dx)),round(float(o[5]+dy)),(p,o[0],o[1]) in U))
if __name__=='__main__':
    print(len(c),'unsure already',sum(x[6] for x in c),collections.Counter(x[3] for x in c),len({x[:3] for x in c}));print(collections.Counter(x[3] for x in c if x[6]))
    json.dump(c,open(H+'miss.json','w'))
