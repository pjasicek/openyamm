#pragma once

#include "core/Coplanar.h"

#include <filesystem>
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace YAML
{
class Node;
}

namespace OpenYAMM::Studio
{
// Models copied from shipped maps and the overlaps they bring with them (the example mod's boat, Evenmorn's own:
// three pairs of faces in one plane and two back to back, which Evenmorn has itself). The audit and the build say
// such a pair as `info` and not as a warning or an error, when the shipped map's own models have the same pair
// (markOutdoorPairsAsShipped, core/Coplanar.h).
//
// Which models of a built map are copies is said by its project's sketch; an installed map carries the list in its
// <stem>.studio.yml (`model_copies`, written by `oymap install`), a file a content mod does not ship. A content mod
// carries the same list alone in maps/<stem>.model_copies.yml (ModelCopiesFileSuffix, written by `oymap mod pack`),
// which the audit of the installed map reads beside it: nothing else of that file is read, and a listed copy counts
// only where its faces are the shipped model's, face for face, so the list cannot hide a pair the shipped model does
// not have. A map audited without its project or either file has no copies, and every pair is reported as before.
inline constexpr const char *ModelCopiesFileSuffix = ".model_copies.yml";

// The sketch's structures that copy shipped models as they are: `kind: model` with `from: {map, models}` and
// without `drop_overlaps` (whose faces are no longer the shipped ones). `world`: the project's, for a `from` that
// names none.
std::vector<OutdoorModelCopy> sketchModelCopies(const YAML::Node &sketch, const std::string &world);

// The same list of an installed map's <stem>.studio.yml, and its lines there (empty for no copy).
std::vector<OutdoorModelCopy> studioFileModelCopies(const YAML::Node &studioFile);
std::string modelCopiesStudioText(const std::vector<OutdoorModelCopy> &copies);

// The shipped maps read so far, by "<asset root>|<world>|<map file>"; nothing for one that could not be read.
using OutdoorShippedMaps = std::map<std::string, std::optional<OutdoorShippedModels>>;

// Marks the pairs (of `models`; with `backToBack` the pairs of findOutdoorBackToBackFaces, else of
// findOutdoorCoplanarFaces) that the copies brought with them, and returns how many. A shipped map is read from the
// asset root (worlds/<world>/maps/<map>, as the build reads it to copy from) only when a pair lies wholly in one of
// its copies, once: `shipped` keeps it.
size_t markOutdoorPairsAsShipped(
    const std::vector<Game::OutdoorBModel> &models,
    std::vector<OutdoorCoplanarPair> &pairs,
    bool backToBack,
    const std::vector<OutdoorModelCopy> &copies,
    const std::filesystem::path &assetRoot,
    OutdoorShippedMaps &shipped);
}
