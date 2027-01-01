import glob,os,time,pyarrow.fs as pfs,pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.parquet as pq,concurrent.futures as F
fs=pfs.S3FileSystem(anonymous=True,region='us-west-2'); f_=lambda n:pc.field(('bbox',n)); t=time.time()
d=ds.dataset('overturemaps-us-west-2/release/2026-12-16.0/theme=base/type=land',filesystem=fs,format='parquet'); H={tuple(map(int,os.path.basename(f)[:-8].split('_'))) for f in glob.glob('raw/*.parquet')}
J=[('v',x,y) for x,y in H if (x-10,y) not in H]+[('h',x,y) for x,y in H if (x,y-10) not in H]; os.makedirs('raw2',exist_ok=True); J=[j for j in J if not os.path.exists('raw2/%s_%d_%d.parquet'%j)]; print(len(J))
def one(j):
    k,x,y=j; X=x-360 if x>=180 else x; c=(pc.field('class')=='land')&(pc.field('subtype')=='land')
    q=(f_('xmin')>=X-.02)&(f_('xmin')<X)&(f_('xmax')>X)&(f_('ymin')<y+10)&(f_('ymax')>y) if k=='v' else (f_('ymin')>=y-.02)&(f_('ymin')<y)&(f_('ymax')>y)&(f_('xmin')<X+10)&(f_('xmax')>X)
    a=d.to_table(filter=c&q,columns=['id','geometry','bbox']); n='raw2/%s_%d_%d'%j; pq.write_table(a,n+'.tmp'); os.rename(n+'.tmp',n+'.parquet'); return a.num_rows
with F.ThreadPoolExecutor(8) as e: print(sum(e.map(one,J)),'pieces',round(time.time()-t),'s DONE')
