import shapefile,json,sys,numpy as np
from PIL import Image,ImageDraw
from collections import defaultdict
R,D=sys.argv[1:3]; X0,X1,Y0,Y1=-33,183,-24,63; s=100; W=(X1-X0)*s; H=(Y1-Y0)*s
C=json.load(open(R+'/src/caliph.json')); K=['shj','me9','grm','tib','sup']; M=np.zeros((H,W),'u1')
for b,k in enumerate(K):
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im)
    for p in C[k]['polys']:
        for i,r in enumerate(p): d.polygon([((x-X0)*s,(Y1-y)*s) for x,y in r],fill=0 if i else 1)
    M|=(np.asarray(im)>0).astype('u1')<<b
np.save(D+'/mask.npy',M)
r=shapefile.Reader('eco/Ecoregions2017',encoding='latin-1'); im=Image.new('I;16' if 0 else 'I',(W,H),0); d=ImageDraw.Draw(im); L=[]
for i in range(len(r)):
    b=r.shape(i).bbox if 0 else r.shapes.__self__.shape(i).bbox; off=[0] if b[2]>X0 and b[0]<180.01 else []
    if b[0]<-177: off.append(360)
    if b[3]<Y0 or b[1]>Y1 or not off: continue
    rec=r.record(i); L.append((i,rec['ECO_NAME'],int(rec['BIOME_NUM']),rec['REALM'])); q=r.shape(i); pr=list(q.parts)+[len(q.points)]; pts=np.array(q.points)
    for a,c in zip(pr,pr[1:]):
        g=pts[a:c]
        if c-a<4: continue
        ar=((g[1:,0]-g[:-1,0])*(g[1:,1]+g[:-1,1])).sum()   # clockwise rings are land, the others holes
        if ar<=0: continue
        for o in off:
            if g[:,0].max()+o<X0 or g[:,0].min()+o>X1: continue
            h=g+[o,0]; d.polygon([((x-X0)*s,(Y1-y)*s) for x,y in h],fill=i+1)
E0=np.asarray(im).astype('u2')
np.save(D+'/eco.npy',E0); w=(1.1132**2)*np.cos(np.radians(Y1-(np.arange(H)+.5)/s)); n=len(r)+1; out=[]
A={}
for b,k in enumerate(K):
    m=(M>>b&1)>0; A[k]=np.bincount(E0[m],weights=np.broadcast_to(w[:,None],E0.shape)[m],minlength=n)
B=defaultdict(list); names=dict((i+1,(a,b,c)) for i,a,b,c in L); names[0]=('(none)',0,'')
for i in range(n):
    if A['sup'][i]>300 or A['shj'][i]>300: B[names[i][1]].append((round(A['sup'][i]/1000),next((k for k in K if A[k][i]>300),'-'),names[i][0],i))
json.dump({i:v for i,v in names.items()},open(D+'/econames.json','w'))
for k in sorted(B): print('\n##',k,sum(q[0] for q in B[k]),'thousand km2'); print(' | '.join(f'{i} {nm} [{v} {a}]' for a,v,nm,i in sorted(B[k],reverse=True)))
