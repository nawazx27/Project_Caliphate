"""Version 553, step 3: the waters of "Nature restored" for all five versions -> src/nature.json. V1 and V2 keep theirs from Versions 551 and 552; V3 to V5 get V2's and their own:
   Lop Nur at 787.9 m, Ebinur at 197 m, Manas at 256 m and Lake Fucino at 666 m from the ground heights, and the dam lakes of Europe, India, China and Southeast Asia left out.
   NATURE_DATA=<folder> OLD=<folder with nature.json and nature2.json of Version 552> python3 tools/v553_nature_3_waters.py
   Every lake, marsh and point is written with a number telling its versions: V1 1, V2 2, V3 4, V4 8, V5 16, added up."""
import json,os,re,numpy as np
from scipy import ndimage as I
from rasterio import features,transform
from shapely.geometry import shape,Polygon,Point
from shapely.ops import unary_union
D=os.environ['NATURE_DATA']; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=os.environ['OLD']; A=json.load(open(O+'/nature.json')); B=json.load(open(O+'/nature2.json')); M=np.load(D+'/mask.npy',mmap_mode='r')
at=lambda x,y:int(M[int((63-y)*100),int((x+33)*100)])
def both(k):
    o={}
    for S,b in((A,1),(B,30)):
        for q in S[k]: s=json.dumps(q); o[s]=o.get(s,0)|b
    return [[b,json.loads(s)] for s,b in o.items()]
out={'note':'Version 553 (tools/v553_nature_3_waters.py): the waters of "Nature restored"; the first number of each tells its versions (V1 1, V2 2, V3 4, V4 8, V5 16)','lakes':both('lakes'),'marsh':both('marsh')}; off={}
for S,b in((A,1),(B,30)):
    for x,y in S['off']: off[(x,y)]=off.get((x,y),0)|b
new=[]
for n,(x0,y1),sd,L in [('lop',(88,42),(90.6,40.2),787.9),('ebinur',(81,46),(82.95,44.9),197),('manas',(84,47),(86.0,45.85),256),('fucino',(13,43),(13.55,41.99),666)]:
    a=I.median_filter(np.load(D+f'/dem_{n}.npy')[::2,::2],5); r,c=int((y1-sd[1])*600),int((sd[0]-x0)*600); l,_=I.label(a<=L); u=np.unique(l[r-15:r+15,c-15:c+15]); f=I.binary_fill_holes(I.binary_closing(np.isin(l,u[u>0]),iterations=3)); px=1/600
    g=unary_union([shape(s) for s,v in features.shapes(f.astype('u1'),mask=f,transform=transform.from_origin(x0,y1,px,px))]).buffer(px*.8).buffer(-px*1.6).buffer(px*.8).simplify(.004 if n=='lop' else .002); k=111.32**2*np.cos(np.radians(sd[1])); ps=[Polygon(p.exterior) for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.area*k>8]; new+=ps
    b=at(*sd)&28; print(n,round(sum(p.area for p in ps)*k),'km2 versions',b,sum(len(p.exterior.coords) for p in ps),'points'); out['lakes']+=[[b,[[[round(x,3),round(y,3)] for x,y in p.exterior.coords]]] for p in ps]
DAM=re.compile('[Rr]eservoir|водосховище|водохранилище|水库|Hồ |ເຂ|เขื่อน|อ่างเก็บน้ำ|អាងស្តុកទឹក|Tasik|হ্রদ|Sagar|Pant|Sarovar|ဆည်|Samudraya|Tisza-tó|^Olt$|Цонево|Waduk|Ђердап|Sriram|Nam Theun|Embalse|Gandhi|Ban Sagar|Shivasagar'); X=[(95.4,23.4),(78.3,24.6)]; full=unary_union(new); gone=[]; keep=[]
for l in json.load(open(R+'/src/water.json'))['lakes']:
    for p in l['polys']:
        g=Polygon(p[0]).buffer(0); a=g.representative_point()
        if g.is_empty or not(-33<a.x<183 and -24<a.y<63): continue
        b=at(a.x,a.y); km=round(g.area*111.32**2*np.cos(np.radians(a.y)))
        if not b&28 or b&3: continue
        if DAM.search(l['n'] or '') or any(a.distance(Point(q))<.12 for q in X) or g.intersection(full).area>.5*g.area: off[(round(a.x,4),round(a.y,4))]=b&28; gone.append((km,l['n']))
        else: keep.append((km,l['n']))
for q,b in list(off.items()):   # Version 563: a dam lake left out of V2 that V1's larger African piece now holds is left out of V1 too
    if b&2 and not b&1 and at(*q)&1 and q[1]<5: off[q]=b|1; print('now out of V1 too',q)
out['off']=[[x,y,b] for (x,y),b in off.items()]; json.dump(out,open(R+'/src/nature.json','w'),separators=(',',':')); print('LEFT OUT',len(gone),sorted(gone,key=lambda q:-q[0])); print('KEPT',len(keep),sorted(keep,key=lambda q:-q[0])); print('lakes',len(out['lakes']),'marsh',len(out['marsh']),'off',len(off),round(os.path.getsize(R+'/src/nature.json')/1024),'KB')
