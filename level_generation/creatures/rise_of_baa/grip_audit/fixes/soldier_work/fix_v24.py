from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/support_hand_rob.py')
s = p.read_text()
rep = [
    ("            need, d = shortfall(Ws[k], m.world(pose2))\n",
     "            Wf = m.world(pose2)\n            need, d = shortfall(Ws[k], Wf)\n"),
    ("                if np.linalg.norm(pbs[k] - s_) > 0.9 * L and d @ u_r > 0:  # near full reach: no further out\n"
     "                    d = unit(d - u_r * (d @ u_r))\n"
     "                away[k] = d\n",
     "                if np.linalg.norm(pbs[k] - s_) > 0.9 * L and d @ u_r > 0:  # near full reach: no further out\n"
     "                    d = unit(d - u_r * (d @ u_r))\n"
     "                if oskin and need > 0:  # not into the other arm: the way towards its nearest hand or forearm\n"
     "                    hp, op = hand_skin(Wf)[::3], hand_skin(Wf, oskin)[::3]  # skin within 8 cm taken out\n"
     "                    dd = np.linalg.norm(hp[:, None, :] - op[None, :, :], axis=2)\n"
     "                    i, j = np.unravel_index(int(np.argmin(dd)), dd.shape)\n"
     "                    if dd[i, j] < 0.08 and d @ (op[j] - hp[i]) > 0:\n"
     "                        u_o = unit(op[j] - hp[i])\n"
     "                        d2 = d - u_o * (d @ u_o)\n"
     "                        S = Ws[k][sock]\n"
     "                        uw = unit(S[:3, :3] @ u_s)\n"
     "                        d2 = d2 - uw * (d2 @ uw)\n"
     "                        if np.linalg.norm(d2) > 0.3:\n"
     "                            d = unit(d2)\n"
     "                away[k] = d\n"),
]
for a, b in rep:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
p.write_text(s)
print('ok')
