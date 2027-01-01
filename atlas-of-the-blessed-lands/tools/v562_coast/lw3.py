"""stage 3: everything noded together on a 5e-5 degree grid (5.5 m), with the 5-degree cell lines; -> noded.npy of edges"""
from base import *; import pickle,glob,os,time
t0=time.time(); D=pickle.load(open('inl.pkl','rb')); U=shapely.from_wkb(open('union.wkb','rb').read()); shapely.prepare(U); G=5e-5
ns=[os.path.basename(f)[:-4] for f in glob.glob('lw/*.wkb')]; R=shapely.union_all([shapely.box(*(lambda x,y:(x,y,x+10,y+10))(*map(int,n.split('_')))) for n in ns]); shapely.prepare(R)
CO=np.concatenate([shapely.get_parts(shapely.from_wkb(open(f'lw/{n}.wkb','rb').read())) for n in ns]); near=shapely.dwithin(U,CO,.2)
cl=shapely.is_closed(CO); ar=np.zeros(len(CO)); i=np.where(cl&(shapely.get_num_coordinates(CO)>3))[0]; ar[i]=shapely.area(shapely.polygons(shapely.linearrings([shapely.get_coordinates(CO[k]) for k in i]))) if len(i)<0 else np.array([shapely.Polygon(CO[k].coords).area for k in i])
keep=near|~cl|(ar>4e-5); far=CO[~near&keep]; fine=CO[near]; fine=shapely.simplify(fine,1.35e-4,preserve_topology=True); far=shapely.simplify(far,2e-3,preserve_topology=True)
print('fine',len(fine),shapely.get_num_coordinates(fine).sum(),'far',len(far),shapely.get_num_coordinates(far).sum(),round(time.time()-t0),flush=True)
out=[shapely.difference(l,R) for l in D['single'] if not shapely.contains_properly(R,l)]
# the outer edge of the region: where the land of one side meets the sea of the other
Ned=[]; ed=shapely.boundary(R); NF=[f[2] for f in feats('geo2_v561.json')]
inL=shapely.unary_union([shapely.intersection(shapely.from_wkb(open(f'lw/{n}.edge','rb').read()),ed) for n in ns]); inN=shapely.unary_union([shapely.intersection(c,ed) for c in NF if c.intersects(ed)])
ln=lambda g:[p for p in shapely.get_parts(g) if p.geom_type=='LineString']+[q for p in shapely.get_parts(g) if p.geom_type=='MultiLineString' for q in p.geoms]
jog=ln(shapely.symmetric_difference(shapely.unary_union(ln(inL)),shapely.unary_union(ln(inN)))); print('jogs',len(jog),round(sum(j.length for j in jog)*111),'km',flush=True)
Q=1.2345
nb=0; bxs={tuple(map(int,n.split('_'))) for n in ns}; rd=lambda x,y:shapely.from_wkb(open(f'lw/{x}_{y}.edge','rb').read())
for x,y in bxs:
    for X,Y,e in((x+10,y,[(x+10,y),(x+10,y+10)]),(x,y+10,[(x,y+10),(x+10,y+10)])):
        if (X,Y) in bxs:
            e=shapely.linestrings(e); q=[shapely.unary_union(ln(shapely.intersection(rd(*c),e))) for c in((x,y),(X,Y))]; j=ln(shapely.symmetric_difference(*q)); j=[a for a in j if a.length>1e-9]; nb+=len(j); jog+=j
print('inner edge joins',nb,round(sum(j.length for j in jog)*111),flush=True)
grid=[shapely.linestrings([(x+Q,-91),(x+Q,91)]) for x in range(-175,196,5)]+[shapely.linestrings([(-180,y+Q),(200,y+Q)]) for y in range(-95,95,5)]
allL=list(fine)+list(far)+out+jog+grid+D['shared']+D['joins']+D['inner']; allL=np.array([a for a in allL if not a.is_empty],object); print(len(allL),shapely.get_num_coordinates(allL).sum(),flush=True)
open('all.wkb','wb').write(shapely.to_wkb(shapely.geometrycollections(list(allL))))
N=shapely.union_all(allL,grid_size=G); P=shapely.get_parts(N); print('noded',len(P),shapely.get_num_coordinates(P).sum(),round(time.time()-t0),flush=True)
np.save('noded.npy',shapely.to_wkb(P),allow_pickle=True); print('DONE',round(time.time()-t0))
