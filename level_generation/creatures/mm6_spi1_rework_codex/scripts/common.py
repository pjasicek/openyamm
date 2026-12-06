from pathlib import Path
import hashlib,json,sys
P=Path(__file__).resolve().parents[1]
REPO=P.parents[2]
OLD=P/'work/before_rework/mm6_spi1.glb'
OUT=P/'export/mm6_spi1.glb'
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
def save(f,data):f.write_text(json.dumps(data,indent=2)+'\n')
