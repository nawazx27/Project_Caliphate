"""Version 563: the piece south of the foot of the straight Sudan-Chad line (23.982 E 15.74 N), 1.7 times as wide and 1.849 times as tall: the least height that holds the whole drawn Nile at that width"""
import sys,pickle; sys.path.insert(0,'../land'); from base import *; import shapely.affinity as AFF
D=pickle.load(open('sh.pkl','rb')); S=max(shapely.get_parts(D['B0'].intersection(shapely.box(10,-10,60,15.74))),key=lambda p:p.area)
D['T']=AFF.scale(S,1.7,1.849,origin=(23.982,15.74)); D['S']=S; pickle.dump(D,open('sh.pkl','wb'))
