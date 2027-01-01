"""after land.py: the dug canals of Suez and Corinth are not sea. They stay on the map as the thin water lines they were, so the land on both banks is one piece (the Bitter Lakes are drawn as lakes)"""
import shapely; from shapely.geometry import Polygon,LineString
s=.55/700; f=lambda x,y:(32.2+x*s,31.35-y*s)
SUEZ=Polygon([f(122,172),f(204,172),f(215,700),f(500,1200),f(500,1755),f(80,1755),f(80,260),f(122,215)]); COR=LineString([(22.9623,37.9508),(23.0086,37.9173)]).buffer(.0015)
for n,F in(('30_20',SUEZ),('30_30',SUEZ),('20_30',COR)):
    x,y=map(int,n.split('_')); p=f'land/{n}.wkb'; L=shapely.from_wkb(open(p,'rb').read()); g=shapely.unary_union([L,shapely.intersection(F,shapely.box(x,y,x+10,y+10))]); g=shapely.unary_union([q for q in shapely.get_parts(shapely.make_valid(g)) if q.geom_type in('Polygon','MultiPolygon')]); print(n,round((g.area-L.area)*12391*.87,1),'km2'); open(p,'wb').write(shapely.to_wkb(g))
