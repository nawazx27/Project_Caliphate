"""Version 553: natural lakes that Version 534's download of OpenStreetMap had missed (Lake Toba, the Syvash, the Dniester lagoon, lakes of Tibet and of the Kazakh steppe).
   NATURE_DATA=<folder> python3 tools/v553_missing_lakes.py      (after tools/v553_nature_data/gsw.py, which finds them; run once)
They were found by setting Natural Earth's lakes beside src/water.json. The shore is where water stood at least half of the time in 1984-2021 (JRC Global Surface Water,
Pekel et al. 2016). Reservoirs that are missing too (Kakhovka, emptied in 2023, Nagarjuna, Sirikit and others) are not added."""
import json,os,numpy as np
from scipy import ndimage as I
from rasterio import features,transform
from shapely.geometry import shape,Polygon
from shapely.ops import unary_union
from shapely import clip_by_rect
D=os.environ['NATURE_DATA']; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W=json.load(open(R+'/src/water.json')); assert not any(l['n']=='Danau Toba' for l in W['lakes']),'already added'
C=json.load(open(R+'/src/caliph.json')); VP=[Polygon(p[0],p[1:]).buffer(0) for k in('shj','sup') for p in C[k]['polys']]
HV=[Polygon(p[0]).buffer(0) for l in W['lakes'] for p in l['polys']]; miss=json.load(open(D+'/miss.json')); NE=[shape(f['geometry']).buffer(0) for f in json.load(open(R+'/lakes.geojson'))['features']]
NAT={0:'Danau Toba',1:'Siletiteniz',2:'Loch Ness',3:'Lake Débo',5:'Dniester Liman',7:None,13:'Lake Bunyonyi',14:'Schweriner See',17:'Jezioro Dąbie',18:'Aqqikkol',19:'Dabusun',20:'Gas Hu',21:'Hoh Xil',22:None,23:None,24:None,25:None,26:'Lumajangdong Co',27:'Gozha Co',28:None,29:'Ngangze Co',30:None,31:None,32:None,33:'Aksayqin',34:'Maraldy',35:'Teke',36:'Kyzylkak',37:'Zhalauly',39:'Zhabolat',41:'Kerey',45:None,48:'Koybagar',49:'Imantau',50:'Kalibek',51:'Kishi-Karoy',54:'Puma Yumco',65:'Syvash',67:'Kushmurun',69:'Kypshak',70:'Shalkar'}
n=0
for i,name in NAT.items():
    (km,nm,x,y,_),b=miss[i]; a=np.load(f'{D}/miss_{i}.npy'); f=((a>=50)&(a<=100)).astype('f4'); q=4 if a.size>4e6 else 2; h,w=f.shape; f=f[:h//q*q,:w//q*q].reshape(h//q,q,w//q,q).mean((1,3)); f=I.gaussian_filter(f,1.2)>.5
    px=(b[2]-b[0])/w*q; ne=next(g for g in NE if g.bounds[0]-.01<x<g.bounds[2]+.01 and g.bounds[1]-.01<y<g.bounds[3]+.01 and abs(g.representative_point().x-x)<.002 and abs(g.representative_point().y-y)<.002)
    near=lambda L:unary_union([clip_by_rect(o,b[0]-.1,b[1]-.1,b[2]+.1,b[3]+.1).buffer(0) for o in L if o.bounds[0]<b[2] and o.bounds[2]>b[0] and o.bounds[1]<b[3] and o.bounds[3]>b[1]]); V,have=near(VP),near(HV)
    g=unary_union([shape(s) for s,v in features.shapes(f.astype('u1'),mask=f,transform=transform.from_origin(b[0],b[3],px,px))]); g=[p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.intersects(ne)]
    u=unary_union(g).buffer(px*.8).buffer(-px*1.6).buffer(px*.8).simplify(.0016 if km<800 else .0025).intersection(V.buffer(.002)).difference(have.buffer(.004)); k=111.32**2*np.cos(np.radians(y))
    ps=[Polygon(p.exterior,[r for r in p.interiors if Polygon(r).area*k>1.5]) for p in (u.geoms if hasattr(u,'geoms') else [u]) if p.geom_type=='Polygon' and p.area*k>4]
    if not ps: print('nothing left of',i,name); continue
    W['lakes'].append({'n':name or '','polys':[[[[round(X,4),round(Y,4)] for X,Y in r.coords] for r in [p.exterior,*p.interiors]] for p in ps]}); n+=1; print(i,name,round(sum(p.area for p in ps)*k),'km2',sum(len(r.coords) for p in ps for r in [p.exterior,*p.interiors]),'points')
json.dump(W,open(R+'/src/water.json','w'),ensure_ascii=False,separators=(',',':')); print(n,'lakes added')
