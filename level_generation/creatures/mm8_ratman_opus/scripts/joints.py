"""Joints of the bind pose (metres, Blender axes: he faces -y, his left is +x), read from the native bitmaps: front view for x and z, side view for y and z, 1 px = 9.70 mm.
Lengths are the sprite's: thigh .415, shin .43, upper arm .305, forearm .33, hand .29 to the fingertip. The bind pose is symmetric, half way between his stand and his blows."""
import numpy as np
f = lambda x, fw, z: np.array([x, -fw, z], float)          # fw = forward, as in the side view of the sprite
S = 103.0679
J = {'Pelvis': f(0, -.115, .90), 'Spine': f(0, -.118, .985), 'Spine1': f(0, -.088, 1.115), 'Spine2': f(0, -.018, 1.245),
     'Neck': f(0, .125, 1.362), 'Head': f(0, .285, 1.395), 'Jaw': f(0, .355, 1.318)}
L = {'Clavicle': f(.045, .075, 1.385), 'UpperArm': f(.235, .085, 1.362)}
L['Forearm'] = L['UpperArm'] + .305 * f(.56, -.18, -.81) / np.linalg.norm([.56, .18, .81])
L['Hand'] = L['Forearm'] + .330 * f(.34, .80, -.42) / np.linalg.norm([.34, .80, .42])
L['Thigh'] = f(.088, -.105, .865)
L['Calf'] = L['Thigh'] + .415 * f(.20, .40, -.89) / np.linalg.norm([.20, .40, .89])
L['Foot'] = L['Calf'] + .425 * f(.02, -.42, -.905) / np.linalg.norm([.02, .42, .905])
TAIL = np.array([f(*q) for q in ((0, -.215, .925), (0, -.320, .845), (0, -.395, .745), (0, -.450, .650), (0, -.510, .575), (0, -.590, .530), (0, -.680, .520), (0, -.765, .545))])
