#pragma once

#include "game/content/ContentModHandIns.h"
#include "game/content/ContentModTables.h"

#include <functional>
#include <set>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// The content mods' player portraits and adventurers (devdocs/modding/PCS_AND_PAPERDOLLS.md "A PC in a content mod")
// checked against the composed character_data and roster rows, the same in the game (GameDataLoader) and in
// `oymap mod check`.
//
// A portrait a mod adds or patches wears an existing body: every doll layer is a layer some game row draws, or an icon
// of the mod's own (<mod>_...); its face prefix is the mod's own <mod>_<name> with at least frame 01 among the mod's
// icons (a missing frame shows frame 01), or a game row's prefix. An adventurer's picture names a portrait (its
// number minus one); a hand-in's recruit names an adventurer. `modIconExists(mod, name)` says whether the mod ships the
// icon <name>.png (assets/icons/ or assets/icons_x2/). `warnings` gets the frames a mod's portrait lacks.
std::vector<std::string> contentModCharacterProblems(
    const std::vector<ContentModRow> &characterRows,
    const ContentModTableProvenance &characters,
    const std::vector<ContentModRow> &rosterRows,
    const ContentModTableProvenance &roster,
    const std::vector<ContentModHandIn> &handIns,
    const std::function<bool(const std::string &mod, const std::string &icon)> &modIconExists,
    std::vector<std::string> &warnings);

// An adventurer's picture as the composed roster holds it, against the portrait it names: when that character_data row
// is a mod's, the picture's writer (the mod that patched it, else the adventurer's adder) is that mod or requires it
// (`reaches(writer, owner)`, ContentModManifest::reaches). The portrait's existence is contentModCharacterProblems'.
std::vector<std::string> contentModRosterPictureOwnerProblems(
    const std::vector<ContentModRow> &rosterRows,
    const ContentModTableProvenance &roster,
    const ContentModTableProvenance &characters,
    const std::function<bool(const std::string &writer, const std::string &owner)> &reaches);

// The 56 portrait frames a face shows (portrait_frame_data.txt, face_animations.txt): <prefix>01 ... <prefix>56.
inline constexpr int ContentModPortraitFrameCount = 56;

// A portrait face set cooked into one atlas (tools/cook_mod.py, like the game's own: tools/cook_ui_textures.py) is
// faces_<set>.oytex with faces_<set>.yml beside it, in the mod's assets/icons_x2/. The HUD draws every frame the
// manifest lists from the atlas; a release ZIP ships the first frame's PNG (menus) and leaves the others out.

// The manifest a portrait frame belongs to: faces_<set>.yml for <set>NN or <set>-NN (lower case), else empty.
std::string contentModFaceAtlasManifestName(const std::string &frame);
// The frames a face atlas manifest lists, lower case; empty for text that is no such manifest.
std::vector<std::string> contentModFaceAtlasFrames(const std::string &manifestText);
// Of a mod's files (relative to its folder), the frame PNGs (assets/icons_x2/ or assets/icons/) its face atlases list
// after their first, which `oymap mod zip` leaves out, as path keys (contentModPathKey). `readText(file)` reads one of
// the files.
std::set<std::string> contentModFaceAtlasFramesLeftOut(
    const std::vector<std::string> &files,
    const std::function<std::string(const std::string &file)> &readText);
}
