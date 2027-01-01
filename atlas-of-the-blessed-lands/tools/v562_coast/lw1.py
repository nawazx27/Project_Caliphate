"""stage 1: coast lines per box from land/*.wkb (with the Rann of Kutch kept), simplified to 12 m, open ends on the box edges -> lw/x_y.wkb; also edge intervals"""
from base import *; import glob,os,time
from multiprocessing import Pool
NF=[f[2] for f in feats('geo2_v561.json')]; NT=shapely.STRtree(NF); KU=shapely.box(66.8,23.2,69.6,24.8)
TOL=1.1e-4
def one(n):
    x,y=map(int,n.split('_')); L=shapely.from_wkb(open(f'land/{n}.wkb','rb').read()); B=shapely.box(x,y,x+10,y+10)
    if B.intersects(KU): L=shapely.unary_union([L]+[shapely.intersection(NF[i],shapely.intersection(KU,B)) for i in NT.query(KU)]); open(f'land/{n}.wkb','wb').write(shapely.to_wkb(L))
    bd=shapely.boundary(L); ed=B.exterior; ps=shapely.get_parts(bd); tch=shapely.intersects(ps,ed); free=ps[~tch]; t=ps[tch]
    op=shapely.get_parts(shapely.line_merge(shapely.difference(shapely.union_all(t),ed))) if len(t) else np.array([])
    sm=lambda a: shapely.simplify(a,TOL,preserve_topology=True)
    out=np.concatenate([sm(free),sm(op)]) if len(op) else sm(free); ins=shapely.intersection(L,ed)
    open(f'lw/{n}.wkb','wb').write(shapely.to_wkb(shapely.multilinestrings(np.array([g for g in out if g.geom_type=='LineString' and not g.is_empty],object)) if len(out) else shapely.from_wkt('MULTILINESTRING EMPTY'))); open(f'lw/{n}.edge','wb').write(shapely.to_wkb(ins)); return len(out),int(shapely.get_num_coordinates(out).sum())
if __name__=='__main__':
    os.makedirs('lw',exist_ok=True); t=time.time(); ns=sorted((os.path.basename(f)[:-4] for f in glob.glob('land/*.wkb')),key=lambda n:-os.path.getsize(f'land/{n}.wkb'))
    with Pool(4) as p: r=p.map(one,ns,chunksize=1)
    print(sum(a for a,b in r),'lines',sum(b for a,b in r),'points',round(time.time()-t),'s DONE')
