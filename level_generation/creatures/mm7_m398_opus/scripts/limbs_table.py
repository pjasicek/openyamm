"""limbs_table.py: limb thickness and joint heights of the native Standing bitmaps (read off by eye on the pixel grids review/inputs/grid_sa0.png and grid_sa2.png) against the same measures of the skinned game mesh.
Thickness = width of the part square to its own axis, seen from that side, at the named share of the bone; heights = pixels above the soles. 1 px = 9.55 mm."""
from motion import *
c = np.load(P / 'work/clips.npz'); R, p = c['Standing|R'][:1], c['Standing|p'][:1]; A = skin(R, p)[0]; p = p[0]; R = R[0]; U = .00955; pn = np.array(PARTS)[part]; J_ = lambda n: p[ix[n]]
def thick(parts, a, b, t, az, half=.05):
    d = J_(b) - J_(a); q = np.array([math.sin(math.radians(az)), -math.cos(math.radians(az)), 0]); d2 = d - q * (d @ q); L = np.linalg.norm(d2); d2 = d2 / L; s = np.cross(d2, q); f = FC[np.isin(pn[FC[:, 0]], parts)]; o = []
    for i, j in ((0, 1), (1, 2), (2, 0)): x, y = A[f[:, i]], A[f[:, j]]; u, v = (x - J_(a)) @ d2 - t * L, (y - J_(a)) @ d2 - t * L; k = (u * v < 0); w = (u[k] / (u[k] - v[k]))[:, None]; o.append((x[k] + (y[k] - x[k]) * w) @ s)
    o = np.concatenate(o); return np.ptp(o) / U
print('part | view | native px | model px | %')
for n, parts, a, b, t, az, nat in (('right upper arm, middle', ['Bone.humerus.R'], 'B_R_UpperArm', 'B_R_Forearm', .45, 0, 5.0), ('left upper arm, middle', ['Bone.humerus.L'], 'B_L_UpperArm', 'B_L_Forearm', .45, 0, 5.0), ('left elbow', ['Bone.humerus.L', 'Bone.ulna.L'], 'B_L_UpperArm', 'B_L_Forearm', .95, 0, 9.0),
        ('right gauntlet, middle', ['Cuff.plate.R'], 'B_R_Forearm', 'B_R_Hand', .55, 0, 9.0), ('left gauntlet, middle', ['Cuff.plate.L'], 'B_L_Forearm', 'B_L_Hand', .5, 0, 10.5), ('right cuff rim', ['Rim.cuff.R'], 'B_R_Forearm', 'B_R_Hand', .20, 0, 13.0), ('right gauntlet, middle', ['Cuff.plate.R'], 'B_R_Forearm', 'B_R_Hand', .55, 270, 9.5),
        ('right thigh bone, low', ['Bone.femur.R'], 'B_R_Thigh', 'B_R_Calf', .72, 0, 5.0), ('right thigh bone, low', ['Bone.femur.R'], 'B_R_Thigh', 'B_R_Calf', .72, 270, 4.5), ('right knee', ['Bone.femur.R', 'Bone.tibia.R', 'Bone.patella.R'], 'B_R_Thigh', 'B_R_Calf', .97, 0, 11.0),
        ('left boot, middle', ['Boot.L'], 'B_L_Calf', 'B_L_Foot', .62, 0, 11.0), ('left boot, middle', ['Boot.L'], 'B_L_Calf', 'B_L_Foot', .62, 270, 13.0), ('right boot, middle', ['Boot.R'], 'B_R_Calf', 'B_R_Foot', .62, 270, 13.0), ('left boot rim', ['Rim.boot.L'], 'B_L_Calf', 'B_L_Foot', .20, 0, 16.5), ('left boot rim', ['Rim.boot.L'], 'B_L_Calf', 'B_L_Foot', .20, 270, 20.0)):
    try: m = np.ptp(A[np.isin(pn, parts)] @ np.array([math.cos(math.radians(az)), math.sin(math.radians(az)), 0])) / U if 'boot rim' in n else thick(parts, a, b, t, az)
    except ValueError: m = float('nan')
    print(f'{n:26s} {"front" if az == 0 else "side ":6s} {nat:5.1f} {m:6.1f} {100 * m / nat:5.0f}')
print('height of | native px | model px | difference in % of 172 px')
box = lambda q, f=min: A[np.isin(pn, q)][:, 2]
for n, nat, m in (('left elbow', 107, J_('B_L_Forearm')[2] / U), ('right elbow', 112, J_('B_R_Forearm')[2] / U), ('left wrist', 92, J_('B_L_Hand')[2] / U), ('right wrist', 84, J_('B_R_Hand')[2] / U), ('left finger tips', 79, A[np.array([x.startswith('Finger') and x.endswith('.L') for x in pn])][:, 2].min() / U), ('right knee', 38, J_('B_R_Calf')[2] / U), ('left knee', 46, J_('B_L_Calf')[2] / U), ('left boot rim, top', 34, box(['Rim.boot.L']).max() / U), ('waist rim, lowest', 80, box(['Rim.waist']).min() / U), ('chin', 133, box(['Jaw']).min() / U), ('helmet rim, front', 151, box(['Rim.helm']).mean() / U), ('spike', 172, A[:, 2].max() / U)): print(f'{n:22s} {nat:5d} {m:6.1f} {100 * (m - nat) / 172:6.1f}')
