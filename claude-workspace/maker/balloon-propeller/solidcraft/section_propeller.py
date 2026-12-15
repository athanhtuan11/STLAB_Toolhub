"""Mat cat doc qua tam + qua 1 canh (huong in) -> PNG, thay duong khi va khe in lien.
  python section_propeller.py <stl> <out.png>"""
import sys
import numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
m = trimesh.load(sys.argv[1])
fig, axs = plt.subplots(2, 1, figsize=(12, 8), gridspec_kw={'height_ratios': [3, 1.2]})
for ax, (x0, x1), title in ((axs[0], (-20, 30), 'Mat cat doc y=-5 (qua ong canh) - HUONG IN, z=0 ban in'),
                            (axs[1], (-5, 95), 'Ca canh (y=-5)')):
    s = m.section(plane_origin=[0, -5, 0], plane_normal=[0, 1, 0])
    segs = [s.vertices[e.points][:, [0, 2]] for e in s.entities]
    ax.add_collection(LineCollection(segs, colors='k', linewidths=0.8))
    ax.set_xlim(x0, x1); ax.set_ylim(-1, 32 if ax is axs[0] else 6); ax.set_aspect('equal'); ax.grid(alpha=.3)
    ax.set_title(title); ax.set_xlabel('x mm'); ax.set_ylabel('z mm')
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=110)
