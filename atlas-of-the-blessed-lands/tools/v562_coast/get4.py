import glob,os,time,json,collections,pyarrow.fs as pfs,pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.parquet as pq,concurrent.futures as F
fs=pfs.S3FileSystem(anonymous=True,region='us-west-2'); f_=lambda n:pc.field(('bbox',n)); t=time.time(); os.makedirs('wat',exist_ok=True)
d=ds.dataset('overturemaps-us-west-2/release/2026-12-16.0/theme=base/type=water',filesystem=fs,format='parquet')
S=json.load(open('cmp.json')); J=sorted({(int(x//5*5),int(y//5*5)) for a,s,x,y in S if s=='NEW LAND'}); J=[j for j in J if not os.path.exists('wat/%d_%d.parquet'%j)]; print(len(J),flush=True)
def one(j):
    x,y=j; X=x-360 if x>=180 else x
    q=(f_('xmin')<X+5)&(f_('xmax')>X)&(f_('ymin')<y+5)&(f_('ymax')>y)&(((f_('xmax')-f_('xmin'))>.03)|((f_('ymax')-f_('ymin'))>.03))&(~pc.field('subtype').isin(['ocean','stream','canal','spring']))
    a=d.to_table(filter=q,columns=['id','names','subtype','class','geometry']); n='wat/%d_%d'%j; pq.write_table(a,n+'.tmp'); os.rename(n+'.tmp',n+'.parquet'); return a.num_rows
with F.ThreadPoolExecutor(8) as e:
    for j,n in zip(J,e.map(one,J)): print(j,n,round(time.time()-t),flush=True)
print('DONE')
