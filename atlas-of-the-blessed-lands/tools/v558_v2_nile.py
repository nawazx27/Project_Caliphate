"""Version 558 (Nawaz: "In v2 expand the current border from Sudan to the Horn of Africa to include all of Nile"): V2 (CALIPH.cau) takes in the rest of the Nile, on real borders:
Uganda, Rwanda, Burundi and Kenya, each whole; Tanzania's six regions round Lake Victoria (Kagera, Geita, Mwanza, Shinyanga, Simiyu, Mara: tools/data/v558_tanzania_lake_regions.geojson, Natural Earth
admin-1; the list of tools/v452) and all of Lakes Victoria, Kyoga and Albert, Lake Albert with the shore land in DR Congo up to his own line of Version 150. V1 is not touched.
RUN AGAIN after tools/v555_v2_caucasus.py (which builds V2 afresh from V1), then tools/v386_areas_ellipsoid.py and tools/v555_nature_six.py. Can be run again on its own result."""
import json,subprocess,os
from shapely.geometry import shape,Polygon,Point,LineString,box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from pyproj import Geod
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'; F=P+'src/caliph.json'; E=Geod(ellps='WGS84'); A=lambda g:0 if g.is_empty else abs(E.geometry_area_perimeter(g)[0])/1e6; gs=lambda x:list(getattr(x,'geoms',[x]))
geo=json.loads(subprocess.check_output(['node','-e',"const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"],cwd=P))
N={f['properties']['n']:shape(f['geometry']).buffer(0) for f in geo['features'] if f.get('geometry')}
C=json.load(open(F)); U=lambda k:unary_union([Polygon(r[0],r[1:]).buffer(0) for r in C[k]['polys']]); V3=U('me9'); polys=[Polygon(r[0],r[1:]) for r in C['cau']['polys']]; old=U('cau')
REG=unary_union([shape(f['geometry']).buffer(0) for f in json.load(open(P+'tools/data/v558_tanzania_lake_regions.geojson'))['features']])
LK={f['properties'].get('name'):shape(f['geometry']).buffer(0) for f in json.load(open(P+'lakes.geojson'))['features']}; LK={n:LK[n] for n in('Lake Victoria','Lake Kyoga','Lake Albert','Lake Tana')}
WH=['Uganda','Rwanda','Burundi','Kenya']; TZ=N['Tanzania'].intersection(unary_union([REG.buffer(.02).buffer(-.02),LK['Lake Victoria']]))
isl=V3.intersection(box(39,-5,42,-1.5)).intersection(N['Kenya'].buffer(.12)).difference(N['Tanzania'].buffer(.01)).difference(N['Somalia'].buffer(.01))   # Kenya's coast and islands as V3 holds them
alb=V3.intersection(N['DR Congo']).intersection(box(29.5,.5,31.6,3))   # Lake Albert's far shore, his line
isl=unary_union([isl,Point(39.668,-4.045).buffer(.045),Point(40.90,-2.27).buffer(.06),Point(40.95,-2.18).buffer(.05)])   # Mombasa's island and the Lamu islands, too small for the base map (as tools/v481)
new=unary_union([N[n] for n in WH]+[TZ,isl,alb,LK['Lake Albert']]); add=unary_union([q for q in gs(new.difference(old.buffer(.0005))) if A(q)>.02]).buffer(.003,quad_segs=2).simplify(.0007)
hit=[i for i,p in enumerate(polys) if p.intersects(add)]; out=[]
tot=unary_union([polys[i] for i in hit]+[add]); lam=box(40.5,-2.6,41.4,-1.7); tot=unary_union([tot,tot.intersection(lam).buffer(.05).buffer(-.05).intersection(lam)])   # the narrow slits between the Lamu islands and the shore close
for q in gs(tot):
    ro=lambda r:[(round(x,3),round(y,3)) for x,y in r.coords]; holes=[h for h in q.interiors if A(Polygon(h))>=5000]
    q=orient(Polygon(ro(q.exterior),[ro(h) for h in holes]),1.0)
    if not q.is_valid: q=orient(max(gs(q.buffer(0)),key=A),1.0)
    out.append([[list(c) for i,c in enumerate(r.coords) if i==0 or c!=r.coords[i-1]] for r in [q.exterior,*q.interiors]])
R=[r for i,r in enumerate(C['cau']['polys']) if i not in hit]; R[min(hit):min(hit)]=out; nu=unary_union([Polygon(r[0],r[1:]).buffer(0) for r in R]); G=nu.difference(old)
st={s['n']:s for s in C['me9']['states']}; a180=next(s for s in C['me9']['states'] if s['id']=='180_A'); ids={a180['id'],*[st[n]['id'] for n in WH+['Tanzania']]}
S=[dict(s) for s in C['cau']['states'] if s['id'] not in ids]+[dict(st[n]) for n in WH]+[{**st['Tanzania'],'pct':round(100*A(nu.intersection(N['Tanzania']))/A(N['Tanzania']))},dict(a180)]
S.sort(key=lambda s:-s['km2']*(s['pct'] if s['id']!='DBT' else 100)); C['cau']={**C['cau'],'polys':R,'km2':round(sum(A(Polygon(r[0],r[1:])) for r in R)),'states':S}
print('valid',all(Polygon(r[0],r[1:]).is_valid for r in R),'| old land lost',round(A(old.difference(nu)),3),'| added',round(A(G)),'| km2 now',C['cau']['km2'],'| holes',[len(r)-1 for r in out],'pieces',len(out),'hit',len(hit))
print({n:round(100*A(nu.intersection(N[n]))/A(N[n]),2) for n in WH+['Tanzania','DR Congo','South Sudan','Ethiopia','Somalia']},{n:round(A(g.difference(nu)),1) for n,g in LK.items()},'new land outside V3',round(A(G.intersection(unary_union(list(N.values()))).difference(V3)),1))
nl=[r for r in json.load(open(P+'src/four_rivers.json'))['rivers'] if r['k']=='nile'][0]['parts']; L=unary_union([LineString(p) for p in nl if len(p)>1]); lo=L.difference(nu); print('Nile outside V2 km',round(E.geometry_length(lo)/1e3,2),[tuple(round(v,3) for v in q.centroid.coords[0]) for q in gs(lo)][:6] if not lo.is_empty else '')
print({n:nu.contains(Point(x,y)) for n,x,y in [('Kampala',32.58,.32),('Jinja',33.2,.43),('Kigali',30.06,-1.95),('Bujumbura',29.36,-3.38),('Gitega',29.93,-3.43),('Mwanza',32.9,-2.52),('Bukoba',31.81,-1.33),('Nairobi',36.82,-1.29),('Mombasa',39.67,-4.05),('Lamu',40.9,-2.27),('Dar es Salaam (out)',39.28,-6.8),('Goma (out)',29.22,-1.66),('Arusha (out)',36.68,-3.37)]})
json.dump(C,open(F+'.tmp','w'),separators=(',',':'),ensure_ascii=False); os.replace(F+'.tmp',F)
