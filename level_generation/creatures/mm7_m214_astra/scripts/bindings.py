"""Run the engine's binding validator on an isolated private root."""
import subprocess,os
from pathlib import Path
assert os.environ['LANE_E']=='1'
P=Path(__file__).resolve().parents[1]
G=P/'work/private_game'
cmd=[str(G/'openyamm'),'--world','mm7','--asset-root',str(G/'assets'),'--extra-mount',str(P/'work/cand/cooked'),'--headless-validate-actor-models','--all-worlds']
# The private executable reads this setting from its own settings.ini in headless mode.
s=G/'settings.ini'
assert s.stat().st_nlink==1
s.write_text(s.read_text().replace('vsync=false','vsync=true'))
subprocess.run(cmd,cwd=G,env=dict(os.environ,OPENYAMM_START_MINIMIZED='1',SDL_AUDIODRIVER='dummy'),check=True,timeout=480)
