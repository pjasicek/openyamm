# Sourced by rebuild.sh. Our private animation library (anim_library/, git-ignored but for its README.md, which
# says what it holds), found from the repository root of this checkout. A public clone has the folder with only that
# README.md in it, so the check is for the donor files rebuild.sh reads, not for the folder.
OY_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && git rev-parse --show-toplevel)" || return 1
oy_no_library() {
    echo "libpath.sh: $1. It is part of our private animation library, which is not in the repository" >&2
    echo "(only $OY_ROOT/level_generation/creatures/ANIM_LIBRARY.md is)." >&2
    echo "Use donor clips from MM9 or shipped models instead: docs/modding/MONSTERS.md, \"Donor animations\"." >&2
}
# Folder of the RPG humanoid set inside anim_library/ (renamed more than once; found by content).
L=""
for oy_set in "$OY_ROOT"/anim_library/*/1Hand.glb; do
    if [ -f "$oy_set" ] && [ -f "$(dirname "$oy_set")/Armed.glb" ]; then
        L="$(dirname "$oy_set")"
        break
    fi
done
if [ -z "$L" ]; then
    oy_no_library "no humanoid animation set (<set>/1Hand.glb and Armed.glb) under $OY_ROOT/anim_library"
    return 1
fi
# Mixamo library
MX="$OY_ROOT/anim_library/mixamo"
if ! compgen -G "$MX/*.fbx" > /dev/null; then
    oy_no_library "no Mixamo clips ($MX/*.fbx)"
    return 1
fi
