from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work/body_v18.txt')
s = p.read_text()
rep = [
    ("        clw[k] = max(1.0 - a_, 1.0 - wr, bo)  # how far the hand is off the shaft (the clearance pass's weight)\n",
     "        clw[k] = max(1.0 - wr, bo, 1.0 - float(smooth(w_e / 0.3)))  # off the shaft (the clearance pass's weight)\n"),
    ("    push = np.zeros((len(T), 3))\n", "    push, acc = np.zeros((len(T), 3)), np.zeros((len(T), 3))\n"),
    ("            short_left[k] = float(np.linalg.norm(d))\n", ""),
    ("            raw[k] = d * clw[k]\n", "            raw[k] = d * clw[k]\n            short_left[k] = float(np.linalg.norm(raw[k]))\n"),
    ("        push = push + raw\n", "        acc = acc + raw\n"),
    ("            cand = [push[j] * (1 - abs(j - k) / 4)", "            cand = [acc[j] * (1 - abs(j - k) / 4)"),
    ("            newloc = arm_ik(Ws[k], locs[k], pbs[k] + push[k], Rbs[k], n_loc, info)\n",
     "            newloc = arm_ik(Ws[k], locs[k], pbs[k] + push[k], Rbs[k], n_loc, {'reach_clamped_frames': 0})\n"),
    ("    # +-3 frames (tapered) and smoothed, the arm solved again; the reach limit and the hand's turn make one round\n"
     "    # short of the mark, so four rounds\n",
     "    # +-3 frames (tapered) and smoothed, the arm solved again; the reach limit and the hand's turn leave one round\n"
     "    # short of the mark, so the shortfalls add up over four rounds\n"),
]
for a, b in rep:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
p.write_text(s)
print('ok')
