import sys; from base import *; from rasterio.features import rasterize; from rasterio.transform import from_origin; from scipy import ndimage as nd
from multiprocessing import Pool
A=json.load(open('cal561.json')); B=json.load(open(RT+'src/caliph.json')); S=.02; X0,Y1=-35,65; W,H=11300,4500; ca=(np.cos(np.radians(Y1-(np.arange(H)+.5)*S))*(S*111.32)**2)
ra=lambda P: rasterize([(shapely.make_valid(Polygon(p[0],p[1:])),1) for p in P],out_shape=(H,W),transform=from_origin(X0,Y1,S,S),fill=0,dtype='uint8')>0
def one(v):
    a,b=ra(A[v]['polys']),ra(B[v]['polys']); o=[]
    for s,d in(('LOST',a&~b),('gained',b&~a)):
        lab,k=nd.label(nd.binary_opening(d,np.ones((2,2)))); T=d.sum(1)@ca; 
        if k: u=nd.sum(np.broadcast_to(ca[:,None].astype('f4'),d.shape),lab,range(1,k+1)); i=np.argsort(-u)[:12]; c=nd.maximum_position(nd.distance_transform_cdt(lab>0),lab,i+1); o.append((s,round(T),[(round(float(u[j])),round(float(X0+q[1]*S),1),round(float(Y1-q[0]*S),1)) for j,q in zip(i,c)]))
    return v,o
if __name__=='__main__':
    with Pool(3) as p:
        for v,o in p.imap(one,('shj','me9','grm','tib','sup')):
            print(v); [print('  ',*x) for x in o]
