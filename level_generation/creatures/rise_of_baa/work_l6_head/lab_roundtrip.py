import sys
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts')
import l6_headlib as HL
rgb = np.random.default_rng(1).integers(0, 256, (64, 64, 3)).astype(np.uint8)
back = HL.lab_to_rgb(HL.rgb_to_lab(rgb))
print('max roundtrip error', int(np.abs(back.astype(int) - rgb).max()))
print('white', HL.rgb_to_lab(np.array([[255, 255, 255]], np.uint8)).round(2), 'skin', HL.rgb_to_lab(np.array([[200, 150, 120]], np.uint8)).round(1))
