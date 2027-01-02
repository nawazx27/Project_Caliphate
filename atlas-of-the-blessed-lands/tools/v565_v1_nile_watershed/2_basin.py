import sys; sys.path.insert(0,'pl')
import numpy as np,json,pyflwdir,time,pickle
from affine import Affine
T0=time.time(); A=np.load('dem.npy'); H,W=A.shape; s=600; X0,Y1=26,6
rc=lambda x,y:(int((Y1-y)*s),int((x-X0)*s))
# lakes with no way out to the sea: their water stops there
for n,x,y in [('Turkana',36.1,3.3),('Eyasi',35.05,-3.55),('Natron',36.02,-2.35),('Magadi',36.27,-1.9),('Manyara',35.82,-3.6),('Baringo',36.07,.63),('Bogoria',36.1,.25),('Nakuru',36.09,-.36),('Elmenteita',36.24,-.44),('Naivasha',36.35,-.77),('Kitangiri',34.3,-4.07),('Logipi',36.55,2.23),('Ngorongoro',35.53,-3.18),('Singida',34.75,-4.8),('Basotu',35.08,-4.38),('Balangida',35.25,-4.7),('Olbalbal',35.45,-2.95),('Empakaai',35.84,-2.91),('Burungi',35.87,-3.88),('Embagai',35.8,-3.0)]:
    r,c=rc(x,y); R=36; w=A[r-R:r+R,c-R:c+R]; k=np.unravel_index(np.nanargmin(w),w.shape); print(n,round(float(w[k]),1),end=' '); w[max(0,k[0]-1):k[0]+2,max(0,k[1]-1):k[1]+2]=np.nan
print(); D=np.where(np.isnan(A),-9999,A).astype('f4')
f=pyflwdir.from_dem(D,nodata=-9999,transform=Affine(1/s,0,X0,0,-1/s,Y1),latlon=True,outlets='edge'); print('flow',round(time.time()-T0)); np.save('d8.npy',f.to_array())
B=f.basins(); u=f.upstream_area('km2'); p=f.idxs_pit; o=sorted(((float(u.flat[i]),int(i),int(B.flat[i])) for i in p),reverse=True)[:45]
for a,i,b in o: r,c=divmod(i,W); print(round(a),(round(X0+c/s,2),round(Y1-r/s,2)),b,end=' | ')
np.save('bas.npy',B); pickle.dump([(a,X0+(i%W)/s,Y1-(i//W)/s,b) for a,i,b in ((float(u.flat[i]),int(i),int(B.flat[i])) for i in p)],open('pits.pkl','wb')); print(round(time.time()-T0))
