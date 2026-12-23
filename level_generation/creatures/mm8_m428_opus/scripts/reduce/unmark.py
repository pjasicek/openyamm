"""unmark.py <glb>: takes the 'far_ears' mark of the source out of a freshly built working copy, whose far levels have no ears yet. In place."""
import sys; from glblib import Glb
g = Glb(sys.argv[1]); g.d['asset'].get('extras', {}).pop('far_ears', None); g.write(sys.argv[1])
