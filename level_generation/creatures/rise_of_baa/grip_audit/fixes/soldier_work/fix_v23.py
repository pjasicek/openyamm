from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/support_hand_rob.py')
s = p.read_text()
rep = [
    ("axes = []\nfor p in args.props.split(','):\n    pg = Glb(p)\n"
     "    P = pg.accessor(pg.json['meshes'][pg.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION'])\n"
     "    P = P.astype(float)\n",
     "axes, verts = [], []\nfor p in args.props.split(','):\n    pg = Glb(p)\n"
     "    P = pg.accessor(pg.json['meshes'][pg.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION'])\n"
     "    P = P.astype(float)\n    verts.append(P)\n"),
    ("R_shaft = max(a[4] for a in axes)\n",
     "R_shaft = max(a[4] for a in axes)\n"
     "# the props' radius along the axis (2 cm bins, each the widest of itself and its neighbours: a head or a blade\n"
     "# counts where it is), for the clearance of point 6\n"
     "PV = np.concatenate(verts) - c_s\n"
     "pv_s = PV @ u_s\n"
     "r_edges = np.arange(pv_s.min(), pv_s.max() + 0.02, 0.02)\n"
     "r_prof = np.zeros(len(r_edges))\n"
     "np.maximum.at(r_prof, np.clip(((pv_s - r_edges[0]) / 0.02).astype(int), 0, len(r_edges) - 1),\n"
     "              np.linalg.norm(PV - np.outer(pv_s, u_s), axis=1))\n"
     "r_prof = np.maximum(r_prof, np.maximum(np.r_[r_prof[1:], 0.0], np.r_[0.0, r_prof[:-1]]))\n"),
    ("    r_ = np.where((sv_ > s_all[0]) & (sv_ < s_all[1]), r_, np.inf)\n"
     "    need = max(0.0, R_shaft + args.clear - float(r_.min())) if np.isfinite(r_.min()) else 0.0\n",
     "    on = (sv_ > r_edges[0] - 0.01) & (sv_ < r_edges[-1] + 0.01)\n"
     "    rp = r_prof[np.clip(((sv_ - r_edges[0]) / 0.02).astype(int), 0, len(r_edges) - 1)]\n"
     "    need = max(0.0, float((rp + args.clear - r_)[on].max())) if on.any() else 0.0\n"),
]
for a, b in rep:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
p.write_text(s)
print('ok')
