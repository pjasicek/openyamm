#pragma once

#include "engine/ApplicationConfig.h"

#include <filesystem>
#include <string>

namespace OpenYAMM::Game
{
// `--headless-export-face-culling <map> <output.json>`: a map's faces as the game loads them, with what the world's
// backFaceCulling decides for each (game/maps/BackFaceCulling.h): corners in winding order, the stored plane normal,
// whether the face is eligible, has a back-to-back twin, is culled under `original` and has see-through texels, and an
// outdoor map's terrain heights. tools/back_face_culling/survey.py reads it to list the faces culling would hide.
// `@<list>` instead of a map: one "<map> <output.json>" pair per line, exported after one load of the game data.
int exportBackFaceCulling(
    const Engine::ApplicationConfig &config,
    const std::filesystem::path &basePath,
    const std::string &mapFileName,
    const std::filesystem::path &outputPath);
}
