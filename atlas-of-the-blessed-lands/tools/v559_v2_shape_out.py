"""Version 559 (Nawaz, on Version 558: "This is not good... I said expand the current shape"): V2 (CALIPH.cau) takes in the whole Nile by its OWN SHAPE MADE LARGER, not by adding countries.
V2's African piece (south of 22 N, east of Libya) is scaled as one piece about 23.982 E 22.0 N, so the straight Sudan-Chad line stays on 24 E and the top on 22 N (as tools/v471, which he approved for an
earlier V2), by the smallest factor that holds the whole drawn Nile (src/four_rivers.json) and Lakes Victoria, Kyoga, Albert and Tana; cut to African land and joined to V2. Replaces tools/v558_v2_nile.py.
RUN straight after tools/v555_v2_caucasus.py (it needs that V2, not its own result), then tools/v386_areas_ellipsoid.py and tools/v555_nature_six.py. V1 is not touched."""
import json,subprocess,os,shapely.affinity
from shapely.geometry import shape,Polygon,LineString,Point,box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from pyproj import Geod
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'; F=P+'src/caliph.json'; E=Geod(ellps='WGS84'); A=lambda g:0 if g.is_empty else abs(E.geometry_area_perimeter(g)[0])/1e6; gs=lambda x:list(getattr(x,'geoms',[x])); O=(23.982,22.0)
geo=json.loads(subprocess.check_output(['node','-e',"const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"],cwd=P))
fe=[f for f in geo['features'] if f.get('geometry')]; G={f['properties']['n']:shape(f['geometry']).buffer(0) for f in fe}
C=json.load(open(F)); assert C['cau']['km2']<13e6,'run tools/v555_v2_caucasus.py first'; polys=[Polygon(r[0],r[1:]) for r in C['cau']['polys']]; V=unary_union([p.buffer(0) for p in polys])
nl=[r for r in json.load(open(P+'src/four_rivers.json'))['rivers'] if r['k']=='nile'][0]['parts']; L=unary_union([LineString(c) for c in nl if len(c)>1])
LK={f['properties'].get('name'):shape(f['geometry']).buffer(0) for f in json.load(open(P+'lakes.geojson'))['features']}; LK={n:LK[n] for n in('Lake Victoria','Lake Kyoga','Lake Albert','Lake Tana')}
AS={'Yemen','Saudi Arabia','Oman','Israel','Palestine','Jordan'}; AF=unary_union([g for n,g in G.items() if n not in AS and g.intersects(box(12,-14,52,23))]+list(LK.values())); AF=unary_union([AF,Point(39.668,-4.045).buffer(.045),Point(40.90,-2.27).buffer(.06),Point(40.95,-2.18).buffer(.05)])   # Mombasa's island and the Lamu islands, missing from the base map (as tools/v481)
B=V.intersection(box(12,-10,52,22)).intersection(AF).difference(G['Libya']).buffer(0); HI=unary_union([L.buffer(.02),*LK.values()]).difference(V.buffer(.04)).simplify(.004)
lo,hi=1,2.6
for _ in range(13):
    m=(lo+hi)/2; T=shapely.affinity.scale(B,m,m,origin=O).buffer(.002)
    if HI.difference(T).area<1e-4: hi=m
    else: lo=m
s=float(os.environ.get('SCALE') or hi); X=shapely.affinity.scale(B,s,s,origin=O).intersection(AF)
land=AF.difference(V); add=X.difference(V).buffer(-.03).buffer(.03).intersection(land); add=unary_union([q for q in gs(add) if q.distance(V)<.001 or A(q)>5000])   # hairline slivers of the enlarged piece dropped
near=box(20,-14,52,16); tot=unary_union([V.buffer(.002),add]); cl=tot.intersection(near).buffer(.06).buffer(-.06).difference(tot).intersection(land)   # thin slits between the old piece and the new land close
left=[q for q in gs(land.intersection(box(33,-6,52,12)).difference(unary_union([tot,cl]))) if A(q)<8000 and q.distance(tot)<.001 and not q.intersects(box(39.05,-6.6,40,-4.8))]   # coast pieces the enlarged line cuts off from the rest of the land
print('scale',round(s,4),'| slits',round(A(cl)),'| cut-off coast pieces',[(round(A(q)),[round(c,1) for c in q.centroid.coords[0]]) for q in left if A(q)>20])
add=unary_union([add,cl,*left]).buffer(.003,quad_segs=2).simplify(.0007); hit=[i for i,p in enumerate(polys) if p.intersects(add)]; out=[]
for q in gs(unary_union([polys[i] for i in hit]+[add])):
    if A(q)<60 and not any(polys[i].intersects(q) for i in hit): continue
    ro=lambda r:[(round(x,3),round(y,3)) for x,y in r.coords]; q=orient(Polygon(ro(q.exterior),[ro(h) for h in q.interiors if A(Polygon(h))>=5000]),1.0)
    if not q.is_valid: q=orient(max(gs(q.buffer(0)),key=A),1.0)
    out.append([[list(c) for i,c in enumerate(r.coords) if i==0 or c!=r.coords[i-1]] for r in [q.exterior,*q.interiors]])
R=[r for i,r in enumerate(C['cau']['polys']) if i not in hit]; R[min(hit):min(hit)]=out; nu=unary_union([Polygon(r[0],r[1:]).buffer(0) for r in R]); D=nu.difference(V)
S=[dict(x) for x in C['cau']['states']]; have={x['id'] for x in S}
for f in fe:
    n=f['properties']['n']; g=G[n]
    if f.get('id') in have or not g.intersects(D): continue
    pc=round(100*A(nu.intersection(g))/A(g)); 
    if pc>=1 and A(nu.intersection(g))>200: S.append({'id':f['id'],'n':n,'km2':round(A(g)),'pct':pc}); print('  ',n,pc,'%',round(A(nu.intersection(g))))
S.sort(key=lambda x:-x['km2']*(x['pct'] if x['id']!='DBT' else 100)); C['cau']={**C['cau'],'polys':R,'km2':round(sum(A(Polygon(r[0],r[1:])) for r in R)),'states':S}
print('valid',all(Polygon(r[0],r[1:]).is_valid for r in R),'| old land lost',round(A(V.difference(nu)),3),'| added',round(A(D)),'| km2 now',C['cau']['km2'],'| pieces',[round(A(Polygon(o[0]))) for o in out])
print('Nile outside km',round(E.geometry_length(L.difference(nu))/1e3,2),{n:round(A(g.difference(nu)),1) for n,g in LK.items()})
print({n:nu.contains(Point(x,y)) for n,x,y in [('Kampala',32.58,.32),('Kigali',30.06,-1.95),('Bujumbura',29.36,-3.38),('Gitega',29.93,-3.43),('Mwanza',32.9,-2.52),('Nairobi',36.82,-1.29),('Mombasa',39.67,-4.05),('Lamu',40.9,-2.27),('Tanga',39.1,-5.07),('Dar es Salaam',39.28,-6.8),('Goma',29.22,-1.66),('Bukavu',28.86,-2.5),('Arusha',36.68,-3.37),('Kisangani',25.19,.52),('Bangui',18.56,4.36)]})
json.dump(C,open(F+'.tmp','w'),separators=(',',':'),ensure_ascii=False); os.replace(F+'.tmp',F)
