"""final.json = LOD1, LOD2 and the shadows of c.json, LOD3 of a.json (all three levels were tested as candidates)"""
import json; from pathlib import Path
D = Path(__file__).resolve().parent; a, c = (json.loads((D / f'{x}.json').read_text()) for x in 'ac'); c['LOD3'] = a['LOD3']; (D / 'final.json').write_text(json.dumps(c, indent=1) + '\n'); print(c['LOD3'])
