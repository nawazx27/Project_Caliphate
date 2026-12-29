"""Version 552: "Nature restored" for V2 (Nawaz: "Natural earth v2", then "Yes" to the preview). As tools/v551_nature.py, for V2's much larger land.
   NATURE_DATA=<folder> PART=pic python3 tools/v552_nature_v2.py  &  NATURE_DATA=<folder> PART=water python3 tools/v552_nature_v2.py     (side by side, about a minute)
The folder holds the lake files of tools/v551_nature_data (gsw, gsw2, dem, olddem) and then what tools/v552_nature_data/ fetches (clim, cover, dem).
Writes relief/nature-v2.webp and, once both parts are done, src/nature2.json. V1 keeps its own, finer picture (Version 551).
Other than in Version 551: in the cold-winter lands of Central Asia grass needs an index of 9 and trees 24 (elsewhere 5 and 13), else the Kazakh steppe turned to
woodland; snow and ice, and bare ground colder than -4 C, are kept; floodplains also on the Indus, Amu Darya, Zeravshan, Syr Darya, Senegal and Niger; the Aral Sea at 53 m,
Lake Chad at 282 m and Lake Sevan at 1,916 m from the ground heights; the lakes sorted by name. The pattern was compared by eye with Natural Earth II."""
import json,os
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as I
from rasterio import features,transform
from shapely.geometry import shape,Polygon,Point,MultiPolygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
D=os.environ['NATURE_DATA']+'/'; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
PART=os.environ['PART']
def part(n,d):
    json.dump(d,open(D+n+'_v2.json','w'))
    if all(os.path.exists(D+q+'_v2.json') for q in('pic','water')):
        o={'note':'Version 552 (tools/v552_nature_v2.py): the "Nature restored" layer of V2'}
        for q in('pic','water'): o.update(json.load(open(D+q+'_v2.json')))
        json.dump(o,open(R+'src/nature2.json','w'),separators=(',',':')); print('nature2.json',round(os.path.getsize(R+'src/nature2.json')/1024),'KB')
X0,X1,Y0,Y1=-33,90,-15,57; G=np.load(D+'cover.npy'); H,W=G.shape; s=W/(X1-X0)
polys=json.load(open(R+'src/caliph.json'))['me9']['polys']; V=unary_union([Polygon(p[0],p[1:]).buffer(0) for p in polys])
if PART=='pic':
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
    # the cold-winter steppes and deserts of Central Asia need more rain for grass and for trees (the change fades in over about 2 degrees)
    q=np.zeros((720,1230),'f4'); ya=(57-(np.arange(720)+.5)/10)[:,None]; xa=(-33+(np.arange(1230)+.5)/10)[None]; q[((xa>46.5)&(ya>43.5))|((xa>53)&(ya>38.6))]=1; q=I.gaussian_filter(q,10); cw=np.repeat(np.repeat(q,10,0),10,1)[:H,:W]; del q
    N=np.full((H,W),5,'u1'); N[dm>=2]=4; N[dm>=5+4*cw]=3; N[dm>=13+11*cw]=2; N[dm>=np.where(yy>20,35,46)[:,None]]=1; N[(T<5)&(dm>=5+4*cw)]=3; N[(T<-4)&(G==60)]=0; ICE=(G==70)
    farm=np.isin(G,(40,50)); YY=yy[:,None]; XX=xx[None]
    fl=farm&(dm<7)&(((XX>29.2)&(XX<33.3)&(YY>22)&(YY<31.8))|((XX>30)&(XX<34.6)&(YY>15.6)&(YY<=22))|((XX>41.5)&(XX<49.3)&(YY>30)&(YY<34.8))|((XX>66.8)&(XX<74.6)&(YY>23.6)&(YY<32.6)&(XX<YY+42.8))|((XX>58)&(XX<62.2)&(YY>41)&(YY<44))|((XX>62)&(XX<69)&(YY>36.8)&(YY<41)&(np.abs((YY-41.2)+.72*(XX-61.6))<.55))|((XX>61)&(XX<68.6)&(YY>41)&(YY<46.4))|((XX>-16.6)&(XX<-12.5)&(YY>15.4)&(YY<16.9))|((XX>-6.5)&(XX<1.5)&(YY>13.6)&(YY<17)))
    fl&=I.uniform_filter(fl.astype('f4'),5)>.35; q,k=I.label(I.binary_dilation(fl,iterations=2)); z=I.sum(fl,q,range(1,k+1))*(1.113**2)*.82; fl&=np.isin(q,1+np.where(z>1500)[0]); N[fl]=7
    t=np.isin(G,(10,95)); N[t&(N>=3)&(N!=7)]=2; N[G==90]=6; N[ICE]=8; N[G==100]=3
    m=M&(G>0); ar={i:float(((N==i)&m).sum(1)@w) for i in range(0,9)}; tot=sum(ar.values())
    nm=['bare high ground','forest','woodland','grass','shrubs','desert','wetland','floodplain','ice']; share={nm[i]:round(100*a/tot,2) for i,a in ar.items()}; print(share,'farms and towns today',round(float((farm&m).sum(1)@w)/1e6,2),'M km2; trees today',round(float((t&m).sum(1)@w)/1e6,2))
    del T,dm,farm,fl,t
    # the classes outside V1 are cleared, then V1's own spread 0.15 degree past its line, so the page's clip never shows a pale seam
    dist,ix=I.distance_transform_edt(~m,return_indices=True); n2=np.where(m,N,0); n2=n2[ix[0],ix[1]]; n2[dist>.15*s]=0; del dist,ix
    col={1:(28,80,42,222),2:(88,142,62,205),3:(160,178,88,180),4:(196,190,120,110),6:(62,138,132,205),7:(58,132,88,215),8:(238,246,250,235)}
    A=np.zeros(n2.shape+(4,),'f4')
    for i,(r,g,b,a) in col.items():
        al=I.gaussian_filter((n2==i).astype('f4'),1.0)*(a/255); A[...,0]+=al*r; A[...,1]+=al*g; A[...,2]+=al*b; A[...,3]+=al
    A[...,:3]/=np.maximum(A[...,3:],1e-6); A[...,3]*=255
    b=V.bounds; B=[max(X0,np.floor((b[0]-.2)*10)/10),max(Y0,np.floor((b[1]-.2)*10)/10),min(X1,np.ceil((b[2]+.2)*10)/10),min(Y1,np.ceil((b[3]+.2)*10)/10)]; h2=s
    A=A[round((Y1-B[3])*h2):round((Y1-B[1])*h2),round((B[0]-X0)*h2):round((B[2]-X0)*h2)]
    mer=lambda y:np.log(np.tan(np.pi/4+np.radians(y)/2)); PW=4200; PH=round(PW*(mer(B[3])-mer(B[1]))/np.radians(B[2]-B[0]))
    my=mer(B[3])-(np.arange(PH)+.5)/PH*(mer(B[3])-mer(B[1])); lat=np.degrees(2*np.arctan(np.exp(my))-np.pi/2); gx=(np.arange(PW)+.5)/PW*A.shape[1]-.5; gr=(B[3]-lat)*h2-.5
    A[...,:3]*=A[...,3:]/255; out=np.stack([I.map_coordinates(A[...,j],np.meshgrid(gr,gx,indexing='ij'),order=1,mode='nearest') for j in range(4)],-1); out[...,:3]/=np.maximum(out[...,3:]/255,1e-6)
    Image.fromarray(out.clip(0,255).astype('u1')).save(R+'relief/nature-v2.webp',quality=82,alpha_quality=82,method=6); print('picture',PW,PH,round(os.path.getsize(R+'relief/nature-v2.webp')/1024),'KB box',B)
    part('pic',{'box':[float(v) for v in B],'share':share}); raise SystemExit
# waters
def vec(f,x0,y1,px,tol,small):
    g=[shape(a) for a,v in features.shapes(f.astype('u1'),mask=f,transform=transform.from_origin(x0,y1,px,px)) if v==1]
    u=unary_union(g).buffer(px*.8).buffer(-px*1.6).buffer(px*.8).simplify(tol).intersection(V)   # rounds the pixel steps, then keeps to V1
    ps=[p for p in (u.geoms if hasattr(u,'geoms') else [u]) if p.geom_type=='Polygon']
    return [Polygon(p.exterior,[r for r in p.interiors if Polygon(r).area>small/2]) for p in ps if p.area>small]
km=lambda ps:sum(p.area*111.32**2*np.cos(np.radians(p.centroid.y)) for p in ps)
J={'marsh':(45.6,30.05,49.2,32.4),'urmia':(44,36,47,39),'sevan':(44,40,46,41),'aral':(58,43,62,47),'chad':(12,11,16,15),'dead':(35,30,36,33),'hamun':(60.7,30.1,62.0,31.7),'fars':(52.2,29.0,54.6,30.0),'gavkhuni':(52.5,32.0,53.2,32.5),'tuz':(32.8,38.2,34.3,39.3),'burdur':(29.4,37.3,30.0,38.3),'burdur2':(30.0,37.3,30.6,38.3),'aksehir':(31.0,37.3,32.3,38.9),'marmara':(27.8,38.5,28.2,38.75),'sultan':(35.0,38.1,35.6,38.5)}
lakes,marsh=[],[]
for n,(x0,y0,x1,y1) in J.items():
    if n in('urmia','dead','sevan','aral','chad'):
        a=np.load(D+f'dem_{n}.npy'); L,sd={'urmia':(1278,[(45.4,37.8)]),'dead':(-395,[(35.5,31.5)]),'sevan':(1916,[(45.35,40.35)]),'aral':(53,[(58.6,45.0),(60.8,46.4)]),'chad':(282,[(14.35,13.05)])}[n]; z=2 if n in('aral','chad') else 1; a=I.median_filter(a[::z,::z],5) if z>1 else a; px=z/1200; l,_=I.label(a<=L); f=np.isin(l,[l[int((y1-q[1])/px),int((q[0]-x0)/px)] for q in sd]); f=I.binary_closing(f,iterations=3)
    else:
        a=np.load(D+f'gsw_{n}.npy'); g=((a>0)&(a<=100)).astype('f4')
        if n=='marsh': g[int((32.4-30.42)*4000):,int((48.55-45.6)*4000):]=0   # the sea inlets by Bandar Imam
        h,v=g.shape; g=g[:h//4*4,:v//4*4].reshape(h//4,4,v//4,4).mean((1,3)); px=.001; f=I.gaussian_filter(g,2.2)>.42; l,k=I.label(f); z=I.sum(f,l,range(1,k+1))
        f=np.isin(l,1+np.where(z*(.11132**2)*np.cos(np.radians(y0))>(60 if n=='marsh' else 12))[0]); f=I.binary_fill_holes(f)
    ps=vec(f,x0,y1,px,{'marsh':.0025,'aral':.006,'chad':.006}.get(n,.0018),{'aral':.004,'chad':.004}.get(n,.0008)); (marsh if n in('marsh','hamun','sultan') else lakes).extend(ps); print(n,round(km(ps)),'km2',sum(len(p.exterior.coords) for p in ps),'points')
for n,(x,y),bb,L in [('hula',(35.61,33.08),(35,33),70),('amik',(36.33,36.35),(36,36),82),('karla',(22.83,39.49),(22,39),50)]:
    a=I.median_filter(np.load(D+f'dem_{n}.npy'),5); r,q=int((bb[1]+1-y)*1200),int((x-bb[0])*1200); l,_=I.label(a<=L); z=l[r-12:r+12,q-12:q+12]; f=l==np.bincount(z[z>0]).argmax(); f=I.binary_fill_holes(I.binary_closing(f,iterations=2)); ps=vec(f,bb[0],bb[1]+1,1/1200,.0015,.0008); lakes+=ps; print(n,round(km(ps)),'km2')
# today's lakes in V1: the natural ones stay; reservoirs go (by name and place, checked one by one); those now drawn at full size go too
NAT=['Van Gölü','ጣና','Abaya','Beyşehir','Eğirdir','الحبانية','Охридско','Lac Abbe','Chamo','Shalla','İznik','Преспанско','قارون','Langano','כנרת','Abiata','Manyas','Çıldır','Burdur','ገመሪ','Uluabat','Afrera','Erçek','Τριχωνίδα','أم النعاج','النجف','Hazar','Βόλβη','Bafa','Köyceğiz','Işıklı','پریشان','الحمّار','Sapanca','Karamık','Assal','Turkana','Nazik','انزلی','Lake No','Durugöl','Sari Su','Ağ Göl','Victoria','Tanganyika','Edward','کلمت','Балқаш','Ысык','Albert','Rukwa','Зайсан','Алакөл','Kivu','Kyoga','Tchad','Tengiz','Eyasi','Natron','Sulunga','Сасықкөл','Kwania','Abranga','Manyara','Сарықопа','Марқакөл','Қарокӯл',"Dengizk'ol",'Oran','George','Соң-Көл','Guiers','Zahrez','Fitri','Burigi','Baringo','Итішпес','Шалқар','منچھر','Қамыстыбас','Чатыр','Қарасор','Naivasha','Rweru','Аралсор','کینجھر','Piso','Guiriéo','Kitangiri','Индер','مقر','إشكل','Cohoha','Akushpa','Formosa','Safouine','Aýböwür']; BL=[(47.9,40.05),(4.63,31.16),(54.71,46.89),(74.13,44.98)]
import re
WL=json.load(open(R+'src/water.json'))['lakes']; dams=unary_union([Polygon(p[0]).buffer(0) for l in WL if re.search('Baraj|Stausee|[Rr]eservoir|Barrage|Embalse|سد',l['n'] or '') for p in l['polys']]).intersection(V)
cut=lambda ps:[q for p in ps for q in ([p] if not p.intersects(dams) else [g for g in (lambda u:u.geoms if hasattr(u,'geoms') else [u])(p.difference(dams.buffer(.03))) if g.area>.0008])]
lakes,marsh=cut(lakes),cut(marsh); print('full size, dam lakes taken out:',round(km(lakes)),'km2 of lakes,',round(km(marsh)),'km2 of marsh')
off,keep,gone=[],[],[]; full=unary_union(lakes+marsh)
for l in WL:
    for p in l['polys']:
        g=Polygon(p[0]).buffer(0)
        if g.is_empty or not V.intersects(g) or g.intersection(V).area<.3*g.area and 'Turkana' not in (l['n'] or ''): continue
        a=g.representative_point(); kkm=round(km([g])); over=g.intersection(full).area/g.area; nat=any(q in (l['n'] or '') for q in NAT) or any(g.distance(Point(q))<.05 for q in BL)
        if over>.5: off.append([round(a.x,4),round(a.y,4)]); gone.append(('at full size',kkm,l['n']))
        elif nat: keep.append((kkm,l['n']))
        else: off.append([round(a.x,4),round(a.y,4)]); gone.append(('reservoir',kkm,l['n']))
print('KEPT',len(keep),sorted(keep,reverse=True)); print('AT FULL SIZE',[q[1:] for q in gone if q[0]!='reservoir']); print('LEFT OUT',len(gone),sorted([q[1:] for q in gone if q[0]=='reservoir'],reverse=True))
rnd=lambda ps:[[[[round(x,3),round(y,3)] for x,y in r.coords] for r in [p.exterior,*p.interiors]] for p in ps]
part('water',{'lakes':rnd(lakes),'marsh':rnd(marsh),'off':off}); print('off',len(off))
