"""gait_rows.py <actors.yml> <glb>: the shared gait gate (stride, window, floor) on a model with the rows of another actors.yml, as bind.py writes it. gait_gate.py --set reaches only the clips and strides of the installed rows, never their scale: --set scale=103.8 was silently judged at 110.6."""
import sys, yaml; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/postprocess')); import gait_gate as G
rows, glb = Path(sys.argv[1]), Path(sys.argv[2])
def bindings(world, model): a = yaml.safe_load(rows.read_text())['actors']; return a, [x for x in a if Path(x['model']).name == model]
G.bindings = bindings; m = bindings('mm8', 'mm8_m460.glb')[1]; print('scale in the rows', {x['scale'] for x in m}); a = m[0]['animation']
sys.argv = ['gait_gate.py', '--world', 'mm8', '--model', 'mm8_m460.glb', '--candidate', str(glb), '--set', f"stride_length={a['stride_length']}", '--set', f"run_stride_length={a['run_stride_length']}"]; sys.exit(G.main())
