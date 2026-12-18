import json,math
def grid(n,pitch=8.0):
    k=math.ceil(math.sqrt(n)); return [((i%k)*pitch,(i//k)*pitch) for i in range(n)]
def base(n,pitch=8.0):
    k=math.ceil(math.sqrt(n)); L=k*pitch
    return {"command":"solid.box","params":{"corner":[-pitch/2,-pitch/2,0],"length":L,"width":L,"height":3.2,"operation":"new_body","body_name":"b"}}
def join(n):
    c=[base(n)]+[{"command":"solid.cylinder","params":{"diameter":5.1,"height":1.8,"base":[x,y,3.15],"axis":"Z","operation":"join","targets":["b"]}} for x,y in grid(n)]
    return c
def cut(n):
    c=[base(n)]+[{"command":"solid.cylinder","params":{"diameter":3.0,"height":4,"base":[x,y,-0.4],"axis":"Z","operation":"cut","targets":["b"]}} for x,y in grid(n)]
    return c
for n in (10,20,40,80,160):
    json.dump({"commands":join(n)},open(f"join{n}.json","w"))
    json.dump({"commands":cut(n)},open(f"cut{n}.json","w"))
# export quality on join80
for q in ("standard","fine","finest"):
    json.dump({"commands":join(80)+[{"command":"file.export_stl","params":{"path":f"C:/Users/hoang/AppData/Local/Temp/claude/s/344449565623/scratchpad/sc-bench/out-{q}.stl","bodies":["b"],"quality":q}}]},open(f"exp-{q}.json","w"))
