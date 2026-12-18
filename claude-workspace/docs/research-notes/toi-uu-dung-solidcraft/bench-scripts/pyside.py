import time,os,sys,trimesh
D=sys.argv[1]
t=time.perf_counter()
ms={n:trimesh.load(os.path.join(D,n+'.stl')) for n in ['tray','body','cap']}
print('load 3 big: %.2fs'%(time.perf_counter()-t), {n:len(m.faces) for n,m in ms.items()})
print('ray engine', trimesh.ray.has_embree if hasattr(trimesh.ray,'has_embree') else '?', type(ms['tray'].ray))
xs=sorted(f[:-4] for f in os.listdir(D) if f.startswith('x-') and f.endswith('.stl'))
tt=0; per={}
for f in xs:
    pts=trimesh.load(os.path.join(D,f+'.stl')).sample(4000)
    for n,m in ms.items():
        t=time.perf_counter(); m.contains(pts); dt=time.perf_counter()-t; tt+=dt; per[n]=per.get(n,0)+dt
print('n parts',len(xs),'total contains %.2fs'%tt, {k:round(v,2) for k,v in per.items()})
for n in ['tray','cap']:
    t=time.perf_counter(); ms['body'].contains(ms[n].sample(10000)); print('body vs %s 10k: %.2fs'%(n,time.perf_counter()-t))
# first call vs subsequent (BVH build)
m=trimesh.load(os.path.join(D,'tray.stl')); p=m.sample(4000)
t=time.perf_counter(); m.contains(p); a=time.perf_counter()-t
t=time.perf_counter(); m.contains(p); b=time.perf_counter()-t
print('tray fresh first %.2fs second %.2fs'%(a,b))
