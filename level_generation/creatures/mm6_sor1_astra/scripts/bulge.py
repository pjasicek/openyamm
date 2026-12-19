from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]
src=P.parent/'mm6_sor1_followup2_claude/scripts/bulge_probe.py'
sys.argv=[str(src),sys.argv[1] if len(sys.argv)>1 else str(P/'work/s2/check.glb')]
exec(compile(src.read_text().replace('B_Pelvis','Bip01 Pelvis'),str(src),'exec'),dict(__name__='__main__',__file__=str(src)))
