import json
from gen import base, grid
N=81; P=8.0; pts=grid(N)
B=base(N)
cyl=lambda x,y,op,**k: {"command":"solid.cylinder","params":{"diameter":5.1,"height":1.8,"base":[x,y,3.15],"axis":"Z",**op,**k}}
seq=[B]+[cyl(x,y,{"operation":"join","targets":["b"]}) for x,y in pts]
sk=[B,{"command":"sketch.create","params":{"plane":"XY","offset":3.15,"name":"S1"}}]+\
   [{"command":"sketch.circle.center","params":{"center":[x,y],"diameter":5.1}} for x,y in pts]+\
   [{"command":"sketch.finish","params":{}},{"command":"solid.extrude","params":{"sketch":"S1","distance":1.8,"operation":"join","targets":["b"]}}]
pat=[B,cyl(0,0,{"operation":"join","targets":["b"]},name="Stud"),
     {"command":"solid.pattern.rectangular","params":{"features":["Stud"],"dir1":[1,0,0],"count1":9,"spacing1":P,"dir2":[0,1,0],"count2":9,"spacing2":P}}]
comb=[B]+[cyl(x,y,{"operation":"new_body","body_name":f"t{i}"}) for i,(x,y) in enumerate(pts)]+\
   [{"command":"solid.combine","params":{"target":"b","tools":[f"t{i}" for i in range(N)],"operation":"join"}}]
for n,c in (('seq',seq),('sketch',sk),('pattern',pat),('combine',comb)):
    c=c+[{"command":"inspect.measure","params":{}}]
    json.dump({"commands":c},open(f"alt81-{n}.json","w"))
