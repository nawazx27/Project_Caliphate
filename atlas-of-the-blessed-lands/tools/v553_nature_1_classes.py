"""Version 553, step 1 of "Nature restored" for all five versions (Nawaz: "Do a natural earth for all versions accurately and push"): the class of every hundredth of a degree.
   NATURE_DATA=<folder> python3 tools/v553_nature_1_classes.py  (about 40 s), then _2_pictures.py and _3_waters.py
The folder is filled by tools/v553_nature_data/: cover.py <repo> (ESA WorldCover 2021), clim.py (ERA5 1990-2019, with geopotential), dem.py <repo> (terrarium heights), lakes_dem.py
(Copernicus), gsw.py <repo> (JRC water), and eco.py <repo> <folder> (Ecoregions 2017, Dinerstein et al., CC BY 4.0, from storage.googleapis.com/teow2016/Ecoregions2017.zip, unpacked to eco/).
check_places.py compares the result with 90 known places and with today's trees, grass and bare ground.
Each ecoregion's biome gives the class; where a region mixes them, dryness (rain / (temperature + 10), after de Martonne) decides inside it."""
import os,json,sys,numpy as np
from multiprocessing import Pool
from scipy import ndimage as I
D=os.environ['NATURE_DATA']+'/'; X0,X1,Y0,Y1=-33,183,-24,63; s=100; H,W=(Y1-Y0)*s,(X1-X0)*s
NM=['bare high ground','moist tropical forest','forest','woodland','grass','shrubs','desert','floodplain','wetland','mangrove','ice']
c=np.load(D+'clim.npz'); la,lo,P,M,Z=c['lat'],c['lon'],c['P'],c['M'],c['Z']
names={int(k):v for k,v in json.load(open(D+'econames.json')).items()}; dj=json.load(open(D+'dem.json')); DEM=np.load(D+'dem.npy',mmap_mode='r'); E0=np.load(D+'eco.npy',mmap_mode='r'); G=np.load(D+'cover.npy',mmap_mode='r')
def ground():
    a=Z.reshape(721,1440)/9.80665; best=None; yy=np.linspace(-20,55,60); xx=np.linspace(0,120,90); n=2**dj['z']*256
    px=((xx+180)/360*n-dj['x0']*256).astype(int); py=((1-np.arcsinh(np.tan(np.radians(yy)))/np.pi)/2*n-dj['y0']*256).astype(int); t=DEM[py][:,px].astype(float); ok=t>0
    for f in(0,1):
        q=(a[::-1] if f else a); g=q[np.round((90-yy)*4).astype(int)][:,np.round(xx*4).astype(int)%1440]; r=np.corrcoef(g[ok],t[ok])[0,1]
        if best is None or r>best[0]: best=(r,q)
    return best
def lines():
    r,z=ground(); z=z[np.round((90-la)*4).astype(int)][:,np.round(lo*4).astype(int)%1440]
    # tree line: the greatest height where the days warmer than 0.9 C number at least 94 and average 6.4 C or more (Paulsen and Korner 2014); 5.5 C colder for each 1000 m
    tl=np.full(z.shape,-500.,'f4'); nv=np.full(z.shape,-500.,'f4')
    for h in range(0,7000,50):
        T=M-5.5*(h-z)/1000; g=T>.9; n=g.sum(0); m=np.where(n>0,(T*g).sum(0)/np.maximum(n,1),-9); tl[(n>=9.3)&(m>=6.4)]=h; nv[(n>=4)&(m>=2.6)]=h
    return r,z,tl,nv
r0,ZG,TL,NV=lines()
TM=M.mean(0)
R1,F,WD,GR,SH,DE,FL,WE,MA=1,2,3,4,5,6,7,8,9
def rows(a,y):   # bilinear, one row of the fine grid at a time
    gy=(la[0]-y)/(la[0]-la[1]); gx=(X0+(np.arange(W)+.5)/s-lo[0])/(lo[1]-lo[0]); i=np.clip(np.floor(gy).astype(int),0,len(la)-2); f=np.clip(gy-i,0,1)[:,None]; q=a[i]*(1-f)+a[i+1]*f; j=np.clip(np.floor(gx).astype(int),0,len(lo)-2); g=np.clip(gx-j,0,1)[None]; return (q[:,j]*(1-g)+q[:,j+1]*g).astype('f4')
SPECIAL={}
def sp(k,*ids):
    for i in ids: SPECIAL[i]=k
sp('flood',156,680,706,79,741,742,703,691,711,339,587,560,698,479,333,813,737,130); sp('tarim',723); sp('coastE',515,684); sp('wood',807,215,245,364,275,256,683); sp('anat',123); sp('sahel',598,638,501,321,836,837,421,6,7,378,99); sp('steppe',713,21,732,248,122); sp('tib',488,362,548,151,802)
sp('kopet',377); sp('dryw',65,116,556,775,735,487,217,528,201,687,688,484); sp('salt',597,209); sp('rann',585); sp('argan',424); sp('medF',26,668,567,326,522,329,643,425,239); sp('mang',276); sp('cold',365,129,131,109,354,9,56,376); sp('hot',731,652,216,774,827,38,144,483,826,648,588,591,203,433,825,212,589,824,49,252,635,317); sp('almeria',663); sp('alfold',550)
KEY=['','b1','b2','b4','b7','b8','b10','b12','b13','b14','rock','flood','tarim','coastE','wood','anat','sahel','steppe','tib','kopet','dryw','salt','rann','argan','medF','mang','alfold','cold','hot','almeria']; KI={k:i for i,k in enumerate(KEY)}
LUT=np.zeros(max(names)+2,'u1')
for i,(n,b,_) in names.items():
    LUT[i]=KI[SPECIAL.get(i) or {1:'b1',2:'b2',3:'b2',4:'b4',5:'b4',6:'b4',7:'b7',8:'b8',9:'flood',10:'b10',11:'rock',12:'b12',13:'b13',14:'b14'}.get(b,'')]
assert all(names[i][1] for i in SPECIAL), 'a special number is not an ecoregion'
def band(r):
    r0,r1=r; y=(Y1-(np.arange(r0,r1)+.5)/s).astype('f4'); x=(X0+(np.arange(W)+.5)/s).astype('f4'); n=2**dj['z']*256
    E=np.asarray(E0[r0:r1]); g=np.asarray(G[r0:r1]); k=LUT[E]
    if (k==0).any() and (k>0).any(): ix=I.distance_transform_edt(k==0,return_distances=False,return_indices=True); k=k[ix[0],ix[1]]; del ix
    z=np.asarray(DEM[np.clip(((1-np.arcsinh(np.tan(np.radians(y)))/np.pi)/2*n-dj['y0']*256).astype(int),0,DEM.shape[0]-1)])[:,np.clip(((x+180)/360*n-dj['x0']*256).astype(int),0,DEM.shape[1]-1)].astype('f4')
    T=rows(TM,y)-5.5*(z-rows(ZG,y))/1000; d=rows(P,y)/np.maximum(T+10,5); d[(z<=-400)|(z>8900)]=0
    X,Y=x[None],y[:,None]
    q=np.zeros((900,2160),'f4'); ya=(63-(np.arange(900)+.5)/10)[:,None]; xa=(-33+(np.arange(2160)+.5)/10)[None]; q[((xa>46.5)&(ya>43.5))|((xa>53)&(ya>38.6)&(xa<112))]=1; q=I.gaussian_filter(q,10); cw=np.repeat(np.repeat(q,10,0),10,1)[r0:r1]
    N=np.zeros(k.shape,'u1'); K=lambda *a:np.isin(k,[KI[v] for v in a]); bare=g==60; tree=g==10
    def pick(m,*cuts):   # cuts: (index from, class), in rising order
        v=np.full(k.shape,cuts[0][1],'u1')
        for lo_,cl in cuts[1:]: v[d>=lo_]=cl
        N[m]=v[m]
    N[K('b1')]=R1; N[K('b2','b4')]=F; pick(K('b7'),(0,SH),(3,GR),(8,WD)); N[K('b8','b10')]=GR; N[K('b14','mang')]=MA; N[K('flood')]=FL
    dry=5+4*cw; m=K('b13'); N[m&(d<dry)]=SH; N[m&(d>=dry)]=GR; N[m&(d>=13+9*cw)]=WD; N[m&((d<2)|(bare&(d<4.5)))]=DE
    m=K('cold'); N[m]=SH; N[m&(d>=16)]=GR; N[m&bare&(d<9)]=DE
    m=K('hot'); N[m]=SH; N[m&(d>=8)]=GR; N[m&(d>=14)]=WD; N[m&((d<2)|(bare&(d<4.5)))]=DE; N[K('almeria')]=SH
    m=K('tarim'); N[m]=SH; N[m&np.isin(g,(10,20,30,40,80,90))]=FL
    m=K('coastE'); pick(m,(0,GR),(9,WD),(34,R1)); N[K('wood')]=WD; pick(K('anat'),(0,GR),(19,WD)); pick(K('sahel'),(0,DE),(1.6,SH),(4,GR),(8,WD)); pick(K('steppe'),(0,DE),(1.6,SH),(5,GR))
    m=K('tib'); N[m]=GR; N[m&((d<7)|bare)]=SH; N[m&bare&((d<5)|(z>5300))]=0
    pick(K('kopet'),(0,SH),(5,GR),(11,WD)); pick(K('dryw'),(0,DE),(1.6,SH),(6,GR),(12,WD)); N[K('salt')]=DE; N[K('rann')]=WE; pick(K('argan'),(0,DE),(1.6,SH),(4,GR),(7,WD)); pick(K('medF'),(0,GR),(9,WD),(20,F)); pick(K('b12'),(0,DE),(1.6,SH),(4,GR),(9,WD),(30,F)); N[K('b12')&tree&(d>=20)]=F
    m=K('alfold'); N[m]=F; N[m&(z<125)&(X>18.6)&(Y<48.4)]=WD
    N[(N==GR)&tree&~K('b10','tib','argan')]=WD
    N[K('b10')&tree]=F; N[K('wood')&tree&(d>=30)]=F
    tl=rows(TL,y); nv=rows(NV,y)
    N[np.isin(N,(R1,F,WD))&(z>tl+60)]=GR; N[(N==GR)&(z>tl)&bare]=0; N[(z>nv+100)&(z>1500)]=0; N[K('rock')]=0; N[(g==100)&(z>800)]=GR
    # farmed floors of the desert rivers, once flooded every year (Versions 551 and 552), and European ground at or below one metre
    farm=np.isin(g,(40,50))
    f=farm&(d<8)&(((X>29.2)&(X<33.3)&(Y>22)&(Y<31.8))|((X>30)&(X<34.6)&(Y>15.6)&(Y<=22))|((X>41.5)&(X<49.3)&(Y>30)&(Y<34.8))|((X>66.8)&(X<74.6)&(Y>23.6)&(Y<32.6)&(X<Y+42.8))|((X>58)&(X<62.2)&(Y>41)&(Y<44))|((X>62)&(X<69)&(Y>36.8)&(Y<41)&(np.abs((Y-41.2)+.72*(X-61.6))<.55))|((X>61)&(X<68.6)&(Y>41)&(Y<46.4))|((X>-16.6)&(X<-12.5)&(Y>15.4)&(Y<16.9))|((X>-6.5)&(X<1.5)&(Y>13.6)&(Y<17.2)))
    f&=I.uniform_filter(f.astype('f4'),5)>.35; q,c_=I.label(I.binary_dilation(f,iterations=2)); a=I.sum(f,q,range(1,c_+1)); f&=np.isin(q,1+np.where(a>1000)[0]); N[f]=FL
    N[(X>-1)&(X<30)&(Y>44)&(z<=1)&(g>0)&~tree]=FL
    N[g==90]=WE; N[g==95]=MA; N[g==70]=10
    return r0,N,g>0
if __name__=='__main__':
    print('ground heights agree',round(r0,3)); f=lambda a,x,y:float(a[np.abs(la-y).argmin(),np.abs(lo-x).argmin()])
    print('tree line, m:',{n:(round(f(TL,x,y)),t) for n,x,y,t in[('Alps',8,46.4,'2200 real'),('Pyrenees',.5,42.7,'2300'),('Caucasus',43,43,'2400'),('Tatra',20,49.2,'1550'),('E Himalaya',88.2,27.6,'4000'),('SE Tibet',96,29.6,'4400'),('Kilimanjaro',37.4,-3.1,'3900'),('Semien',38.2,13.3,'3900'),('Tian Shan',77,42.6,'2900'),('Qilian',101,37.7,'3400'),('New Guinea',140,-4.2,'3900'),('Kinabalu',116.5,6,'3400'),('Scotland',-4,57,'650')]})
    N=np.zeros((H,W),'u1'); K0=np.zeros((H,W),bool); st=600
    with Pool(4) as p:
        for r,n,g in p.imap_unordered(band,[(r,min(H,r+st)) for r in range(0,H,st)]): N[r:r+st]=n; K0[r:r+st]=g
    MSK=np.load(D+'mask.npy'); N[~(K0&(MSK>0))]=255; np.save(D+'cls.npy',N)
    w=1.1132**2*np.cos(np.radians(Y1-(np.arange(H)+.5)/s)); sh={}
    for b,v in enumerate(('shj','me9','grm','tib','sup','cau')):   # Version 555: the new V2 (cau) has the sixth bit, 32, so the others keep theirs
        m=(MSK>>b&1>0)&(N<255); a=[float(((N==i)&m).sum(1)@w) for i in range(11)]; t=sum(a); sh[v]={NM[i]:round(100*q/t,2) for i,q in enumerate(a)}; print(v,round(t/1e6,2),sh[v])
    json.dump(sh,open(D+'share.json','w'))
