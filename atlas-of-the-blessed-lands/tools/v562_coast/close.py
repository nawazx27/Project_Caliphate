"""where two neighbouring cells judged a speck differently, the cell edge between them becomes a line"""
import pickle,glob; M={}; n=0; D={}; ln=0
for f in sorted(glob.glob('cell/*.pkl')):
    d=pickle.load(open(f,'rb')); D[f]=0
    for p,l,r in d['grid']:
        k=(tuple(p[0]),tuple(p[-1]),len(p)); q=M.setdefault(k,[None,None,f,p]); 
        if l is not None: q[0]=l
        if r is not None: q[1]=r
add={}
for l,r,f,p in M.values():
    if l is not None and r is not None and l!=r: add.setdefault(f,[]).append((p,l,r)); n+=1; ln+=abs(p[-1]-p[0]).max()*5e-5*111
for f,a in add.items():
    d=pickle.load(open(f,'rb')); d['arcs']+=a; pickle.dump(d,open(f,'wb'))
print(n,'edges closed',round(ln,2),'km')
