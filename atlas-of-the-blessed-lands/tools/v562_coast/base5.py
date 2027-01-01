"""stage 5: the built-in (light) map: faces of all cells joined by country and outline, simplified as one seamless sheet -> sheet.pkl; prints sizes"""
from base import *; import pickle,glob,sys,time
from collections import defaultdict
from multiprocessing import Pool
TOL=float(sys.argv[1]) if len(sys.argv)>1 else 1.6e-3; AMIN=float(sys.argv[2]) if len(sys.argv)>2 else .03; t0=time.time(); S=defaultdict(list)
U=shapely.from_wkb(open('union.wkb','rb').read())
for f in glob.glob('cell/*.pkl'):
    for w,l in pickle.load(open(f,'rb'))['faces']: S[l].append(w)
def un(a):
    l,w=a; g=shapely.from_wkb(np.array(w,object)); u=shapely.get_parts(shapely.unary_union(g)); c=np.cos(np.radians(shapely.get_y(shapely.centroid(u)))); return l,shapely.to_wkb(u[(shapely.area(u)*12391*c>AMIN)])
if __name__=='__main__':
    print('labels',len(S),sum(map(len,S.values())),round(time.time()-t0),flush=True)
    with Pool(4) as p: r=p.map(un,sorted(S.items(),key=lambda a:-len(a[1])),chunksize=1)
    lab=np.concatenate([np.full(len(w),l) for l,w in r]); G=shapely.from_wkb(np.concatenate([w for l,w in r])); print('pieces',len(G),shapely.get_num_coordinates(G).sum(),round(time.time()-t0),flush=True)
    inside=(lab&31)>0; s=shapely.coverage_simplify(G,TOL); print('simplified',shapely.get_num_coordinates(s).sum(),'inside outlines',shapely.get_num_coordinates(s[inside]).sum(),[int(((lab>>k)&1).sum()) for k in range(5)],round(time.time()-t0),flush=True)
    pickle.dump((lab,shapely.to_wkb(s)),open('sheet.pkl','wb')); print('DONE')
