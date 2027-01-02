"""Version 565, last form ("The shape looks awkward make sure it look whole and complete"): line.py's west side and the whole of northern Tanzania down to south.py's line; towns on the line whole, Zanzibar whole."""
import sys,pickle,os; sys.path.insert(0,'../land'); from base import *
import urllib.request as U
D=pickle.load(open('ex1.pkl','rb')); V0,W1,N=pickle.load(open('../v563/sh.pkl','rb'))['V'],D['new'],D['N']; F={f[1]:f[2] for f in feats('../land563/geo2_v561.json')}; TZ=F['Tanzania']
L=pickle.load(open('south.pkl','rb')); c=np.vstack([[(28.5,-5.22),(29.6,-5.22)],L[3:-3],[(39.0,-6.1),(41,-6.1)]])
# general line: rounded over about 4 km
d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; t=np.arange(0,d[-1],.01); q=np.column_stack([np.interp(t,d,c[:,0]),np.interp(t,d,c[:,1])]); k=np.exp(-.5*(np.arange(-9,10)/3)**2); k/=k.sum(); q[9:-9]=np.column_stack([np.convolve(q[:,i],k,'valid') for i in(0,1)])
S=Polygon(np.vstack([q,[(41,0),(28.5,0)]]))
T=[('Tabora',32.81,-5.02,.10),('Urambo',32.07,-5.07,.05),('Kaliua',31.79,-5.06,.045),('Uvinza',30.39,-5.10,.04),('Kondoa',35.78,-4.90,.04),('Handeni',38.02,-5.43,.04),*[tuple(x) for x in (json.load(open('towns2.json')) if os.path.exists('towns2.json') else [])]]
b=shapely.union_all([shapely.Point(x,y).buffer(r) for n,x,y,r in T]); S=shapely.union_all([S,b]); S=shapely.union_all([S,S.buffer(.2).buffer(-.2).intersection(b.buffer(.16))]); S=S.buffer(.02).buffer(-.04).buffer(.02).simplify(.001)
P=TZ.intersection(S); P=shapely.union_all([p for p in shapely.get_parts(P) if p.geom_type=='Polygon'])
NV=shapely.union_all([W1,P]); NV=shapely.union_all([NV,*[Polygon(r) for p in shapely.get_parts(NV) for r in p.interiors if Polygon(r).centroid.y<20]])
isl=[g for g in shapely.get_parts(TZ) if g.centroid.x>39 and g.centroid.y>-6.7 and g.area<.5]; NV=shapely.union_all([NV,*isl])
A=NV.difference(V0); print({n:round(100*NV.intersection(h).area/h.area,1) for n,h in F.items() if A.intersection(h).area>1e-4}); print('Nile outside',round(N.difference(NV.buffer(1e-4)).length*111,2),'pieces',[(round(p.area*12300),[round(a,2) for a in p.centroid.coords[0]]) for p in sorted(shapely.get_parts(A),key=lambda p:-p.area)[:9]]); D['new']=NV; pickle.dump(D,open('ex.pkl','wb'))
R=shapely.intersection(NV.boundary,shapely.box(28,-7,40,4)).difference(shapely.union_all([h.boundary for h in F.values() if h.intersects(shapely.box(28,-7,40,6))]).buffer(.002)); pickle.dump(R,open('ridge.pkl','wb')); print('drawn line km',round(R.length*111))
X=json.load(open('towns_all.json'))+(json.load(open('towns_s.json')) if os.path.exists('towns_s.json') else [])
print([(n,c,p,round(x,3),round(y,3),'in' if NV.contains(shapely.Point(x,y)) else 'OUT',round(R.distance(shapely.Point(x,y))*111,1)) for n,c,p,x,y,k in X if y<-4 and (c in('town','city') or (p or 0)>8000) and R.distance(shapely.Point(x,y))*111<6])
