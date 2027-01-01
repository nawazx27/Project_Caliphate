"""stage 2: inland lines: country borders (Natural Earth's own lines), the lines inside countries an outline cuts, and the short joins from an old coast end to the real coast -> inl.pkl"""
from base import *; import pickle,glob,os,time
from collections import defaultdict
UU=shapely.from_wkb(open('union.wkb','rb').read()); t0=time.time(); g,A=arcs('geo2_v561.json'); geos=g['objects']['countries']['geometries']; F=feats('geo2_v561.json'); use=defaultdict(set)
def walk(a,i):
    for b in a: walk(b,i) if isinstance(b,list) else use[b if b>=0 else ~b].add(i)
for i,q in enumerate(geos): walk(q['arcs'],i)
ln=lambda a: shapely.linestrings(a)
shared=[ln(A[k]) for k,s in use.items() if len(s)>1]; single=[ln(A[k]) for k,s in use.items() if len(s)==1 and len(A[k])>1]
boxes={tuple(map(int,os.path.basename(f)[:-4].split('_'))) for f in glob.glob('land/*.wkb')}; LD={}
def land(x,y):
    k=(int(np.floor(x/10)*10),int(np.floor(y/10)*10))
    if k not in boxes: return None
    if k not in LD:
        L=shapely.from_wkb(open('land/%d_%d.wkb'%k,'rb').read()); P=shapely.get_parts(L); LD[k]=(shapely.STRtree(P),P)
    return LD[k]
def onland(p):
    q=land(*p)
    if q is None: return None
    pt=shapely.Point(p); return any(shapely.intersects(q[1][i],pt) for i in q[0].query(pt))
# coast lines of L as a tree
CO=np.concatenate([shapely.get_parts(shapely.from_wkb(open(f,'rb').read())) for f in glob.glob('lw/*.wkb')]); 
cl=np.where(shapely.is_closed(CO)&(shapely.get_num_coordinates(CO)>3))[0]; AR=np.full(len(CO),9.); RG=np.array([shapely.Polygon(shapely.get_coordinates(CO[i])) for i in cl],object); AR[cl]=shapely.area(RG)
SM=RG[AR[cl]<.02]; SMT=shapely.STRtree(SM); CO=CO[AR>=.02]; big=shapely.get_num_coordinates(CO)>300
def pond(p): return len(SMT.query(shapely.Point(p),predicate='intersects'))>0   # in a small closed ring: a pond or a river piece, not the open sea
seg=[]
for l in CO[big]:
    c=shapely.get_coordinates(l)
    for i in range(0,len(c)-1,200): seg.append(shapely.linestrings(c[i:i+201]))
CO=np.concatenate([CO[~big],np.array(seg,object)]); CT=shapely.STRtree(CO); print('coast tree',len(CO),round(time.time()-t0),flush=True)
def tocoast(p):
    pt=shapely.Point(p); i=CT.nearest(pt); 
    c=shapely.get_coordinates(shapely.shortest_line(pt,CO[i])); v=c[1]-c[0]; n=np.hypot(*v); v=v/n if n>1e-7 else np.array([0,0.]); return shapely.linestrings([c[0],c[1]+v*(6e-4 if shapely.dwithin(UU,pt,.1) else 4e-3)])   # 60 m past the shore, so that it always meets it
# border ends on the old coast
ends=defaultdict(int); sn=set()
for l in single: c=shapely.get_coordinates(l); sn.add(tuple(c[0].round(7))); sn.add(tuple(c[-1].round(7)))
joins=[]; rep=[]
for l in shared:
    c=shapely.get_coordinates(l)
    for p in(c[0],c[-1]):
        k=tuple(p.round(7))
        if k in sn and k not in ends:
            ends[k]=1
            if onland(p) or pond(p):
                s=tocoast(p); joins.append(s); rep.append((round(s.length*111,1),round(p[0],2),round(p[1],2)))
rep.sort(reverse=True); print('border ends on a coast',len(ends),'joined',len(joins),'longest',rep[:25],flush=True)
# lines inside cut countries
meta,res=pickle.load(open('part.pkl','rb')); inner=[]; cells={}
for v,i,s,OUT in res:
    c=F[i][2]
    if c.is_empty: cells[v,i]=(0,None); continue
    km=12391*np.cos(np.radians(c.centroid.y))
    if s==2 and (c.area-OUT.area)*km<35: s=0
    cells[v,i]=(s,OUT if s==2 else None)
    if s!=2: continue
    bc=shapely.boundary(c); OUT=PO(OUT); assert bc is not None; nb=shapely.buffer(shapely.clip_by_rect(bc,*(np.array(shapely.boundary(shapely.difference(shapely.box(*c.bounds),OUT)).bounds)+[-1,-1,1,1])),.0016,quad_segs=2)
    L=shapely.line_merge(shapely.difference(shapely.boundary(OUT),nb)); shapely.prepare(bc)
    for l in shapely.get_parts(L):
        if l.is_empty or l.length<1e-7: continue
        inner.append(l)
        if shapely.is_closed(l): continue
        cc=shapely.get_coordinates(l)
        for p in(cc[0],cc[-1]):
            s=shapely.shortest_line(shapely.Point(p),bc); inner.append(s); e=shapely.get_coordinates(s)[-1]
            if onland(e) or pond(e):
                near=min((shapely.distance(shapely.Point(e),x) for x in shared if shapely.dwithin(x,shapely.Point(e),.01)),default=9)
                if near>1e-4: j=tocoast(e); joins.append(j); print('  outline end at a coast',v,F[i][1],e.round(3),round(j.length*111,2),'km')
print('inner lines',len(inner),round(time.time()-t0),flush=True)
# old coasts deep inside the new land
deep=[]
for l in single:
    c=shapely.get_coordinates(l); m=c[len(c)//2]
    if onland(m):
        d=tocoast(m).length*111
        if d>6: deep.append((round(d,1),round(l.length*111),[round(z,2) for z in m]))
deep.sort(reverse=True); print('old coast deep in land',deep[:30])
pickle.dump(dict(shared=shared,single=single,joins=joins,inner=inner,cells=cells,names=[(f[0],f[1]) for f in F]),open('inl.pkl','wb')); print('DONE',round(time.time()-t0))
