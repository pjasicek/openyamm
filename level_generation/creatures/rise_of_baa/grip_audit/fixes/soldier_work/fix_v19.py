from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/support_hand_rob.py')
s = p.read_text()
rep = [
    ("    for rnd in range(5):\n        raw = np.zeros((len(T), 3))\n",
     "    base = {n: [np.array(q_) for q_ in keys[n]] for n in ARM}\n"
     "    hw = max(3, int(round(0.05 * args.fps)))  # the spread: +-0.05 s, tapered\n"
     "    nblur = max(1, int(round(args.fps / 60.0)) ** 2)  # the smoothing: about 12 ms (one 1-2-1 pass at 60 fps)\n"
     "    for rnd in range(5):\n        raw = np.zeros((len(T), 3))\n"),
    ("            raw[k] = d * clw[k]\n            short_left[k] = float(np.linalg.norm(raw[k]))\n",
     "            raw[k] = d * clw[k]\n            short_left[k] = float(np.linalg.norm(raw[k]))\n"
     "            if args.debug and short_left[k] > 0.002:\n"
     "                print(f'  clear r{rnd} t {T[k]:.3f} w {clw[k]:.2f} short {short_left[k] * 100:.1f} cm push '\n"
     "                      f'{np.linalg.norm(push[k]) * 100:.1f} reach {np.linalg.norm(pbs[k] + push[k] - s_) / L:.3f} '\n"
     "                      f'out {unit(d) @ u_r if np.linalg.norm(d) > 0 else 0:+.2f}', flush=True)\n"),
    ("            cand = [acc[j] * (1 - abs(j - k) / 4) for j in range(max(0, k - 3), min(len(T), k + 4))]\n",
     "            cand = [acc[j] * (1 - abs(j - k) / (hw + 1)) for j in range(max(0, k - hw), min(len(T), k + hw + 1))]\n"),
    ("        sm = np.pad(spread, ((1, 1), (0, 0)), mode='edge')\n"
     "        push = (0.25 * sm[:-2] + 0.5 * sm[1:-1] + 0.25 * sm[2:]) * gate_k[:, None]\n",
     "        for _ in range(nblur):\n"
     "            sm = np.pad(spread, ((1, 1), (0, 0)), mode='edge')\n"
     "            spread = 0.25 * sm[:-2] + 0.5 * sm[1:-1] + 0.25 * sm[2:]\n"
     "        push = spread * gate_k[:, None]\n"),
    ("            if np.linalg.norm(push[k]) < 1e-5:\n                continue\n",
     "            if np.linalg.norm(push[k]) < 1e-5:\n"
     "                for n in ARM:\n"
     "                    keys[n][k] = base[n][k]\n"
     "                continue\n"),
    ("    # clearance (point 6): measured on the solved poses, the wrist moved off the shaft by the shortfall, spread over\n"
     "    # +-3 frames (tapered) and smoothed,",
     "    # clearance (point 6): measured on the solved poses, the wrist moved off the shaft by the shortfall, spread over\n"
     "    # +-0.05 s (tapered) and smoothed,"),
]
for a, b in rep:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
p.write_text(s)
print('ok')
