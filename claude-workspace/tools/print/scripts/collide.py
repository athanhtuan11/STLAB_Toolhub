"""Kiem va cham giua cac STL lap rap bang phep GIAO KHOI (manifold3d) - thay cho trimesh.contains (cham, ton RAM ~8 GB o hub).

Dung (python cua tools/model-study/.venv co manifold3d):
  collide.py <thu_muc_asm> --solids tray,body,cap [--prefix x-] [--pairs tray:body,cap:body] [--tol 0.001] [--json out.json]
  - moi file <prefix>*.stl (linh kien gia) giao voi tung solid
  - cac cap --pairs giao voi nhau
In moi dong: "<a> x <b> = <the tich giao mm3>"; JSON ghi {"a|b": vol}. Exit 0 luon (gate do script goi quyet).
Luoi khong kin (not watertight) -> bao 'KHONG KIN' va dung trimesh.contains theo lo 2000 diem (du phong).
"""
import argparse, json, os, sys, time
import numpy as np
import trimesh
import manifold3d as mf


def to_manifold(mesh):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
                               tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))


def load(path):
    m = trimesh.load(path, force='mesh')
    m.merge_vertices()
    return m


def inter_vol(a, b, ma, mb):
    """The tich giao (mm3). None neu khong tinh duoc bang manifold."""
    if ma is None or mb is None:
        return None
    lo = np.maximum(a.bounds[0], b.bounds[0])
    hi = np.minimum(a.bounds[1], b.bounds[1])
    if np.any(hi <= lo):                       # hop bao khong cham -> 0
        return 0.0
    return float((ma ^ mb).volume())


def fallback_points(a, b, n=4000, batch=2000):
    """Du phong: so diem tren mat a nam trong b (theo lo, it RAM)."""
    pts = a.sample(n)
    return int(sum(int(b.contains(pts[i:i + batch]).sum()) for i in range(0, len(pts), batch)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('asm')
    ap.add_argument('--solids', required=True)
    ap.add_argument('--prefix', default='x-')
    ap.add_argument('--pairs', default='')
    ap.add_argument('--json')
    a = ap.parse_args()
    t0 = time.time()
    solids = a.solids.split(',')
    xs = sorted(f[:-4] for f in os.listdir(a.asm) if f.startswith(a.prefix) and f.endswith('.stl'))
    names = solids + xs
    mesh, man = {}, {}
    for n in names:
        mesh[n] = load(os.path.join(a.asm, n + '.stl'))
        try:
            mo = to_manifold(mesh[n])
            man[n] = mo if mo.status() == mf.Error.NoError and not mo.is_empty() else None
        except Exception:
            man[n] = None
    jobs = [(x, s) for x in xs for s in solids]
    jobs += [tuple(p.split(':')) for p in a.pairs.split(',') if p]
    out = {}
    for x, s in jobs:
        v = inter_vol(mesh[x], mesh[s], man[x], man[s])
        if v is None:
            npt = fallback_points(mesh[x], mesh[s])
            out['%s|%s' % (x, s)] = {'points': npt}
            print('%s x %s = %d diem (KHONG KIN - du phong contains)' % (x, s, npt))
        else:
            out['%s|%s' % (x, s)] = {'vol': round(v, 4)}
            print('%s x %s = %.4f mm3' % (x, s, v))
    print('collide: %d cap, %.1f s' % (len(jobs), time.time() - t0))
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
