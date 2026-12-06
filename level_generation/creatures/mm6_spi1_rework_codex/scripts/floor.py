from common import *
import yaml
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
import floor_audit
stage=P/'work/stage'
for version in ['before','after']:
    # The existing auditor accepts explicit bindings. Give it the private model and mounted runtime tables.
    folder=stage/f'floor-{version}';folder.mkdir(exist_ok=True)
    for name in ['assets_dev','assets_source']:
        link=folder/name
        if not link.exists():link.symlink_to(stage/'roots'/version)
    floor_audit.ROOT=folder
    actors=yaml.safe_load((OLD.parent/'actors.yml').read_text())
    res=floor_audit.audit('mm6','BSpider *',2.5,.01,actors=actors)
    save(P/f'review/{version}/floor.json',res)
