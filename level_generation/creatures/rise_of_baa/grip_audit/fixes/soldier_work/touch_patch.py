"""One-off edit of touch_audit.py: name the bone that leads the deepest skin vertex of each failing frame."""
from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work/touch_audit.py')
s = p.read_text()
s = s.replace("""    pal = Wf[m.joints] @ m.inverse_binds
    out = []
    for prim""", """    pal = Wf[m.joints] @ m.inverse_binds
    out, leads = [], []
    for prim""")
s = s.replace("""        out.append(acc)
    return np.concatenate(out)""", """        out.append(acc)
        leads.append(lead[sel])
    return np.concatenate(out), np.concatenate(leads)""")
s = s.replace("""        hl = skin(W, LH) @ Si[:3, :3].T + Si[:3, 3]""", """        hl, hlead = skin(W, LH)
        hl = hl @ Si[:3, :3].T + Si[:3, 3]""")
s = s.replace("""        depth = float((prof[np.clip(((hs - edges[0]) / 0.02).astype(int), 0, len(edges) - 1)] - hr)[on].max()) \\
            if on.any() else -1.0
        rows.append([t, locked, d.min() * 100, depth * 100, False])""", """        dep = np.where(on, prof[np.clip(((hs - edges[0]) / 0.02).astype(int), 0, len(edges) - 1)] - hr, -1.0)
        deep = int(np.argmax(dep))
        rows.append([t, locked, d.min() * 100, float(dep[deep]) * 100, False, names[hlead[deep]]])""")
s = s.replace("""            print(f'   {r[0]:.3f} s: surface {r[2]:.2f} cm, depth in shaft {r[3]:+.2f} cm')""",
              """            print(f'   {r[0]:.3f} s: surface {r[2]:.2f} cm, depth in shaft {r[3]:+.2f} cm ({r[5]})')""")
p.write_text(s)
