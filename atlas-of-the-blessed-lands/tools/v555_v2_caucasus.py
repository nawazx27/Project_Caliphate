"""Version 555 (Nawaz: "Preview whole Azerbaijan, Georgia and Armenia in v1" ... "Make this the new v2"): the outline of the new V2, CALIPH.cau =
V1 (shj) + Azerbaijan, Georgia and Armenia, each whole + what else lies on land inside the red line of his Whole Azerbaijan map (tools/data/v496_whole_azerbaijan_redline.geojson: the coast to Derbent).
Always built afresh from V1, so RUN IT AGAIN AFTER ANY CHANGE OF V1; then tools/v386_areas_ellipsoid.py and tools/v555_nature_six.py. V1 itself is not touched. About 12 s."""
import json,subprocess,os
from shapely.geometry import shape,Polygon,Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from pyproj import Geod
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'; F=P+'src/caliph.json'; A=lambda g:abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0])/1e6
geo=json.loads(subprocess.check_output(['node','-e',"const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"],cwd=P))
N={f['properties']['n']:shape(f['geometry']).buffer(0) for f in geo['features'] if f['properties']['n'] in('Azerbaijan','Armenia','Georgia','Russia','Iran','Türkiye','Iraq')}
g=json.load(open(P+'tools/data/v496_whole_azerbaijan_redline.geojson')); red=unary_union([shape(f['geometry']).buffer(0) for f in g.get('features',[{'geometry':g.get('geometry',g)}])])
land=unary_union(list(N.values())); red=red.intersection(land); C=json.load(open(F)); V1=C['shj']; polys=[Polygon(r[0],r[1:]) for r in V1['polys']]; old=unary_union([p.buffer(0) for p in polys]); gs=lambda x:list(getattr(x,'geoms',[x]))
new=unary_union([q for q in gs(unary_union([red,N['Azerbaijan'],N['Armenia'],N['Georgia']]).difference(old.buffer(.0005))) if A(q)>.02]); add=new.buffer(.003,quad_segs=2).simplify(.0007)
hit=[i for i,p in enumerate(polys) if p.intersects(add)]; out=[]
for q in gs(unary_union([polys[i] for i in hit]+[add])):
    ro=lambda r:[(round(x,3),round(y,3)) for x,y in r.coords]; holes=[h for h in q.interiors if A(Polygon(h))>=5000]   # the Sea of Marmara stays water; slits close
    q=orient(Polygon(ro(q.exterior),[ro(h) for h in holes]),1.0)
    if not q.is_valid: q=orient(max(gs(q.buffer(0)),key=A),1.0)
    out.append([[list(c) for i,c in enumerate(r.coords) if i==0 or c!=r.coords[i-1]] for r in [q.exterior,*q.interiors]])
R=[r for i,r in enumerate(V1['polys']) if i not in hit]; R[min(hit):min(hit)]=out; nu=unary_union([Polygon(r[0],r[1:]).buffer(0) for r in R]); G=nu.difference(old)
st={s['id']:s for s in C['me9']['states']}; dag=A(G.intersection(N['Russia']))
S=[dict(s) for s in V1['states']]+[dict(st[i]) for i in('031','268','051')]+[{'id':'DBT','n':'Russia: Derbent (Bāb al-Abwāb) and the coast south of it','km2':round(dag,-2),'pct':0.02}]
S.sort(key=lambda s:-s['km2']*(s['pct'] if s['id']!='DBT' else 100)); C['cau']={'polys':R,'km2':round(sum(A(Polygon(r[0],r[1:])) for r in R)),'states':S}
print('valid',all(Polygon(r[0],r[1:]).is_valid for r in R),'V1 lost',round(A(old.difference(nu)),3),'km2; added',round(A(G)),'red line held',round(100*A(nu.intersection(red))/A(red),2),'%; Russia',round(dag))
for n,c in N.items(): print(' ',n,'held',round(100*A(nu.intersection(c))/A(c),2),'%')
v3=unary_union([Polygon(r[0],r[1:]).buffer(0) for r in C['me9']['polys']]); print('new land outside the next version (me9)',round(A(G.intersection(land).difference(v3)),1),'km2')
print({n:nu.contains(Point(x,y)) for n,x,y in [('Baku',49.87,40.4),('Tbilisi',44.79,41.72),('Yerevan',44.51,40.18),('Batumi',41.64,41.64),('Sokhumi',41.02,43.0),('Tskhinvali',43.96,42.23),('Nakhchivan',45.41,39.21),('Derbent',48.29,42.06),('Sochi (out)',39.73,43.59),('Vladikavkaz (out)',44.68,43.02),('Makhachkala (out)',47.5,42.98)]})
json.dump(C,open(F+'.tmp','w'),separators=(',',':'),ensure_ascii=False); os.replace(F+'.tmp',F); print('states',len(S),'points',sum(len(r) for p in R for r in p))
