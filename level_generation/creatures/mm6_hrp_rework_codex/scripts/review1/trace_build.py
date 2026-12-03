"""Link one observation-only renderer object into a private copy of the desktop game."""
import hashlib
import json
import shlex
import subprocess
from pathlib import Path

project = Path(__file__).resolve().parents[2]
repo = project.parents[2]
out = project / 'work/review1/instrument'
out.mkdir(exist_ok=True)
original = repo / 'engine/render/ModelRenderer.cpp'
source = original.read_text()
anchor = '            const uint32_t meshIndex = shadowChain ? base.shadowMeshes[level]'
assert source.count(anchor) == 1
probe = """
            if (asset->sourcePath.find("mm6_hrp") != std::string::npos && !view.keepState)
            {
                std::printf("HRP_DRAW %u %u %d %d %u %u %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f\\n",
                    handle.index, variant, view.shadowCascade, view.forcedLevel, keptLevel, level, pixels,
                    modelBoundsDiameter(*pBounds), view.focalPixels, view.orthographicPixelsPerUnit,
                    (pBounds->min[0] + pBounds->max[0]) / 2, (pBounds->min[1] + pBounds->max[1]) / 2,
                    (pBounds->min[2] + pBounds->max[2]) / 2, view.camera[0], view.camera[1], view.camera[2]);
            }
"""
private = out / original.name
private.write_text('#include <cstdio>\n' + source.replace(anchor, probe + anchor))
flags_file = repo / 'build/engine/CMakeFiles/openyamm_engine.dir/flags.make'
flags = [part for line in flags_file.read_text().splitlines() if line.startswith('CXX_')
         for part in shlex.split(line.split(' = ', 1)[1])]
obj = out / 'ModelRenderer.cpp.o'
subprocess.run(['/usr/bin/c++', *flags, '-c', private, '-o', obj], check=True)
link = shlex.split((repo / 'build/game/CMakeFiles/openyamm.dir/link.txt').read_text())
link = [arg for arg in link if not arg.startswith('-Wl,--dependency-file=')]
game = out / 'openyamm'
link[link.index('-o') + 1] = str(game)
link.insert(link.index('libopenyamm_game.a'), str(obj))
subprocess.run(link, cwd=repo / 'build/game', check=True)
files = (original, private, obj, game, repo / 'build/game/openyamm')
(out / 'hashes.json').write_text(json.dumps({str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2))
