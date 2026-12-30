"""Version 555: "Nature restored" for the new V2 (CALIPH.cau). Gives it the bit 32 in the mask, in src/nature.json (waters) and src/nature_tiles.json (pictures and shares).
   NATURE_DATA=<folder> python3 tools/v555_nature_six.py  (about 40 s); the folder is the one of tools/v553_nature_1_classes.py. No picture changes: the land it adds to V1 was already coloured for the larger versions.
   Can be run again: run it after every change of the new V2's outline (and v553 1 to 3 when land is new to every version)."""
import json,os,numpy as np
from PIL import Image,ImageDraw
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
from shapely.prepared import prep
D=os.environ['NATURE_DATA']+'/'; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; X0,X1,Y0,Y1=-33,183,-24,63; s=100; W=(X1-X0)*s; H=(Y1-Y0)*s; B=32
C=json.load(open(R+'src/caliph.json')); im=Image.new('L',(W,H)); d=ImageDraw.Draw(im)
for p in C['cau']['polys']:
    for i,r in enumerate(p): d.polygon([((x-X0)*s,(Y1-y)*s) for x,y in r],fill=0 if i else 1)
M=np.load(D+'mask.npy'); a=np.asarray(im)>0; v1=(M&1)>0; print('cells',int(a.sum()),'of V1 lost',int((v1&~a).sum()),'coloured for no version yet',int((a&((M&31)==0)).sum())); a|=v1; M=(M&31)|(a.astype('u1')*B); np.save(D+'mask.npy',M)
N=np.load(D+'cls.npy',mmap_mode='r'); NM=['bare high ground','moist tropical forest','forest','woodland','grass','shrubs','desert','floodplain','wetland','mangrove','ice']; T=json.load(open(R+'src/nature_tiles.json'))
w=1.1132**2*np.cos(np.radians(Y1-(np.arange(H)+.5)/s)); n=np.where(a,N,255); q=[float((n==i).sum(1)@w) for i in range(11)]; T['share']={**T['share'],'cau':{NM[i]:round(100*x/sum(q),2) for i,x in enumerate(q)}}; print(round(sum(q)/1e6,2),T['share']['cau']); json.dump(T['share'],open(D+'share.json','w'))
inv=lambda m:np.degrees(2*np.arctan(np.exp(np.radians(m)))-np.pi/2)
for l,t in T['have'].items():
    z=T['size'][l]
    for k in t:
        x0,x1=X0+k[0]*z,X0+(k[0]+1)*z; y1,y0=inv(T['y0']-k[1]*z),inv(T['y0']-(k[1]+1)*z); r0,r1=max(0,int((Y1-y1)*s)),max(0,int((Y1-y0)*s)); k[2]=(k[2]&31)|(B if a[r0:r1,int((x0-X0)*s):int((x1-X0)*s)].any() else 0)
print('pictures',{l:sum(1 for k in t if k[2]&B) for l,t in T['have'].items()},'V1 has',{l:sum(1 for k in t if k[2]&1) for l,t in T['have'].items()}); json.dump(T,open(R+'src/nature_tiles.json','w'),separators=(',',':'))
U=lambda P:unary_union([Polygon(r[0],r[1:]).buffer(0) for r in P]); pr=prep(U(C['cau']['polys']).difference(U(C['shj']['polys'])).buffer(.004)); F=R+'src/nature.json'; J=json.load(open(F)); new={}
for k in('lakes','marsh','off'):
    for e in J[k]:
        i=2 if k=='off' else 0; g=Point(e[0],e[1]) if k=='off' else Polygon(e[1][0]).buffer(0).representative_point(); e[i]=(e[i]&31)|(B if e[i]&1 or (e[i]&2 and pr.contains(g)) else 0)
        if e[i]&B and not e[i]&1: new.setdefault(k,[]).append((round(g.x,2),round(g.y,2)))
J['note']='Version 555 (tools/v553_nature_3_waters.py, tools/v555_nature_six.py): the waters of "Nature restored"; the first number of each tells its versions, added up: shj (V1) 1, me9 (V3) 2, grm (V4) 4, tib (V5) 8, sup (V6) 16, cau (V2) 32'
json.dump(J,open(F,'w'),separators=(',',':')); print('waters beyond V1\'s',new)
