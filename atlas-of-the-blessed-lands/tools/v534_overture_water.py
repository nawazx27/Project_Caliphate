"""Version 534: water shapes from OpenStreetMap through Overture Maps (release 2026-12-16.0, theme base, type water), read straight from its public store.
Usage: python3 tools/v534_overture_water.py lakes|rivers W S E N out.pkl   (boxes used: rivers 34 29 44 40; 44 29 54 40;
lakes 26 8 62 43; 62 5 110 50; -18 -12 26 48; 26 -13 62 8; 26 43 62 57; -18 48 26 61; 110 -12 156 25)"""
import sys, time, pickle, pyarrow.fs as pfs, pyarrow.dataset as ds, pyarrow.compute as pc
kind,W,S,E,N,out=sys.argv[1],*map(float,sys.argv[2:6]),sys.argv[6]
t0=time.time(); fs=pfs.S3FileSystem(anonymous=True,region='us-west-2'); F=lambda n: pc.field(('bbox',n))
d=ds.dataset('overturemaps-us-west-2/release/2026-12-16.0/theme=base/type=water',filesystem=fs,format='parquet')
f=(F('xmin')<E)&(F('xmax')>W)&(F('ymin')<N)&(F('ymax')>S)
if kind=='lakes': f=f&((F('xmax')-F('xmin'))>0.12)&pc.field('subtype').isin(['lake','reservoir','water','human_made','physical'])
else: f=f&pc.field('subtype').isin(['river'])&pc.field('names').is_valid()&((F('xmax')-F('xmin')+F('ymax')-F('ymin'))>0.004)
t=d.to_table(filter=f,columns=['id','names','subtype','class','sources','is_intermittent','is_salt','geometry'])
pickle.dump(t.to_pylist(),open(out,'wb')); print(kind,W,S,E,N,t.num_rows,round(time.time()-t0),'s')
