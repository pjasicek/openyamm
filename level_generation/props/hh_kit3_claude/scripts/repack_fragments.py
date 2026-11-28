"""Join small, adjacent UV charts on their common edge before repacking a new paint upload."""
from pathlib import Path
import subprocess
import sys

import numpy as np

CREATURES = Path(__file__).resolve().parents[3] / 'creatures'
sys.path.insert(0, str(CREATURES / 'hh_derelict_claude/scripts'))
from join_fragments import join


if __name__ == '__main__':
    source, target = map(Path, sys.argv[1:3])
    runs, seconds = (sys.argv[3:5] + ['3', '40'][len(sys.argv[3:5]):])
    data = np.load(source)
    uv = np.ascontiguousarray(data['uv'], np.float64)
    labels, _ = join(uv, data['xyz'], data['tri'])
    charts = target.with_name(target.stem + '_charts.npz')
    np.savez(charts, uv=uv, island=labels)
    subprocess.run([sys.executable, '-I', CREATURES/'claude_shared/sparrow_pack.py', charts, target,
                    '--runs', runs, '--seconds', seconds, '--sep', '4'], check=True)
