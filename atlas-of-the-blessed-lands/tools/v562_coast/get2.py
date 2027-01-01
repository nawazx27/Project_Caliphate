import time,pyarrow.fs as pfs,pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.parquet as pq,sys
fs=pfs.S3FileSystem(anonymous=True,region='us-west-2'); t=time.time(); R='overturemaps-us-west-2/release/2026-12-16.0/'
if sys.argv[1]=='mar':
    q=ds.dataset(R+'theme=divisions/type=division_area',filesystem=fs,format='parquet').to_table(filter=pc.field('subtype').isin(['country','dependency']),columns=['subtype','class','country','names','is_disputed','geometry'] if 0 else ['subtype','class','country','names','geometry']); pq.write_table(q,'countries.parquet')
else:
    f=lambda n:pc.field(('bbox',n)); q=ds.dataset(R+'theme=base/type=water',filesystem=fs,format='parquet').to_table(filter=(f('xmin')<50)&(f('xmax')>51)&(f('ymin')<40)&(f('ymax')>42),columns=['id','names','subtype','class','geometry']); pq.write_table(q,'caspian.parquet')
print(sys.argv[1],q.num_rows,round(time.time()-t))
