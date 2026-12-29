"""Version 553, step 2: the green cover of "Nature restored" as pictures of 1024 x 1024 points beside the page, one set for all five versions:
   nature/a (48 degrees wide, for the whole view) and nature/b (16 degrees, 64 points to a degree, close in). Writes which there are, and for which versions, to src/nature_tiles.json."""
import os,json,numpy as np
from multiprocessing import Pool
from scipy import ndimage as I
from PIL import Image
D=os.environ['NATURE_DATA']+'/'; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; X0,Y1,s=-33,63,100
N=np.load(D+'cls.npy',mmap_mode='r'); MSK=np.load(D+'mask.npy',mmap_mode='r'); H,W=N.shape
mer=lambda y:np.degrees(np.log(np.tan(np.pi/4+np.radians(y)/2))); inv=lambda m:np.degrees(2*np.arctan(np.exp(np.radians(m)))-np.pi/2); TOP=float(np.ceil(mer(61.6)))
COL={1:(12,62,52,234),2:(28,80,42,222),3:(88,142,62,205),4:(160,178,88,180),5:(196,190,120,110),7:(58,132,88,215),8:(62,138,132,205),9:(98,86,124,215),10:(238,246,250,235)}
LV={'a':(48,2.0,40),'b':(16,.95,18)}   # degrees wide, softness, how far past the line the colours run (hundredths of a degree)
def one(j):
    l,x,y=j; w,sg,sp=LV[l]; lon=X0+x*w+(np.arange(1024)+.5)/1024*w; lat=inv(TOP-y*w-(np.arange(1024)+.5)/1024*w); m=sp+12
    r0,r1=int((Y1-lat[0])*s)-m,int((Y1-lat[-1])*s)+m; c0,c1=int((lon[0]-X0)*s)-m,int((lon[-1]-X0)*s)+m; R0,R1,C0,C1=max(r0,0),min(r1,H),max(c0,0),min(c1,W)
    if R0>=R1 or C0>=C1: return None
    k=MSK[R0:R1,C0:C1]; i0,i1,q0,q1=max(0,m-(R0-r0)),k.shape[0]-m,max(0,m-(C0-c0)),k.shape[1]-m; bits=int(np.bitwise_or.reduce(k[i0:max(i1,i0+1),q0:max(q1,q0+1)],axis=None)) if k.size else 0
    if not bits: return None
    n=np.asarray(N[R0:R1,C0:C1]); d,ix=I.distance_transform_edt(n==255,return_indices=True); v=n[ix[0],ix[1]]; v[d>sp]=255
    gy,gx=np.meshgrid((Y1-lat)*s-.5-R0,(lon-X0)*s-.5-C0,indexing='ij'); A=np.zeros((1024,1024,4),'f4')
    for i,(r,g,b,a) in COL.items():
        if not (v==i).any(): continue
        al=I.map_coordinates(I.gaussian_filter((v==i).astype('f4'),sg),[gy,gx],order=1,mode='nearest')*(a/255); A[...,0]+=al*r; A[...,1]+=al*g; A[...,2]+=al*b; A[...,3]+=al
    if A[...,3].max()<.01: return None
    A[...,:3]/=np.maximum(A[...,3:],1e-6); A[...,3]*=255; f=R+f'nature/{l}/{x}_{y}.webp'; Image.fromarray(A.clip(0,255).astype('u1')).save(f,quality=80,alpha_quality=80,method=4); return l,x,y,bits,os.path.getsize(f)
if __name__=='__main__':
    for l in LV: os.makedirs(R+'nature/'+l,exist_ok=True); [os.remove(R+f'nature/{l}/'+f) for f in os.listdir(R+'nature/'+l)]
    J=[(l,x,y) for l,(w,_,_) in LV.items() for x in range(int(np.ceil(216/w))) for y in range(int(np.ceil((TOP-mer(-23.5))/w)))]
    with Pool(4) as p: o=[q for q in p.imap_unordered(one,J,chunksize=1) if q]
    json.dump({'x0':X0,'y0':TOP,'size':{l:v[0] for l,v in LV.items()},'have':{l:sorted([x,y,b] for t,x,y,b,_ in o if t==l) for l in LV},'share':json.load(open(D+'share.json'))},open(R+'src/nature_tiles.json','w'),separators=(',',':'))
    print({l:(sum(q[0]==l for q in o),round(sum(q[4] for q in o if q[0]==l)/1024),'KB') for l in LV},'largest',max(o,key=lambda q:q[4]))
