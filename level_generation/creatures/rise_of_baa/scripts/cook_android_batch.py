"""Run cook_models on exactly the reviewed sources from install_batch.sh under its install lock."""
import re
import sys
from pathlib import Path
from types import SimpleNamespace

repo = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(repo / 'tools'))
import cook_models


def cook(names):
    if not names or len(set(names)) != len(names) or any(not re.fullmatch('rob_[a-z0-9_]+', n) for n in names):
        raise ValueError('Expected distinct Rise of Baa model names')
    source = repo / 'assets_source'
    paths = [source / 'engine/models' / (name + '.glb') for name in names]
    for path in paths:
        if path.resolve(strict=True) != path:
            raise ValueError(path)
    # A truthy only is essential. Full cooks prune everything outside the selected models.
    args = SimpleNamespace(source=source, output=None, only=names, profile='android', force=False,
                           cooker=repo / 'build/game/openyamm_model_texture_cook')
    cook_models.cook(args, cook_models.Rules(repo / 'tools/cook/model_textures.yml'), paths)


if __name__ == '__main__':
    cook(sys.argv[1:])
