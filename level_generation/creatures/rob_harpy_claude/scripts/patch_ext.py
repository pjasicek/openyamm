"""One-off: turn the project copy add_region_ext.py into the 'extend' variant (see its docstring)."""
from pathlib import Path

p = Path(__file__).resolve().parent / 'add_region_ext.py'
s = p.read_text()
s = s.replace('''#!/usr/bin/env python3
"""Add a body region''', '''#!/usr/bin/env python3
"""rob_harpy project copy of xeen_tiers_claude/add_region.py with one more spec key, "extend": true: the classified
texels are added to the channel's existing texels (union) instead of filling an empty channel, and the channel's ramp is
replaced on every material (listed skins get their colour, every other skin the ramp fitted to the base colour, which
drops the base skins' old tint on that channel; they are not bound from this copy). Used to grow the harpy's bracer
channel 1 into all her garments (bracers, bra, bikini bottom and hips).

Add a body region''', 1)
s = s.replace('''        wfull = np.asarray(weight, np.float64) / 255
        for c in spec.get('exclude_channels', []):''', '''        wfull = np.asarray(weight, np.float64) / 255
        if spec.get('extend'):
            wfull = np.maximum(wfull, mask_full[..., ch])
        for c in spec.get('exclude_channels', []):''', 1)
s = s.replace('''        if arr[..., ch].max() > 0:''', '''        if arr[..., ch].max() > 0 and not spec.get('extend'):''', 1)
s = s.replace('''            if len(ramps) != ch:''', '''            if spec.get('extend'):
                skins = mat_skins.get(mi, set())
                rule = next((spec['skins'][s] for s in skins if s in spec.get('skins', {})), None)
                ramps[ch] = coloured_ramp(identity, rule, reference) if rule else identity
                continue
            if len(ramps) != ch:''', 1)
s = s.replace("sys.path.insert(0, str(HERE))\nsys.path.insert(0, str(HERE.parent / 'claude_shared'))",
              "XT = HERE.parents[1] / 'xeen_tiers_claude'\nsys.path.insert(0, str(XT))\n"
              "sys.path.insert(0, str(HERE.parents[1] / 'claude_shared'))", 1)
p.write_text(s)
print('patched', s.count("spec.get('extend')"))
