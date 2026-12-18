import time,os,sys,trimesh,numpy as np
D=sys.argv[1]
ms={n:trimesh.load(os.path.join(D,n+'.stl')) for n in ['tray','body','cap']}
xs=sorted(f[:-4] for f in os.listdir(D) if f.startswith('x-') and f.endswith('.stl'))
np.random.seed(0)
rows=[]
T=time.perf_counter()
for f in xs:
    part=trimesh.load(os.path.join(D,f+'.stl')); pts=part.sample(4000)
    for n,m in ms.items():
        lo,hi=m.bounds; inb=np.all((pts>=lo)&(pts<=hi),axis=1).sum()
        t=time.perf_counter(); c=int(m.contains(pts).sum()); dt=time.perf_counter()-t
        rows.append((dt,f,n,inb,c,len(part.faces)))
print('TOTAL contains loop %.1fs'%(time.perf_counter()-T))
for r in sorted(rows,reverse=True)[:8]: print('  %.2fs %-18s vs %-5s pts_in_bbox=%d inside=%d part_faces=%d'%r)
for n in ['tray','cap']:
    t=time.perf_counter(); c=ms['body'].contains(ms[n].sample(10000)).sum(); print('body vs %s 10k: %.2fs inside=%d'%(n,time.perf_counter()-t,c))
try:
    import manifold3d as M
    def toM(m): return M.Manifold(M.Mesh(vert_properties=np.asarray(m.vertices,dtype=np.float32),tri_verts=np.asarray(m.faces,dtype=np.uint32)))
    t=time.perf_counter(); big={n:toM(m) for n,m in ms.items()}; parts={f:toM(trimesh.load(os.path.join(D,f+'.stl'))) for f in xs}; t1=time.perf_counter()
    vols=[(f,n,(parts[f]^big[n]).volume()) for f in xs for n in big]
    print('manifold3d intersect volumes: convert %.2fs, %d booleans %.2fs, max overlap %.4f mm3'%(t1-t,len(vols),time.perf_counter()-t1,max(v for *_,v in vols)))
except Exception as e: print('manifold3d n/a:',repr(e)[:200])
