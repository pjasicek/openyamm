"""Where cloth stretches: stretch.py <clip> <frame> [part] -> the worst edges with rest length, place and weights."""
import sys; import numpy as np; import fast; from pose import Fig
G = Fig(); X = G.mesh(sys.argv[1], int(sys.argv[2])); E = fast.edges(G.F); L = np.linalg.norm(G.V[E[:, 0]] - G.V[E[:, 1]], axis=1); k = L > .012; E, L = E[k], L[k]; part = np.array([str(x) for x in G.vp]); m = np.char.startswith(part[E[:, 0]], sys.argv[3]) if len(sys.argv) > 3 else np.ones(len(E), bool); E, L = E[m], L[m]
r = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L; w = lambda v: ' '.join(f'{G.N[j][2:] if G.N[j][:2] == "B_" else G.N[j]}{G.W[v, j]:.2f}' for j in np.argsort(-G.W[v])[:4] if G.W[v, j] > 0)
for i in np.argsort(-r)[:14]: a, b = E[i]; print(f'{r[i]:.2f} {L[i] * 1000:.0f} mm {part[a]}', G.V[a].round(3), w(a), '|', G.V[b].round(3), w(b))
