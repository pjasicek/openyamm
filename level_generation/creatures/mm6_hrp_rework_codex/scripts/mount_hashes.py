"""Both private mounts' relative paths and SHA-256 contents, deduplicating only verified hard links."""
from pathlib import Path
import hashlib,os,json,gzip
P=Path(__file__).resolve().parents[1]
def sha(f):
    with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
cache={};roots={};dest=P/'review/game'
for mode in ('before','after'):
    root=P/'work/roots'/mode;acc=hashlib.sha256();count=0;size=0
    with gzip.open(dest/f'{mode}_mount.sha256.gz','wb') as out:
        for directory,dirs,files in os.walk(root):
            dirs.sort()
            for name in sorted(files):
                f=Path(directory)/name;s=f.stat();k=(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
                if k not in cache:cache[k]=sha(f)
                b=(cache[k]+'  '+f.relative_to(root).as_posix()+'\n').encode()
                acc.update(b);out.write(b);count+=1;size+=s.st_size
    roots[mode]=dict(path=str(root),sha256=acc.hexdigest(),regular_files=count,total_bytes=size)
items=[P/'work/HARPY.abc',P/'work/before_rework/mm6_hrp.glb',P/'work/before_rework/runtime/mm6_hrp.glb',P/'export/mm6_hrp.glb',P/'work/cooked/worlds/mm6/models/mm6_hrp.glb',P.parents[2]/'build/game/openyamm']
(P/'review/hashes.json').write_text(json.dumps(dict(files={str(f):sha(f) for f in items},mounted_roots=roots),indent=2))
