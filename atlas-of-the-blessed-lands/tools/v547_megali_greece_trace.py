"""Version 547 (Nawaz sent a map titled "Megali Greece", signed Albanoi Mapping, saw the preview of V1 with it, and wrote "Push"). Works out what the map colours that
V1 does not hold and writes tools/data/v547_megali_greece.geojson (Albania, North Macedonia, Bulgaria; each with what V1 held already).
1. reference/v547_megali_greece_map.jpg is fitted to the real coasts of Greece, Turkiye and Cyprus (cubic fit, half of the coast within 1.1 pixels, about 2.4 km).
2. The line follows real boundaries: whole local units (Overture Maps 2026-12-16.0, OpenStreetMap: localities in Albania and North Macedonia, municipalities in Bulgaria)
   with half or more of their land in the coloured area.
3. Notches under about 8 km across are filled and one finger of 23 km2 is dropped.
Run from the project's root BEFORE v547_v1_megali_greece.py (it reads V1 as of Version 546): python3 tools/v547_megali_greece_trace.py <work dir>/ <units.pkl> <out.geojson>
units.pkl: a list of {c, sub, n, en, g} (country, subtype, name, English name, shapely shape) from Overture's division_area for 19-29 E, 39-44 N."""
import sys; WORK, OUT = sys.argv[1], sys.argv[3]

# ---------- 1. fit the map to the real coasts ----------
import json,subprocess,numpy as np,shapely
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from shapely.geometry import shape
from shapely.ops import unary_union
I='reference/v547_megali_greece_map.jpg'
a=np.asarray(Image.open(I).convert('RGB')).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
blue=(b-r>12); blue[:75,540:]=0; blue[330:,:180]=0
blue=nd.binary_closing(blue,iterations=2); blue=nd.binary_opening(blue)
lab,n=nd.label(blue); sz=nd.sum(blue,lab,range(1,n+1)); blue=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>25])
np.save(WORK+'blue.npy',blue)
geo=json.loads(subprocess.check_output(['node','-e',"const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"]))
box=shapely.box(18,33.5,38,45); land=unary_union([shape(f['geometry']).buffer(0).intersection(box) for f in geo['features'] if f['geometry'] and shape(f['geometry']).intersects(box)])
C=np.vstack([shapely.get_coordinates(shapely.segmentize(g,.03)) for p in land.geoms if p.area>.02 for g in [p.exterior]]); C=C[(C[:,0]>18.05)&(C[:,0]<36)&(C[:,1]>34)&(C[:,1]<43)]
M=lambda q:np.c_[q[:,0],np.degrees(np.log(np.tan(np.pi/4+np.radians(q[:,1])/2)))]
def B(q,d):
    x,y=(q[:,0]-26)/5,(M(q)[:,1]-42)/5; return np.stack([x**i*y**j for i in range(d+1) for j in range(d+1-i)],1)
G={'karab':(19.29,40.42,47,122),'kass':(23.74,39.91,216,151),'athos':(24.40,40.11,240.6,143),'thas':(24.68,40.68,251.6,121),'samo':(25.6,40.45,287,130.4),'lem':(25.2,39.9,274,151),'baba':(26.06,39.48,307,167),'rezovo':(28.03,41.98,360,54),'lesb':(26.25,39.22,317,180),'creteW':(23.55,35.35,209,318),'creteE':(26.3,35.2,323,333),'karpas':(34.59,35.69,634,314),'paphos':(32.28,34.95,543,347)}
K=np.array(list(G.values()),float); W,*_=np.linalg.lstsq(B(K[:,:2],1),K[:,2:],rcond=None); print('start rms px',np.sqrt(((B(K[:,:2],1)@W-K[:,2:])**2).sum(1).mean()))
ed=blue&~nd.binary_erosion(blue); ys,xs=np.nonzero(ed); E=np.c_[xs+.5,ys+.5]
for it in range(60):
    d=1 if it<12 else 2 if it<30 else 3; lim=max(3,14-it*.4)
    if it in(12,30): W,*_=np.linalg.lstsq(B(C,d),B(C,d-1)@W,rcond=None)
    p=B(C,d)@W; t=cKDTree(E); dd,j=t.query(p); t2=cKDTree(p); d2,j2=t2.query(E)
    # mutual-ish pairs: coast point -> edge, edge -> coast
    k=(dd<lim)&(d2[j]<lim); X=B(C,d)[k]; Y=E[j[k]]; W,*_=np.linalg.lstsq(X,Y,rcond=None)
p=B(C,3)@W; dd,j=cKDTree(E).query(p); k=dd<4; print('coast points used',k.sum(),'of',len(C),'median px',np.median(dd[k]),'p90',np.percentile(dd[k],90))
np.save(WORK+'W.npy',W)
sc=np.hypot(*(B(np.array([[21.,41.],[22.,41.]]),3)@W)[1]-(B(np.array([[21.,41.]]),3)@W)[0]) if 0 else np.linalg.norm(np.diff(B(np.array([[21.,41.],[22.,41.]]),3)@W,axis=0)); print('km per px',84/sc)
im=Image.open(I).convert('RGB').resize((739*3,415*3),3)
from PIL import ImageDraw; D=ImageDraw.Draw(im)
def draw(g,c):
    for l in shapely.get_parts(shapely.get_parts(g.boundary) if 0 else g.boundary):
        q=shapely.get_coordinates(shapely.segmentize(l,.05)); D.line([tuple(v*3) for v in B(q,3)@W],fill=c,width=1)
for f in geo['features']:
    if f['geometry'] and f['properties']['n'] in('Greece','Türkiye','Albania','North Macedonia','Bulgaria','Kosovo','Serbia','Cyprus','N. Cyprus','Montenegro'): draw(shape(f['geometry']).buffer(0).intersection(box),(220,0,0))
im.crop((90,90,1300,780)).save(WORK+'fit.jpg',quality=92)

# ---------- 2. the local units it covers ----------
import json,subprocess,pickle,numpy as np,shapely,sys
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from shapely.geometry import shape,mapping,Polygon,Point,box
from shapely.ops import unary_union
from pyproj import Geod
S=WORK; A=lambda g:abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0])/1e6
blue=np.load(S+'blue.npy'); W=np.load(S+'W.npy')
bl=nd.binary_closing(np.pad(blue,8),iterations=5)[8:-8,8:-8]; bl=nd.binary_fill_holes(bl) if 0 else bl
def px(q):
    q=np.asarray(q,float); m=np.degrees(np.log(np.tan(np.pi/4+np.radians(q[:,1])/2))); x,y=(q[:,0]-26)/5,(m-42)/5
    return np.stack([x**i*y**j for i in range(4) for j in range(4-i)],1)@W
F=8; big=np.kron(blue.astype(np.uint8),np.ones((1,1),np.uint8)); 
BI=np.asarray(Image.fromarray((bl*255).astype(np.uint8)).resize((739*F,415*F),2))>127
def frac(g):
    R=[px(shapely.get_coordinates(p.exterior))*F for p in shapely.get_parts(g) if p.geom_type=='Polygon']; b=np.vstack(R)
    x0,y0=np.maximum(np.floor(b.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(b.max(0)).astype(int)+2,[739*F,415*F])
    if x1<=x0 or y1<=y0: return 0.
    im=Image.new('1',(int(x1-x0),int(y1-y0))); d=ImageDraw.Draw(im)
    for r in R: d.polygon([(u-x0,v-y0) for u,v in r],fill=1)
    m=np.asarray(im); return (m&BI[y0:y1,x0:x1]).sum()/max(1,m.sum())
from collections import Counter
t=[r for r in pickle.load(open(sys.argv[2],'rb')) if r['c'] in('AL','MK','BG','XK','RS')]; print(Counter((r['c'],r['sub']) for r in t))
geo=json.loads(subprocess.check_output(['node','-e',"const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"]))
C={k:shape([f for f in geo['features'] if f['properties']['n']==n][0]['geometry']).buffer(0) for k,n in(('AL','Albania'),('MK','North Macedonia'),('BG','Bulgaria'),('XK','Kosovo'),('RS','Serbia'))}
cal=json.load(open('src/caliph.json')); V1=unary_union([Polygon(r[0],r[1:]).buffer(0) for r in cal['shj']['polys']]).intersection(box(18,38,30,45))
for k in C: print(k,'share of the country the map colours %',round(100*frac(C[k]),1))
U=[(r['c'],r['en'] if r['en'] not in(None,'None') else r['n'],r['n'],shapely.make_valid(r['g'])) for r in t if r['sub']==('county' if r['c']=='BG' else 'locality') and r['c'] in('AL','MK','BG')]
out=[]; res={}
for c in('AL','MK','BG'):
    L=[(n,g,frac(g)) for k,n,_,g in U if k==c]; pick=[x for x in L if x[2]>=.5]; rest=[x for x in L if x[2]<.5]
    s=shapely.union_all([g for n,g,f in pick],grid_size=1e-6); r=shapely.union_all([g for n,g,f in rest],grid_size=1e-6).buffer(.0005).simplify(.003).buffer(-.0005)
    x=C[c].intersection(s.simplify(.002).buffer(.03)).difference(r); x=unary_union([x,V1.intersection(C[c])])
    sb=s.simplify(.001).buffer(.01); shapely.prepare(sb); left=C[c].difference(unary_union([s,r])); x=unary_union([x]+[p for p in shapely.get_parts(left) if p.geom_type=='Polygon' and p.area>1e-7 and p.intersects(sb) and frac(p)>.5])
    x=x.buffer(.004,join_style=2).buffer(-.004,join_style=2).intersection(C[c]); x=unary_union([Polygon(p.exterior) for p in shapely.get_parts(x) if p.geom_type=='Polygon' and A(p)>(.4 if c=='AL' else 20)])
    new=x.difference(V1); out.append({'type':'Feature','properties':{'c':c,'km2':round(A(x)),'new':round(A(new)),'pct':round(100*A(x)/A(C[c]),1)},'geometry':mapping(x)})
    print('\n',out[-1]['properties'],'units in',len(pick),'of',len(L),'parts',[round(A(p),1) for p in shapely.get_parts(x)])
    print('  near the line in',[(n,round(float(f),2)) for n,g,f in pick if f<.8],'\n  near the line out',[(n,round(float(f),2)) for n,g,f in rest if f>.12])
json.dump({'type':'FeatureCollection','features':out},open(S+'add.geojson','w'))
P=[(n,p) for n,p in {'Tirana':(19.82,41.33),'Durres':(19.45,41.32),'Fier':(19.56,40.72),'Lushnje':(19.70,40.94),'Kavaje':(19.56,41.19),'Elbasan':(20.08,41.11),'Librazhd':(20.32,41.18),'Peshkopi':(20.43,41.68),'Skopje':(21.43,42.0),'Tetovo':(20.97,42.01),'Gostivar':(20.91,41.80),'Debar':(20.52,41.52),'Ohrid':(20.8,41.12),'Kumanovo':(21.72,42.13),'Kriva Palanka':(22.33,42.2),'Kratovo':(22.18,42.08),'Delcevo':(22.77,41.97),'Berovo':(22.86,41.70),'Strumica':(22.64,41.44),'Stip':(22.19,41.74),'Blagoevgrad':(23.09,42.02),'Sandanski':(23.28,41.56),'Petrich':(23.21,41.4),'Bansko':(23.49,41.84),'Gotse Delchev':(23.73,41.57),'Velingrad':(24.0,42.03),'Smolyan':(24.70,41.58),'Kardzhali':(25.37,41.64),'Haskovo':(25.55,41.93),'Svilengrad':(26.2,41.77),'Plovdiv':(24.75,42.15),'Elhovo':(26.57,42.17),'Burgas':(27.47,42.50),'Malko Tarnovo':(27.52,41.98),'Tsarevo':(27.85,42.17),'Yambol':(26.5,42.48),'Topolovgrad':(26.34,42.08),'Harmanli':(25.9,41.93),'Sofia':(23.32,42.7),'Rila':(23.13,42.13)}.items()]
for w in(1,0): print('IN ' if w else 'OUT',[n for n,p in P if any(shape(f['geometry']).covers(Point(p)) for f in out)==bool(w)])

# ---------- 3. thin notches and fingers ----------
import json,subprocess,shapely
from shapely.geometry import shape,mapping,Polygon,Point
from shapely.ops import unary_union
from pyproj import Geod
S=WORK; A=lambda g:abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0])/1e6
D=json.load(open(S+'add.geojson'))['features']; G={f['properties']['c']:shape(f['geometry']) for f in D}
geo=json.loads(subprocess.check_output(['node','-e',"const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"]))
N={'AL':'Albania','MK':'North Macedonia','BG':'Bulgaria'}; C={k:shape([f for f in geo['features'] if f['properties']['n']==n][0]['geometry']).buffer(0) for k,n in N.items()}; L=unary_union([C[k].buffer(1e-4) for k in C]); 
V1=unary_union([Polygon(r[0],r[1:]).buffer(0) for r in json.load(open('src/caliph.json'))['shj']['polys']])
U=unary_union([g.buffer(1e-4) for g in G.values()]+[V1.intersection(shapely.box(18,39,30,43.5))])
sc=lambda g,k:shapely.transform(g,lambda p:p*[k,1])
u=sc(U,.75)
closed=u.buffer(.035).buffer(-.035); opened=closed.buffer(-.012).buffer(.0125)        # notches under ~8 km across filled, fingers under ~2.5 km dropped
fill=sc(closed.difference(u),1/.75); drop=sc(closed.difference(opened),1/.75)
for n,g in(('filled',fill),('dropped',drop)): print(n,[(round(A(p),1),[round(v,2) for v in p.centroid.coords[0]]) for p in shapely.get_parts(g.intersection(L)) if A(p)>4])
F=sc(opened,1/.75); out=[]
for k in N:
    x=unary_union([F.intersection(C[k]),V1.intersection(C[k])]); ps=[p for p in shapely.get_parts(x) if p.geom_type=='Polygon' and A(p)>(.4 if k=='AL' and p.centroid.y<40.7 else 20)]; x=unary_union([Polygon(p.exterior) for p in ps]).simplify(.0008)
    out.append({'type':'Feature','properties':{'c':k,'km2':round(A(x)),'pct':round(100*A(x)/A(C[k]),1)},'geometry':mapping(x)}); print(out[-1]['properties'],'was',D[[f['properties']['c'] for f in D].index(k)]['properties'],len(ps))
json.dump({'type':'FeatureCollection','features':out},open(OUT,'w'))
