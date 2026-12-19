"""Bake the 1K intermediate maps on the same sampling grid as the 512px far set."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'lod_repair_claude/scripts'))
import transfer_textures
assert sys.argv[-1]=='1'
transfer_textures.SUPERSAMPLE=2
transfer_textures.main()
