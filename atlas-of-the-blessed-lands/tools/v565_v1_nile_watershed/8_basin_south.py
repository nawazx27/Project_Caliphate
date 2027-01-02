import sys; sys.path.insert(0,'pl')
import numpy as np,pyflwdir,pickle
from affine import Affine
from PIL import Image,ImageDraw
A=np.load('dem2.npy'); H,W=A.shape; s=600; X0,Y1=29,-1; A=np.where(np.isnan(A),0,A)
L=[('Eyasi',35.05,-3.55),('Natron',36.02,-2.35),('Magadi',36.27,-1.9),('Manyara',35.82,-3.6),('Singida',34.75,-4.8),('Balangida',35.25,-4.7),('Burungi',35.87,-3.88),('Olbalbal',35.45,-2.95),('Rukwa',32.2,-8.0),('Bahi',35.2,-6.1),('Kitangiri',34.3,-4.07)]
D=A.copy()
D[A<=0.5]=-9999
for n,x,y in L:
    r,c=int((Y1-y)*s),int((x-X0)*s); w=A[r-36:r+36,c-36:c+36]; k=np.unravel_index(np.argmin(w),w.shape); D[r-36+k[0]-1:r-36+k[0]+2,c-36+k[1]-1:c-36+k[1]+2]=-9999
f=pyflwdir.from_dem(D.astype('f4'),nodata=-9999,transform=Affine(1/s,0,X0,0,-1/s,Y1),latlon=True,outlets='edge'); u=f.upstream_area('km2'); B=f.basins(); np.save('d82.npy',f.to_array()); np.save('u2.npy',u.astype('f4')); np.save('b2.npy',B)
p=sorted(((float(u.flat[i]),int(i),int(B.flat[i])) for i in f.idxs_pit),reverse=True)[:40]
im=np.full((H//6,W//6,3),255,'u1'); rng=np.random.default_rng(3)
for a,i,b in p: im[B[3::6,3::6][:H//6,:W//6]==b]=rng.integers(120,245,3)
U=u[:H//6*6,:W//6*6].reshape(H//6,6,W//6,6).max((1,3)); im[U>1500]=(30,80,200); im=Image.fromarray(im); d=ImageDraw.Draw(im)
for a,i,b in p: y,x=divmod(i,W); print(round(a),(round(X0+x/s,2),round(Y1-y/s,2)),b,end=' | '); d.text((x/6,y/6),f'{b}',fill=0)
for x in range(29,40): d.line([((x-29)*100,0),((x-29)*100,H//6)],fill=(200,200,200)); d.text(((x-29)*100+2,2),str(x),fill=(200,0,0))
for y in range(-8,-1): d.line([(0,(-1-y)*100),(W//6,(-1-y)*100)],fill=(200,200,200)); d.text((2,(-1-y)*100),str(y),fill=(200,0,0))
im.save('b2.png')
