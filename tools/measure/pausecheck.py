"""pause marks: every word that should have one, does it hold a piece for it? and big low pieces of a line that belong to the line below"""
from marks import *
R,O,M,INS,BOD=pickle.load(open(H+'marks.pkl','rb'))
import owner as OW
from borders import *
no=[];low=[]
for p in range(1,522):
    cs=centres(p);got=set();need=set();st=BD[p][0];fx=OW.fixes(p)
    for i,j,c in R[p]:
        if i>=0 and O[p][i][2][0]=='p' and O[p][i][2]!='po':
            (got if j>=0 else need).add(O[p][i][:4])
        if i>=0 and j>=0:
            o=O[p][i];m=M[p][j]
            if m[0] in fx:continue
            s=st.get(m[0])
            if s and o[2] in('ka','kt','1b','2b','fa','su','da','sh','hb') and s[2]>=30 and s[3]>=16 and s[1]+s[3]/2-cs[o[0]]>36:low.append((p,o[:3],m[0],s[:5]))
    for x in need:no.append((p,)+x)
print(len(no),'without',collections.Counter(x[3] for x in no));print(len(low));json.dump([no,low],open(H+'pausecheck.json','w'),default=float)
for x in no[:80]:print(x,end=' ')
print()
for x in low[:80]:print(x)
r=pickle.load(open(H+'bd/363.pkl','rb'));print([(u,TX.get(i,i),r['ext'].get((9,u))[:2]) for u,i in enumerate(LAY[(363,9)][2])]);r=pickle.load(open(H+'bd/444.pkl','rb'));print([(u,TX.get(i,i),r['ext'].get((13,u))[:2]) for u,i in enumerate(LAY[(444,13)][2])])
