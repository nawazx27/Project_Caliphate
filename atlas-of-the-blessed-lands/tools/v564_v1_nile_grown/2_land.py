import pickle,json,sys,subprocess
from base import *
D=pickle.load(open('../v563/ex.pkl','rb')); C=json.load(open('../land/cal561.json')); C['shj']['polys']=[[[list(map(float,q)) for q in shapely.get_coordinates(r)] for r in(p.exterior,*p.interiors)] for p in shapely.get_parts(D['new']) if p.geom_type=='Polygon' and p.area>1e-7]; json.dump(C,open('cal563.json','w'))
subprocess.run([sys.executable,'part1.py'],check=True,stdout=subprocess.DEVNULL)
n,r=pickle.load(open('../land/part.pkl','rb')); n1,r1=pickle.load(open('part1.pkl','rb')); o={(a[0],a[1]):a for a in r}; print('status changed',[(n[a[1]][1],o[a[0],a[1]][2],a[2]) for a in r1 if o[a[0],a[1]][2]!=a[2]])
T={'DR Congo','Central African Rep.','Tanzania','Chad','Burundi','Kenya','Uganda','Rwanda'}
pickle.dump((n,[a if a[0]!='shj' or n[a[1]][1] not in T else next(b for b in r1 if b[1]==a[1]) for a in r]),open('part.pkl','wb'))
