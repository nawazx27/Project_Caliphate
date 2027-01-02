"""Version 563: cut to land; Zanzibar's two islands, Rwanda and the town of Bukavu whole"""
import sys,pickle; sys.path.insert(0,'../land'); from base import *
D=pickle.load(open('sh.pkl','rb')); V,T,AF,N=[D[k] for k in('V','T','AF','N')]; F={f[1]:f[2] for f in feats('../land/geo2_v561.json')}
NG={'Israel','Palestine','Jordan','Yemen','Saudi Arabia','Oman'}; X=T.intersection(AF).difference(shapely.box(50,-12,60,0))
X=shapely.union_all([p for p in shapely.get_parts(X) if p.geom_type=='Polygon'])
# islands of Kenya and Tanzania the line cuts are taken whole (Zanzibar's Unguja and Pemba)
isl=[p for n in('Kenya','Tanzania') for p in shapely.get_parts(F[n]) if p.area<2 and p.bounds[1]>-6.75]; print('islands',[(round(p.area*12300),[round(c,2) for c in p.centroid.coords[0]]) for p in isl if p.area>.005])
BK=Polygon([(28.845,-2.44),(28.79,-2.455),(28.775,-2.50),(28.795,-2.535),(28.80,-2.575),(28.84,-2.60),(28.88,-2.585),(28.93,-2.56),(28.95,-2.45)]).intersection(F['DR Congo'])   # the town of Bukavu whole
NV=shapely.union_all([V,X,*isl,F['Rwanda'],BK]); NV=NV.union(NV.intersection(shapely.box(27,-6,32,0)).buffer(.03).buffer(-.03).intersection(shapely.union_all([F[n] for n in('DR Congo','Burundi','Rwanda','Tanzania')]))); add=NV.difference(V); km=lambda g:round(g.area*12391*np.cos(np.radians(g.centroid.y))) if not g.is_empty else 0
ps=[p for p in shapely.get_parts(add) if p.geom_type=='Polygon']; ps.sort(key=lambda p:-p.area); print('added pieces',[(km(p),[round(c,2) for c in p.centroid.coords[0]]) for p in ps[:25]])
land=shapely.union_all([g for g in F.values() if g.intersects(shapely.box(17,-9,46,17))])
sl=land.difference(NV).intersection(shapely.box(17,-8,46,17)); print('left pieces',[(km(p),[round(c,2) for c in p.representative_point().coords[0]]) for p in sorted((q for q in shapely.get_parts(sl) if q.geom_type=='Polygon'),key=lambda p:-p.area)[:25]])
print('holes',[(km(Polygon(r)),[round(c,2) for c in Polygon(r).centroid.coords[0]]) for p in shapely.get_parts(NV) for r in p.interiors])
for n,g in F.items():
    a=add.intersection(g); 
    if a.area>1e-4: print(n,km(a),'km2; now',round(100*NV.intersection(g).area/g.area,1),'%')
print('Nile outside',round(N.difference(NV.buffer(.001)).intersection(shapely.box(20,-9,45,28)).length*111,1),'km')
for n,x,y in [('Kampala',32.58,.32),('Kigali',30.06,-1.95),('Bujumbura',29.36,-3.38),('Gitega',29.93,-3.43),('Mwanza',32.9,-2.52),('Nairobi',36.82,-1.29),('Mombasa',39.67,-4.05),('Tanga',39.1,-5.07),('Dar es Salaam',39.28,-6.8),('Bagamoyo',38.9,-6.44),('Zanzibar',39.2,-6.16),('Dodoma',35.74,-6.17),('Morogoro',37.66,-6.82),('Tabora',32.8,-5.02),('Kigoma',29.63,-4.88),('Goma',29.22,-1.66),('Bukavu',28.86,-2.5),('Uvira',29.14,-3.4),('Butembo',29.28,.13),('Bunia',30.25,1.56),('Isiro',27.62,2.77),('Buta',24.73,2.8),('Kisangani',25.19,.52),('Abeche',20.83,13.83),('Goz Beida',21.41,12.22),('Am Timan',20.28,11.04),('Birao',22.79,10.28),('Bria',21.99,6.54),('Bangassou',22.82,4.74),('Kasulu',30.1,-4.57),('Kibondo',30.7,-3.58),('Singida',34.74,-4.82),('Rutana',29.99,-3.93),('Bururi',29.62,-3.95),('Kondoa',35.78,-4.9),('Arusha',36.68,-3.37),('Biltine',20.92,14.53)]:
    q=shapely.Point(x,y); print(n,'in' if NV.contains(q) else 'OUT',round(NV.boundary.distance(q)*111),'km',end=' | ')
D['new']=NV; pickle.dump(D,open('sh.pkl','wb'))
