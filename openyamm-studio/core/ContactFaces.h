#pragma once

#include "core/GlbWriter.h"
#include "core/compile/IndoorGeometryMetadata.h"

#include <filesystem>
#include <functional>
#include <set>
#include <string>
#include <vector>

namespace OpenYAMM::Studio
{
// What dropCoveredContactFaces left out: how many faces, and their area in square units.
struct ContactFaceDrop
{
    size_t faces = 0;
    double area = 0.0;
};

// D-213 (devdocs/xeen/reviews/D213_DECISION.md): the faces tagged `solidContact` (an upright side or the underside of a
// static, solid block) that opposite faces of their own plane wholly cover are not built: a raised level's edge on its
// room's wall, the shared edge of two side-by-side levels, a flight's head against the level it climbs to, a
// platform's underside on a level or platform top. Each lies between two solids or against the map's outside, and the
// cover in the same plane keeps the wall, riser or floor there. A tagged face goes when the overlaps with its covers
// add up to at least its area less max(1, a thousandth of it) square units; one only partly covered stays (no
// clipping). A cover is any other drawn face facing the other way in that plane (Coplanar.h's tolerances: normals
// opposite within about a twentieth of a degree, every corner of each within a unit of the other's plane), except a
// portal, a face of a node with the `invisible` or `untouchable` flag, of a node that moves (a mechanism's source node,
// MECH_), with a cog number, or translucent, liquid (face attribute bits, a `water` or `lava` surface) or see-through
// (`showsThrough` of its texture, lower case): the face behind would show through those, move into view, or be shown
// by an event. A tagged face of such a node stays too. Every face is judged against the faces as they were before the
// pass, so two tagged faces that cover each other both go. A node keeps its faces when every one of them would go (a
// node of the mesh needs a face).
ContactFaceDrop dropCoveredContactFaces(
    std::vector<GlbNode> &nodes,
    const Editor::EditorIndoorGeometryMetadata &metadata,
    const std::function<bool(const std::string &)> &showsThrough);

// Of `textures` (lower case), those the game draws with transparent texels (cut-outs: bars, grates), found under each
// root (an asset root or a mount) in any world's textures_x4/<name>.oytex (the cooked texture's alpha statistics) or,
// where no cooked picture is found, textures_x2/<name>.png (a picture with an alpha channel or a transparent colour).
std::set<std::string> seeThroughTexturesIn(
    const std::vector<std::filesystem::path> &roots,
    const std::set<std::string> &textures);
}
