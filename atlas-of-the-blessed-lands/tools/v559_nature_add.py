"""Version 559, "Nature restored" for land that no version held before (V2's enlarged piece reaches into DR Congo and the Central African Republic). Same data and rules as tools/v553_nature_1_classes.py;
only cells of V2 without a class get one, every class already there stays. NATURE_DATA=<folder> python3 tools/v559_nature_add.py get | classes | pictures
   get: ESA WorldCover and terrarium heights for the new squares; classes: cls.npy; then tools/v555_nature_six.py; pictures: only the pictures the new land touches. Can be run again."""
import os,sys,json,io,numpy as np
from PIL import Image,ImageDraw
T=os.path.dirname(os.path.abspath(__file__)); R=T+'/../'; D=os.environ['NATURE_DATA']+'/'; X0,X1,Y0,Y1=-33,183,-24,63; s=100; H,W=(Y1-Y0)*s,(X1-X0)*s; sys.path.insert(0,T)
def v2():
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im)
    for p in json.load(open(R+'src/caliph.json'))['cau']['polys']:
        for i,r in enumerate(p): d.polygon([((x-X0)*s,(Y1-y)*s) for x,y in r],fill=0 if i else 1)
    return np.asarray(im)>0
def get():
    import rasterio,concurrent.futures as F,urllib.request as U
    from rasterio.enums import Resampling
    os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1'); a=v2(); new=a&(np.load(D+'cls.npy',mmap_mode='r')==255); G=np.load(D+'cover.npy'); r,c=np.nonzero(new); J=[]
    for x,y in sorted({(int(X0+k//300*3),int(Y1-3-q//300*3)) for q,k in zip(r//300*300,c//300*300)}):
        if not G[(Y1-3-y)*s:(Y1-y)*s,(x-X0)*s:(x-X0+3)*s].any(): J.append((x,y))
    def one(j):
        x,y=j; n=('N%02d'%y if y>=0 else 'S%02d'%-y)+'E%03d'%x
        try:
            with rasterio.open(f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{n}_Map.tif') as d: return j,d.read(1,out_shape=(300,300),resampling=Resampling.nearest)
        except Exception as e: return j,str(e)[:90]
    with F.ThreadPoolExecutor(16) as ex:
        for (x,y),v in ex.map(one,J):
            if isinstance(v,str): print('no cover',x,y,v); continue
            G[(Y1-3-y)*s:(Y1-y)*s,(x-X0)*s:(x-X0+3)*s]=v
    np.save(D+'cover.npy',G); print('cover squares',len(J),J)
    dj=json.load(open(D+'dem.json')); A=np.load(D+'dem.npy'); z,n=dj['z'],2**dj['z']; tx=((X0+c/s+180)/360*n).astype(int); ty=((1-np.arcsinh(np.tan(np.radians(Y1-r/s)))/np.pi)/2*n).astype(int); K=[]
    for x,y in sorted({(int(a_)+i,int(b_)+j) for a_,b_ in set(zip(tx.tolist(),ty.tolist())) for i in(0,1) for j in(0,1)}):
        if not A[(y-dj['y0'])*256:(y-dj['y0']+1)*256,(x-dj['x0'])*256:(x-dj['x0']+1)*256].any(): K.append((x,y))
    def h(j):
        x,y=j
        for i in range(5):
            try: q=np.asarray(Image.open(io.BytesIO(U.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=40).read())).convert('RGB')).astype('f4'); return j,q[...,0]*256+q[...,1]+q[...,2]/256-32768
            except Exception as e: er=e
        return j,None
    with F.ThreadPoolExecutor(16) as ex:
        for (x,y),v in ex.map(h,K):
            if v is None: print('no heights',x,y); continue
            A[(y-dj['y0'])*256:(y-dj['y0']+1)*256,(x-dj['x0'])*256:(x-dj['x0']+1)*256]=v
    np.save(D+'dem.npy',A); print('height squares',len(K))
def classes():
    import v553_nature_1_classes as C1
    a=v2(); N=np.load(D+'cls.npy'); new=a&(N==255); r=np.nonzero(new.any(1))[0]; old=N.copy(); same=tot=0
    for r0 in range(r[0]//300*300,r[-1]+1,300):
        q,n,g=C1.band((r0,min(r0+300,H))); m=new[r0:r0+300]; k=N[r0:r0+300]; t=a[r0:r0+300]&(old[r0:r0+300]<11); same+=(n[t]==k[t]).sum(); tot+=t.sum(); u=m&g; k[u]=n[u]
    print('cells new',int(new.sum()),'given a class',int((new&(N<11)).sum()),'| the same rules agree with the old classes on',round(100*same/tot,2),'%',{C1.NM[i]:int((new&(N==i)).sum()) for i in range(11)}); assert (N[~new]==old[~new]).all(); np.save(D+'cls.npy',N)
def pictures():
    import v553_nature_2_pictures as P
    from multiprocessing import Pool
    a=v2(); old=np.load(sys.argv[2],mmap_mode='r'); r,c=np.nonzero(a&(old==255)&(np.load(D+'cls.npy',mmap_mode='r')<11)); J=set()
    for l,(w,_,sp) in P.LV.items():
        for dx in(-sp,0,sp):
            for dy in(-sp,0,sp): J|={(l,int(x),int(y)) for x,y in set(zip(((c+dx)/s//w).astype(int).tolist(),((P.TOP-P.mer(Y1-(r+dy)/s))//w).astype(int).tolist()))}
    with Pool(4) as p: o=[q for q in p.imap_unordered(P.one,sorted(J)) if q]
    F=R+'src/nature_tiles.json'; t=json.load(open(F))
    for l,x,y,b,z in o: t['have'][l]=sorted([k for k in t['have'][l] if k[:2]!=[x,y]]+[[x,y,b]]); print(l,x,y,'bits',b,z)
    json.dump(t,open(F,'w'),separators=(',',':'))
if __name__=='__main__': {'get':get,'classes':classes,'pictures':pictures}[sys.argv[1]]()
