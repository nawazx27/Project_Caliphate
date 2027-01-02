import sys,pickle; sys.path.insert(0,'../land'); from base import *; import rasterio.features as RF; from affine import Affine; from scipy import ndimage as I; from PIL import Image,ImageDraw
D=pickle.load(open('../v563/sh.pkl','rb')); V,N=D['V'],D['N']; F={f[1]:f[2] for f in feats('../land563/geo2_v561.json')}
P=pickle.load(open('pits.pkl','rb')); ok=[b for a,x,y,b in P if y>5.99 and x<35.5 and V.contains(shapely.Point(x+.001,5.99))]
M=np.isin(np.load('bas.npy'),ok); lab,n=I.label(M); z=np.bincount(lab.ravel()); z[0]=0; M=I.binary_fill_holes(np.isin(lab,np.nonzero(z>20000)[0]))
G=shapely.union_all([shapely.geometry.shape(g) for g,v in RF.shapes(M.astype('u1'),mask=M,transform=Affine(1/600,0,26,0,-1/600,6))]); print('basin',round(G.area*12300)); pickle.dump(G,open('nile.pkl','wb'))
for n in('DR Congo','Uganda','Rwanda','Burundi','Tanzania','Kenya','S. Sudan','South Sudan'):
    if n in F: g=F[n].intersection(shapely.box(26,-6,38,6)); print(n,'in basin km2',round(g.intersection(G).area*12300),'out',round(g.difference(G).area*12300))
print('Nile outside basin south of 5.9:',[(round(p.length*111,1),[round(a,2) for a in p.centroid.coords[0]]) for p in shapely.get_parts(N.intersection(shapely.box(28,-6,38,3.4)).difference(G.buffer(.003))) if p.length>.01][:12])
b=(28,-5.3,37.2,5.2); W=1500; s=W/(b[2]-b[0]); im=Image.new('RGB',(W,int((b[3]-b[1])*s)),'white'); d=ImageDraw.Draw(im); q=lambda c:[((x-b[0])*s,(b[3]-y)*s) for x,y in c]; B=shapely.box(*b)
def dr(g,c,w):
    for p in shapely.get_parts(shapely.line_merge(g.intersection(B)) if 'Line' in g.geom_type else g.intersection(B)):
        if 'Line' in p.geom_type: d.line(q(shapely.get_coordinates(p)),fill=c,width=w)
for p in [p for p in shapely.get_parts(G.intersection(B)) if p.geom_type=='Polygon']: d.polygon(q(shapely.get_coordinates(p.exterior)),fill=(215,235,215))
for g in F.values():
    if g.intersects(B): dr(g.boundary,(130,130,130),1)
WL=json.load(open(RT+'src/water.json'))
for l in WL['lakes']:
    for p in l['polys']:
        if Polygon(p[0]).intersects(B): d.polygon(q(p[0]),fill=(150,190,230))
dr(G.boundary,(0,130,0),2); dr(V.boundary,(0,0,0),3); dr(N,(0,100,220),2)
for n,x,y in [('Bunia',30.25,1.57),('Mahagi',30.98,2.3),('Aru',30.84,2.86),('Goma',29.22,-1.66),('Rutshuru',29.45,-1.19),('Butembo',29.29,.13),('Beni',29.47,.49),('Lubero',29.23,-.16),('Kigali',30.06,-1.95),('Bujumbura',29.36,-3.38),('Mwanza',32.9,-2.52),('Shinyanga',33.42,-3.66),('Kahama',32.58,-3.84),('Kakamega',34.75,.28),('Eldoret',35.27,.52),('Kericho',35.28,-.37),('Kisii',34.77,-.68),('Narok',35.87,-1.08),('Nakuru',36.07,-.3),('Kitale',35.0,1.02),('Kapenguria',35.11,1.24),('Ngara',30.65,-2.47),('Bariadi',33.99,-2.8),('Musoma',33.8,-1.5),('Faradje',29.71,3.74),('Moroto',34.67,2.53),('Biharamulo',31.32,-2.63),('Geita',32.23,-2.87),('Molo',35.73,-.25),('Iten',35.51,.67),('Maswa',33.79,-3.18),('Kibondo',30.69,-3.58)]: a,c=q([(x,y)])[0]; d.ellipse([a-4,c-4,a+4,c+4],fill=(160,0,160)); d.text((a+6,c-6),n,fill=0); print(n,'in' if G.contains(shapely.Point(x,y)) else 'OUT',round(G.boundary.distance(shapely.Point(x,y))*111),end=' | ')
im.save('see.png')
