"""Version 551: the "Nature restored" layer of V1 (all human damage reversed), a picture and a list of waters.
   NATURE_DATA=<folder> python3 tools/v551_nature.py      (about a minute)
The folder holds what tools/v551_nature_data/*.py fetch (run clim, cover, gsw, gsw2, dem, olddem in that order, once):
  clim.npz    rain and warmth 1990-2019 (ERA5, WeatherBench2)      cover.npy  land cover 2021 (ESA WorldCover)
  gsw_*.npy   where water has stood 1984-2021 (JRC)                dem_*.npy  ground heights (Copernicus DEM 90 m)
Writes  relief/nature.webp   the green cover, in Mercator rows, spread a little past V1's line (the page clips it to V1)
        src/nature.json      its box; the lakes at full size and the drained lakes; the marshes; the lakes of today left out
                             (reservoirs, and lakes drawn at full size instead); the shares of V1
Method: aridity index of de Martonne, rain/(warmth+10), with the author's assistant's own cut-offs: under 2 desert, 2-5 desert shrubs,
5-13 grass and steppe, 13-35 (46 south of 20 N) open woodland and savanna, above that forest; colder than 5 C steppe. Farmland on
the desert river plains becomes floodplain; trees and wetlands of today are kept. A sketch of what could grow, not a map of a past date."""
import json,os
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as I
from rasterio import features,transform
from shapely.geometry import shape,Polygon,Point,MultiPolygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
D=os.environ['NATURE_DATA']+'/'; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
X0,X1,Y0,Y1=15,66,-6,45; G=np.load(D+'cover.npy'); H,W=G.shape; s=W/(X1-X0)
polys=json.load(open(R+'src/caliph.json'))['shj']['polys']; V=unary_union([Polygon(p[0],p[1:]).buffer(0) for p in polys])
im=Image.new('L',(W,H)); d=ImageDraw.Draw(im)
for p in polys:
    for i,r in enumerate(p): d.polygon([((x-X0)*s,(Y1-y)*s) for x,y in r],fill=0 if i else 1)
M=np.asarray(im)>0
yy=(Y1-(np.arange(H)+.5)/s).astype('f4'); xx=(X0+(np.arange(W)+.5)/s).astype('f4'); w=(111.32/s)**2*np.cos(np.radians(yy))
c=np.load(D+'clim.npz'); la,lo,P,T=c['lat'],c['lon'],c['P'],c['T']
if la[0]<la[-1]: la,P,T=la[::-1],P[::-1],T[::-1]
gy=(la[0]-yy)/(la[0]-la[1])
def up(a):
    a=I.map_coordinates(a,[gy[:,None].repeat(len(lo),1),np.arange(len(lo))[None].repeat(H,0)],order=1); return np.stack([np.interp(xx,lo,r) for r in a]).astype('f4')
T=up(T); dm=up(P); dm/=np.maximum(T+10,5)
N=np.full((H,W),5,'u1'); N[dm>=2]=4; N[dm>=5]=3; N[dm>=13]=2; N[dm>=np.where(yy>20,35,46)[:,None]]=1; N[(T<5)&(dm>=5)]=3
farm=np.isin(G,(40,50)); YY=yy[:,None]; XX=xx[None]
fl=farm&(dm<7)&(((XX>29.2)&(XX<33.3)&(YY>22)&(YY<31.8))|((XX>30)&(XX<34.6)&(YY>15.6)&(YY<=22))|((XX>41.5)&(XX<49.3)&(YY>30)&(YY<34.8)))
fl&=I.uniform_filter(fl.astype('f4'),9)>.35; q,k=I.label(I.binary_dilation(fl,iterations=3)); z=I.sum(fl,q,range(1,k+1))*(.555**2)*.87; fl&=np.isin(q,1+np.where(z>1500)[0]); N[fl]=7
t=np.isin(G,(10,95)); N[t&(N>=3)&(N!=7)]=2; N[G==90]=6
m=M&(G>0); ar={i:float(((N==i)&m).sum(1)@w) for i in range(1,8)}; tot=sum(ar.values())
nm=['','forest','woodland','grass','shrubs','desert','wetland','floodplain']; share={nm[i]:round(100*a/tot,2) for i,a in ar.items()}; print(share,'farms and towns today',round(float((farm&m).sum(1)@w)/1e6,2),'M km2; trees today',round(float((t&m).sum(1)@w)/1e6,2))
del T,dm,farm,fl,t
# the classes outside V1 are cleared, then V1's own spread 0.15 degree past its line, so the page's clip never shows a pale seam
dist,ix=I.distance_transform_edt(~m[::2,::2],return_indices=True); n2=np.where(m,N,0)[::2,::2]; n2=n2[ix[0],ix[1]]; n2[dist>.15*s/2]=0; del dist,ix
col={1:(28,80,42,222),2:(88,142,62,205),3:(160,178,88,180),4:(196,190,120,110),6:(62,138,132,205),7:(58,132,88,215)}
A=np.zeros(n2.shape+(4,),'f4')
for i,(r,g,b,a) in col.items():
    al=I.gaussian_filter((n2==i).astype('f4'),1.3)*(a/255); A[...,0]+=al*r; A[...,1]+=al*g; A[...,2]+=al*b; A[...,3]+=al
A[...,:3]/=np.maximum(A[...,3:],1e-6); A[...,3]*=255
b=V.bounds; B=[max(X0,np.floor((b[0]-.2)*10)/10),max(Y0,np.floor((b[1]-.2)*10)/10),min(X1,np.ceil((b[2]+.2)*10)/10),min(Y1,np.ceil((b[3]+.2)*10)/10)]; h2=s/2
A=A[round((Y1-B[3])*h2):round((Y1-B[1])*h2),round((B[0]-X0)*h2):round((B[2]-X0)*h2)]
mer=lambda y:np.log(np.tan(np.pi/4+np.radians(y)/2)); PW=2800; PH=round(PW*(mer(B[3])-mer(B[1]))/np.radians(B[2]-B[0]))
my=mer(B[3])-(np.arange(PH)+.5)/PH*(mer(B[3])-mer(B[1])); lat=np.degrees(2*np.arctan(np.exp(my))-np.pi/2); gx=(np.arange(PW)+.5)/PW*A.shape[1]-.5; gr=(B[3]-lat)*h2-.5
A[...,:3]*=A[...,3:]/255; out=np.stack([I.map_coordinates(A[...,j],np.meshgrid(gr,gx,indexing='ij'),order=1,mode='nearest') for j in range(4)],-1); out[...,:3]/=np.maximum(out[...,3:]/255,1e-6)
Image.fromarray(out.clip(0,255).astype('u1')).save(R+'relief/nature.webp',quality=82,alpha_quality=82,method=6); print('picture',PW,PH,round(os.path.getsize(R+'relief/nature.webp')/1024),'KB box',B)
# waters
def vec(f,x0,y1,px,tol,small):
    g=[shape(a) for a,v in features.shapes(f.astype('u1'),mask=f,transform=transform.from_origin(x0,y1,px,px)) if v==1]
    u=unary_union(g).buffer(px*.8).buffer(-px*1.6).buffer(px*.8).simplify(tol).intersection(V)   # rounds the pixel steps, then keeps to V1
    ps=[p for p in (u.geoms if hasattr(u,'geoms') else [u]) if p.geom_type=='Polygon']
    return [Polygon(p.exterior,[r for r in p.interiors if Polygon(r).area>small/2]) for p in ps if p.area>small]
km=lambda ps:sum(p.area*111.32**2*np.cos(np.radians(p.centroid.y)) for p in ps)
J={'marsh':(45.6,30.05,49.2,32.4),'urmia':(44,36,47,39),'dead':(35,30,36,33),'hamun':(60.7,30.1,62.0,31.7),'fars':(52.2,29.0,54.6,30.0),'gavkhuni':(52.5,32.0,53.2,32.5),'tuz':(32.8,38.2,34.3,39.3),'burdur':(29.4,37.3,30.0,38.3),'burdur2':(30.0,37.3,30.6,38.3),'aksehir':(31.0,37.3,32.3,38.9),'marmara':(27.8,38.5,28.2,38.75),'sultan':(35.0,38.1,35.6,38.5)}
lakes,marsh=[],[]
for n,(x0,y0,x1,y1) in J.items():
    if n in('urmia','dead'):
        a=np.load(D+f'dem_{n}.npy'); L,sd=(1278,(45.4,37.8)) if n=='urmia' else (-395,(35.5,31.5)); l,_=I.label(a<=L); f=l==l[int((y1-sd[1])*1200),int((sd[0]-x0)*1200)]; f=I.binary_closing(f,iterations=3); px=1/1200
    else:
        a=np.load(D+f'gsw_{n}.npy'); g=((a>0)&(a<=100)).astype('f4')
        if n=='marsh': g[int((32.4-30.42)*4000):,int((48.55-45.6)*4000):]=0   # the sea inlets by Bandar Imam
        h,v=g.shape; g=g[:h//4*4,:v//4*4].reshape(h//4,4,v//4,4).mean((1,3)); px=.001; f=I.gaussian_filter(g,2.2)>.42; l,k=I.label(f); z=I.sum(f,l,range(1,k+1))
        f=np.isin(l,1+np.where(z*(.11132**2)*np.cos(np.radians(y0))>(60 if n=='marsh' else 12))[0]); f=I.binary_fill_holes(f)
    ps=vec(f,x0,y1,px,.0025 if n=='marsh' else .0018,.0008); (marsh if n in('marsh','hamun','sultan') else lakes).extend(ps); print(n,round(km(ps)),'km2',sum(len(p.exterior.coords) for p in ps),'points')
for n,(x,y),bb,L in [('hula',(35.61,33.08),(35,33),70),('amik',(36.33,36.35),(36,36),82),('karla',(22.83,39.49),(22,39),50)]:
    a=I.median_filter(np.load(D+f'dem_{n}.npy'),5); r,q=int((bb[1]+1-y)*1200),int((x-bb[0])*1200); l,_=I.label(a<=L); z=l[r-12:r+12,q-12:q+12]; f=l==np.bincount(z[z>0]).argmax(); f=I.binary_fill_holes(I.binary_closing(f,iterations=2)); ps=vec(f,bb[0],bb[1]+1,1/1200,.0015,.0008); lakes+=ps; print(n,round(km(ps)),'km2')
# today's lakes in V1: the natural ones stay; reservoirs go (by name and place, checked one by one); those now drawn at full size go too
NAT=['Van Gölü','ጣና','Abaya','Beyşehir','Eğirdir','الحبانية','Охридско','Lac Abbe','Chamo','Shalla','İznik','Преспанско','قارون','Langano','כנרת','Abiata','Manyas','Çıldır','Burdur','ገመሪ','Uluabat','Afrera','Erçek','Τριχωνίδα','أم النعاج','النجف','Hazar','Βόλβη','Bafa','Köyceğiz','Işıklı','پریشان','الحمّار','Sapanca','Karamık','Assal','Turkana','Nazik','انزلی','Lake No','Durugöl']
import re
WL=json.load(open(R+'src/water.json'))['lakes']; dams=unary_union([Polygon(p[0]).buffer(0) for l in WL if re.search('Baraj|Stausee|[Rr]eservoir|سد',l['n'] or '') for p in l['polys']]).intersection(V)
cut=lambda ps:[q for p in ps for q in ([p] if not p.intersects(dams) else [g for g in (lambda u:u.geoms if hasattr(u,'geoms') else [u])(p.difference(dams.buffer(.03))) if g.area>.0008])]
lakes,marsh=cut(lakes),cut(marsh); print('full size, dam lakes taken out:',round(km(lakes)),'km2 of lakes,',round(km(marsh)),'km2 of marsh')
off,keep,gone=[],[],[]; full=unary_union(lakes+marsh)
for l in WL:
    for p in l['polys']:
        g=Polygon(p[0]).buffer(0)
        if g.is_empty or not V.intersects(g) or g.intersection(V).area<.3*g.area and 'Turkana' not in (l['n'] or ''): continue
        a=g.representative_point(); kkm=round(km([g])); over=g.intersection(full).area/g.area; nat=any(q in (l['n'] or '') for q in NAT)
        if over>.5: off.append([round(a.x,4),round(a.y,4)]); gone.append(('at full size',kkm,l['n']))
        elif nat: keep.append((kkm,l['n']))
        else: off.append([round(a.x,4),round(a.y,4)]); gone.append(('reservoir',kkm,l['n']))
print('KEPT',len(keep),sorted(keep,reverse=True)); print('AT FULL SIZE',[q[1:] for q in gone if q[0]!='reservoir']); print('LEFT OUT',len(gone),sorted([q[1:] for q in gone if q[0]=='reservoir'],reverse=True))
rnd=lambda ps:[[[[round(x,3),round(y,3)] for x,y in r.coords] for r in [p.exterior,*p.interiors]] for p in ps]
json.dump({'note':'Version 551 (tools/v551_nature.py): the "Nature restored" layer of V1','box':[float(v) for v in B],'share':share,'lakes':rnd(lakes),'marsh':rnd(marsh),'off':off},open(R+'src/nature.json','w'),separators=(',',':')); print('nature.json',round(os.path.getsize(R+'src/nature.json')/1024),'KB; off',len(off))
