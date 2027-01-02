"""Version 565: V1's south drawn as a surveyor would: back to today's borders of Version 562, plus the lands of the upper Nile.
Uganda, Rwanda, Burundi and Kenya whole, on their own borders (Lake Kivu, the Ruzizi, Lake Tanganyika, the Malagarasi; Kenya-Tanzania down to the Indian Ocean: "It should go all the way to the coast aswell"); in DR Congo and Tanzania the ridge that parts the Nile's water from the Congo's,
the Rift's and the Indian Ocean's (basin.py: Copernicus GLO-90 heights at 6 arc-seconds), generalised by about 1.5 km; towns on the ridge taken whole."""
import sys,pickle; sys.path.insert(0,'../land'); from base import *; import os
D=pickle.load(open('../v563/sh.pkl','rb')); V,AF,N=D['V'],D['AF'],D['N']; F={f[1]:f[2] for f in feats('../land563/geo2_v561.json')}; G=pickle.load(open('nile.pkl','rb'))
U3=shapely.union_all([F[n] for n in('Uganda','Rwanda','Burundi','Kenya')]); R3={n:F[n] for n in('DR Congo','Tanzania')}
G0=G.intersection(shapely.box(28.3,-5.5,37,3.6)); g=shapely.union_all([G0,U3])
T=json.load(open('towns.json')) if os.path.exists('towns.json') else []
g=shapely.union_all([g,*[shapely.Point(x,y).buffer(r) for n,x,y,r in T]])
sm=lambda g,r:g.buffer(r).buffer(-2*r).buffer(r)
TW=shapely.union_all([shapely.Point(x,y).buffer(r) for n,x,y,r in T]); o=g.buffer(-.045).buffer(.045); g=shapely.union_all([o,TW,U3]); g=shapely.union_all([g,g.buffer(.12).buffer(-.12).intersection(TW.buffer(.1))]); S=sm(g,.022).simplify(.0016)   # tongues under 10 km wide are not drawn, towns are
def chaikin(c,n=2):
    for _ in range(n): a,b=c[:-1],c[1:]; c=np.vstack([np.column_stack([.75*a+.25*b,.25*a+.75*b]).reshape(-1,2)]); c=np.vstack([c,c[:1]])
    return c
S=shapely.union_all([Polygon(chaikin(shapely.get_coordinates(p.exterior))).buffer(0) for p in shapely.get_parts(S) if p.area>.05])
X=[]
for n,c in R3.items():
    for p in shapely.get_parts(S.intersection(c)):
        if p.geom_type=='Polygon':
            q=p.buffer(-.02)
            if q.area>.02: X.append(p)
            elif p.area*12300>20: print('flap left out',n,round(p.area*12300),[round(a,2) for a in p.centroid.coords[0]])
X=shapely.union_all(X); X=shapely.union_all([max(shapely.get_parts(shapely.union_all([X,U3])),key=lambda p:p.area),U3])   # islands stay
NV=shapely.union_all([V,X]); NV=shapely.union_all([NV,*[Polygon(r) for p in shapely.get_parts(NV) for r in p.interiors if Polygon(r).centroid.y<20]])
A=NV.difference(V); print({n:round(100*NV.intersection(h).area/h.area,1) for n,h in F.items() if A.intersection(h).area>1e-4}); print('added pieces',[(round(p.area*12300),[round(a,2) for a in p.centroid.coords[0]]) for p in sorted(shapely.get_parts(A),key=lambda p:-p.area)[:6]])
print('Nile outside km',round(N.difference(NV.buffer(1e-4)).length*111,2)); D['new']=NV; pickle.dump(D,open('ex.pkl','wb'))
# the new line that is not a country border
L=NV.boundary.difference(shapely.union_all([h.boundary for h in F.values() if h.intersects(shapely.box(28,-6,38,6))]).buffer(.002)).intersection(shapely.box(28,-6,37,4)); print('ridge line km',round(sum(p.length for p in shapely.get_parts(L))*111)); pickle.dump(L,open('ridge.pkl','wb'))
