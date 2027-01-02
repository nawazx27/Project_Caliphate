"""Version 564: V1's own border GROWN from the point where the straight Sudan-Chad line ends (23.982 E 15.74 N; that point stays fixed).
Down the Darfur side the curves grow (K times) away from that point; from about 5 N on, the whole southern border (bump, corner, step at the coast) is the same line at nearly the same size, DX west and DY south."""
import sys,pickle; sys.path.insert(0,'../land'); from base import *
D=pickle.load(open('sh.pkl','rb')); V,AF,N=D['V'],D['AF'],D['N']; F={f[1]:f[2] for f in feats('../land/geo2_v561.json')}
FX,FY=23.982,15.74; DX,DY=2.3,7.95; B=max(shapely.get_parts(D['B0']),key=lambda p:p.area)
YB=4.9; R=1.6   # below YB everything moves alike; the change over is rounded over R degrees on either side
def soft(d):   # depth below the foot -> share of the move: straight up to 1, its corner rounded
    a=FY-YB; u=d/a; r=R/a; return np.where(u<1-r,u,np.where(u>1+r,1,u-(u-(1-r))**2/(4*r)))
def mv(c):
    x,y=c[:,0],c[:,1]; d=np.maximum(FY-y,0); t=soft(d); K=1+DY/(FY-YB); w=np.clip(1-(d-2)/8,0,1); w=w*w*(3-2*w)
    return np.column_stack([x+w*(K-1)*np.minimum(x-FX,0)-(1-w)*DX*np.minimum(1,t*1.15),y-DY*t])
T=shapely.transform(shapely.segmentize(B.intersection(shapely.box(0,-20,60,FY)),.05),mv); print('valid',shapely.is_valid_reason(T)); T=T.buffer(0)
NV=shapely.union_all([V,T.intersection(AF)]); NV=shapely.union_all([NV,*[Polygon(r) for p in shapely.get_parts(NV) for r in p.interiors if Polygon(r).centroid.y<20]])
ps=sorted((p for p in shapely.get_parts(NV.difference(V)) if p.geom_type=='Polygon'),key=lambda p:-p.area); print('added',[(round(p.area*12300),[round(a,2) for a in p.centroid.coords[0]]) for p in ps[:12]])
L=shapely.union_all([g for g in F.values() if g.intersects(shapely.box(17,-11,46,17))]).difference(NV).intersection(shapely.box(17,-10,46,17)); print('left',[(round(p.area*12300),[round(a,2) for a in p.representative_point().coords[0]]) for p in sorted((p for p in shapely.get_parts(L) if p.geom_type=='Polygon'),key=lambda p:-p.area)[:8]])
A=NV.difference(V); print({n:round(100*NV.intersection(g).area/g.area,1) for n,g in F.items() if A.intersection(g).area>1e-4}); print('Nile outside km',round(N.difference(NV.buffer(.001)).length*111,2),'V1 kept',V.difference(NV).area)
D['new']=NV; D['T']=T; D['V9']=D['loop']=Polygon(); pickle.dump(D,open('ex.pkl','wb'))
for n,x,y in [('Bujumbura',29.36,-3.38),('Mwanza',32.9,-2.52),('Arusha',36.68,-3.37),('Tanga',39.05,-5.07),('Dar',39.2,-6.83),('Kisangani',25.19,.52),('Kindu',25.92,-2.95),('Goma',29.22,-1.66),('Bukavu',28.86,-2.5),('Bangassou',22.82,4.74),('Bria',21.99,6.54),('Bambari',20.67,5.76),('Abeche',20.83,13.83),('Adre',22.2,13.47),('Goz Beida',21.41,12.22),('Am Timan',20.28,11.04),('Biltine',20.92,14.53),('Birao',22.79,10.3),('Ndele',20.65,8.41),('Gbadolite',21.0,4.28),('Lisala',21.5,2.15),('Bumba',22.47,2.19),('Buta',24.73,2.8),('Guereda',22.08,14.51),('Iriba',22.25,15.12)]: p=shapely.Point(x,y); print(n,'in' if NV.contains(p) else 'OUT',round(NV.boundary.distance(p)*111),end=' | ')
