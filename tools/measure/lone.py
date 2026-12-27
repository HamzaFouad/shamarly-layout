"""letter parts made by a cut that lie away from the rest of their word and touch the other word: lone.py -> lone.json"""
import json,pickle,sys;import owner as OW,numpy as np,cv2
OW.load_marks();C=json.load(open('cuts.json'));o=[];c=None
for p,A,B,x,y,_ in C:
    A,B=tuple(A),tuple(B)
    if c is None or c[0]!=p:c=(p,)+OW.owner(p)[:3]
    _,W,K,L=c;w=W[max(0,y-60):y+61,max(0,x-90):x+91]
    if A not in K or B not in K:continue
    for a,b in((A,B),(B,A)):
        m=(w==K.index(a)+1).astype(np.uint8);z=(w==K.index(b)+1).astype(np.uint8)
        n,l,s,_c=cv2.connectedComponentsWithStats(m,connectivity=8);t=cv2.dilate(z,np.ones((3,3),np.uint8))
        for i in range(1,n):
            if s[i][0]>0 and s[i][0]+s[i][2]<w.shape[1] and s[i][1]>0 and s[i][1]+s[i][3]<w.shape[0] and 25<s[i][4]<420 and (t[l==i]).any():o.append([p,a,b,int(s[i][4]),int(s[i][0]+max(0,x-90)),int(s[i][1]+max(0,y-60))])
print(len(C),len(o));json.dump(o,open('lone.json','w'))
