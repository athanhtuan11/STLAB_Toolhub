import json,sys,collections
c=json.load(open(sys.argv[1]))['commands']
def key(x):
    p=x['params']
    if x['command']!='solid.cylinder' or p.get('operation') not in('join','cut') or p.get('axis','Z')!='Z': return None
    return (tuple(p['targets']),p['operation'],p['diameter'],round(p['height'],4),round(p['base'][2],4))
cnt=collections.Counter(key(x) for x in c); cnt.pop(None,None)
big={k for k,n in cnt.items() if n>=4}
# joins placed at first occurrence, cuts at last occurrence
last={}
for i,x in enumerate(c):
    k=key(x)
    if k in big: last[k]=i
out=[];done=set();n=0
for i,x in enumerate(c):
    k=key(x)
    if k not in big: out.append(x); continue
    at = (k not in done) if k[1]=='join' else (i==last[k])
    if not at: continue
    done.add(k); n+=1; nm=f"G{n}"
    pts=[y['params']['base'][:2] for y in c if key(y)==k]
    out.append({"command":"sketch.create","params":{"plane":"XY","offset":k[4],"name":nm}})
    out+=[{"command":"sketch.circle.center","params":{"center":pt,"diameter":k[2]}} for pt in pts]
    out.append({"command":"sketch.finish","params":{}})
    out.append({"command":"solid.extrude","params":{"sketch":nm,"distance":k[3],"operation":k[1],"targets":list(k[0])}})
print(len(c),'->',len(out),'groups',n,'cyl merged',sum(cnt[k] for k in big))
json.dump({"commands":out},open(sys.argv[2],'w'))
