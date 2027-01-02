import sys,json; L='/tmp/claude-0/s/179990649047/scratchpad/land563/'; sys.path.insert(0,L); from base import *; from pyproj import Geod
C=json.load(open(L+'cal562.json')); O=json.load(open(L+'out.json'))
for k,v in O.items(): C[k]['polys']=v
G=Geod(ellps='WGS84'); o=shapely.geometry.polygon.orient; A=lambda g:0 if g.is_empty else abs(G.geometry_area_perimeter(o(g) if g.geom_type=='Polygon' else shapely.MultiPolygon([o(p) for p in g.geoms]))[0])/1e6
V=outline(C['shj']['polys']); S=C['shj']['states']; have={s['id'] for s in S}
for i,n,g in feats('geo2.json'):
    if n in('Kenya','Uganda','Rwanda','Burundi','Tanzania','DR Congo','Central African Rep.','Chad'): assert i not in have; a=A(g); p=round(100*A(PO(shapely.intersection(V,g)))/a); print(n,p); S.append({'id':i,'n':n,'km2':round(a),'pct':p})
S.sort(key=lambda x:-x['km2']*x.get('pct',100)); json.dump(C,open('src/caliph.json','w'),separators=(',',':'),ensure_ascii=False)
