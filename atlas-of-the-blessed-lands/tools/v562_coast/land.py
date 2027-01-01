"""box/*.wkb (OSM land) -> land/*.wkb: missing corner squares filled, lagoons and river mouths that the map showed as sea stay water"""
from base import *; import glob,os,time,pyarrow.parquet as pq
from multiprocessing import Pool
t0=time.time(); NF=[f[2] for f in feats('geo2_v561.json')]; NT=shapely.STRtree(NF)
W=json.load(open(RT+'src/water.json')); 
def rings(l): 
    p=l.get('polys') or l.get('parts') or l if isinstance(l,dict) else l; return p
LK=[]
for l in W['lakes']:
    P=rings(l); P=P if isinstance(P[0][0][0],list) else [P]
    for p in P:
        try: LK.append(shapely.make_valid(Polygon(p[0],p[1:])))
        except Exception: pass
LT=shapely.STRtree(LK); CORN={(20,0):(20,0),(30,-10):(30,-10),(10,10):(10,10)}; DONE=set()
def one(n):
    x,y=map(int,n.split('_')); B=shapely.box(x,y,x+10,y+10); L=shapely.from_wkb(open(f'box/{n}.wkb','rb').read())
    if (x,y) in CORN: L=shapely.unary_union([L,shapely.box(x,y,x+1.001,y+1.001)])
    M=shapely.unary_union([shapely.clip_by_rect(NF[i],x,y,x+10,y+10) for i in NT.query(B)]); shapely.prepare(M); cut=[]; rep=[]; seen=set()
    for a in(x,x+5):
        for b in(y,y+5):
            f=f'wat/{a}_{b}.parquet'
            if not os.path.exists(f): continue
            q=pq.read_table(f); 
            for i,nm,st,cl,g in zip(q['id'].to_pylist(),q['names'].to_pylist(),q['subtype'].to_pylist(),q['class'].to_pylist(),q['geometry'].to_pylist()):
                if i in seen: continue
                seen.add(i); g=shapely.from_wkb(g)
                if g.geom_type not in('Polygon','MultiPolygon') or st=='physical' or 'Каспий' in ((nm or {}).get('primary') or ''): continue
                if x>=180: g=shapely.transform(g,lambda c:c+[360,0]) if g.bounds[0]<0 else g
                if g.area<2.5e-4: continue
                g=shapely.make_valid(shapely.simplify(g,1.5e-4)); g=shapely.intersection(g,B)
                if g.is_empty or shapely.contains(M,g): continue
                s=shapely.difference(g,M)
                if s.area<2e-4: continue
                inl=sum(shapely.intersection(LK[k],g).area for k in LT.query(g) if shapely.intersects(LK[k],g))
                e=shapely.buffer(shapely.simplify(s,.001),-.003,quad_segs=2)
                if e.is_empty: continue
                c=g.representative_point(); km=12391*np.cos(np.radians(c.y)); r=(round(s.area*km),round(g.area*km),round(inl/g.area,2),st,cl,(nm or {}).get('primary'),round(c.x,2),round(c.y,2))
                if inl>.5*g.area: rep.append(('lake already drawn',)+r); continue
                cut.append(shapely.intersection(g,shapely.buffer(e,.02,quad_segs=4))); rep.append(('kept as water',)+r)
    if cut:
        L=shapely.difference(L,shapely.unary_union(cut))
    L=shapely.make_valid(L); L=shapely.unary_union([p for p in shapely.get_parts(L) if p.geom_type in('Polygon','MultiPolygon')]); open(f'land/{n}.wkb','wb').write(shapely.to_wkb(L)); return rep
if __name__=='__main__':
    os.makedirs('land',exist_ok=True); ns=sorted((os.path.basename(f)[:-4] for f in glob.glob('box/*.wkb')),key=lambda n:-os.path.getsize(f'box/{n}.wkb')); R=[]
    with Pool(4) as p:
        for r in p.imap_unordered(one,ns): R+=r
    R.sort(key=lambda r:-r[1]); json.dump(R,open('lagoons.json','w')); print(len(R),'DONE',round(time.time()-t0)); print('\n'.join(map(str,R[:45])))
