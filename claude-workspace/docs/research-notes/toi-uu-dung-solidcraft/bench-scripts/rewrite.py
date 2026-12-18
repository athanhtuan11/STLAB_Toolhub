import json,sys
def rewrite(cmds, body, groups):
    """groups: list of (op, diameter, height, z0). Replace matching cylinders with sketch+extrude at first occurrence."""
    out=[]; placed=set(); k=0
    for x in cmds:
        p=x['params']
        key=None
        if x['command']=='solid.cylinder' and p.get('operation') in('join','cut'):
            key=(p['operation'],p['diameter'],round(p['height'],4),round(p['base'][2],4))
        g=[gg for gg in groups if gg==key]
        if not g: out.append(x); continue
        if key in placed: continue
        placed.add(key); k+=1
        pts=[c['params']['base'][:2] for c in cmds if c['command']=='solid.cylinder' and c['params'].get('operation')==key[0] and c['params'].get('diameter')==key[1] and round(c['params']['height'],4)==key[2] and round(c['params']['base'][2],4)==key[3]]
        nm=f"SK{k}"
        out.append({"command":"sketch.create","params":{"plane":"XY","offset":key[3],"name":nm}})
        out+= [{"command":"sketch.circle.center","params":{"center":pt,"diameter":key[1]}} for pt in pts]
        out.append({"command":"sketch.finish","params":{}})
        out.append({"command":"solid.extrude","params":{"sketch":nm,"distance":key[2],"operation":key[0],"targets":[body]}})
    return out
cap=json.load(open('hub-cap.json'))['commands']
tray=json.load(open('hub-tray.json'))['commands']
m=[{"command":"inspect.measure","params":{}}]
json.dump({"commands":rewrite(cap,'cap',[('join',5.1,1.9,3.1)])+m},open('hub-cap-sk.json','w'))
json.dump({"commands":cap+m},open('hub-cap-m.json','w'))
json.dump({"commands":rewrite(tray,'tray',[('join',6.5,2.45,0.0),('cut',4.8,2.5,-0.1)])+m},open('hub-tray-sk.json','w'))
json.dump({"commands":tray+m},open('hub-tray-m.json','w'))
for f in ['hub-cap-sk.json','hub-tray-sk.json']: print(f,len(json.load(open(f))['commands']))
