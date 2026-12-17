"""One-off edit: l6_build.sh and l6_lod.sh call the project's scripts/grip_fix.sh <in> <out> (grip agent's clip
channels, socket translation, finger weights; deterministic, re-applicable) as the last geometry/animation step when
it exists. Without it both scripts behave as before."""
from pathlib import Path

S = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts')


def edit(name, pairs):
    p = S / name
    t = p.read_text()
    for a, b in pairs:
        assert t.count(a) == 1, (name, a)
        t = t.replace(a, b)
    p.write_text(t)
    print('patched', name)


edit('l6_build.sh', [
    ("""# Usage: l6_build.sh <family>""",
     """# Optional scripts/grip_fix.sh <in glb> <out glb> (grip fixes: clip channels, socket translation, finger weights; owned
# by the grip work, only called here) runs last, after the cut and before the copy to the output, so a rebuild from
# before_texpass keeps the grip.
# Usage: l6_build.sh <family>"""),
    ("""if [ -f cut_pieces.txt ]; then
    python3 "$S/l6_cut_pieces.py" "$f" "../work/tiers$TAG.glb" "../work/tiers_cut$TAG.glb" $(grep -v '^#' cut_pieces.txt) | tail -1
    cp "../work/tiers_cut$TAG.glb" "$OUT"
else
    cp "../work/tiers$TAG.glb" "$OUT"
fi
""", """if [ -f cut_pieces.txt ]; then
    python3 "$S/l6_cut_pieces.py" "$f" "../work/tiers$TAG.glb" "../work/tiers_cut$TAG.glb" $(grep -v '^#' cut_pieces.txt) | tail -1
    last=../work/tiers_cut$TAG.glb
else
    last=../work/tiers$TAG.glb
fi
if [ -f grip_fix.sh ]; then
    bash grip_fix.sh "$last" "../work/tiers_grip$TAG.glb" | tail -2
    last=../work/tiers_grip$TAG.glb
fi
cp "$last" "$OUT"
"""),
])
edit('l6_lod.sh', [
    ("""# Run through heavyslot (Blender inside). Usage: l6_lod.sh <family>""",
     """# The far LODs are rebuilt from LOD0's vertex buffers (build_lods.py: LOD0's skin weights copied, no weight transfer;
# clips kept), so the far meshes take LOD0's weights; the project's optional scripts/grip_fix.sh <in> <out> (grip
# work, only called here) is applied once more after the repair so every mesh carries the grip fix exactly.
# Run through heavyslot (Blender inside). Usage: l6_lod.sh <family>"""),
    ("""tail -3 "$P/work/fix_variant_maps.log"
cp "$P/work/rob_${f}_lodfix.glb" "$P/export/rob_$f.glb"
""", """tail -3 "$P/work/fix_variant_maps.log"
if [ -f "$P/scripts/grip_fix.sh" ]; then
    bash "$P/scripts/grip_fix.sh" "$P/work/rob_${f}_lodfix.glb" "$P/work/rob_${f}_lodfix_grip.glb" | tail -2
    cp "$P/work/rob_${f}_lodfix_grip.glb" "$P/export/rob_$f.glb"
else
    cp "$P/work/rob_${f}_lodfix.glb" "$P/export/rob_$f.glb"
fi
"""),
])
