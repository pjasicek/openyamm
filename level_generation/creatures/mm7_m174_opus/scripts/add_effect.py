"""add_effect.py <library.yml in> <out>: the effect library with sun_crown.yml added as its last entry (the input is only read)."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text(); e = (Path(__file__).parent / 'sun_crown.yml').read_text(); assert 'openyamm:fx/sun_crown' not in s, 'already there'; out = Path(sys.argv[2]); t = out.with_suffix('.tmp'); t.write_text(s.rstrip('\n') + '\n' + e); t.replace(out); print('added sun_crown')
