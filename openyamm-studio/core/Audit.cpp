#include "core/Audit.h"

#include "core/ChestKinds.h"

#include "core/Coplanar.h"
#include "core/Compare.h"
#include "core/EyeSector.h"
#include "core/IndoorLowering.h"
#include "core/Looks.h"
#include "core/Metrics.h"
#include "core/OutdoorInteractive.h"
#include "core/OutdoorModelCopies.h"
#include "core/Project.h"
#include "core/Reachability.h"
#include "core/Things.h"
#include "core/Walk.h"

#include "game/FaceEnums.h"
#include "game/events/EventRuntime.h"
#include "game/events/EvtEnums.h"
#include "game/gameplay/CinematicLibrary.h"
#include "game/indoor/IndoorGeometryUtils.h"
#include "game/outdoor/OutdoorGeometryUtils.h"

#include <cgltf/cgltf.h>
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>
#include <cmath>
#include <functional>
#include <memory>
#include <sstream>
#include <map>
#include <numbers>
#include <optional>
#include <regex>
#include <set>

namespace OpenYAMM::Studio
{
namespace
{
std::string joinNumbers(const std::vector<size_t> &numbers, size_t limit = 8)
{
    std::string text;

    for (size_t index = 0; index < numbers.size() && index < limit; ++index)
    {
        text += (index == 0 ? "" : ", ") + std::to_string(numbers[index]);
    }

    if (numbers.size() > limit)
    {
        text += " and " + std::to_string(numbers.size() - limit) + " more";
    }

    return text;
}

struct Bindings
{
    // Event number to the faces and decorations that call it.
    std::map<uint16_t, std::vector<size_t>> faces;
    std::map<uint16_t, std::vector<size_t>> decorations;
};

Bindings collectBindings(const LoadedMap &map)
{
    Bindings bindings;

    if (map.indoor)
    {
        for (size_t index = 0; index < map.indoor->faces.size(); ++index)
        {
            if (map.indoor->faces[index].cogTriggered != 0)
            {
                bindings.faces[map.indoor->faces[index].cogTriggered].push_back(index);
            }
        }

        for (size_t index = 0; index < map.indoor->entities.size(); ++index)
        {
            if (map.indoor->entities[index].scriptEventId() != 0)
            {
                bindings.decorations[map.indoor->entities[index].scriptEventId()].push_back(index);
            }
        }
    }

    if (map.outdoor)
    {
        size_t faceNumber = 0;

        for (const Game::OutdoorBModel &bmodel : map.outdoor->bmodels)
        {
            for (const Game::OutdoorBModelFace &face : bmodel.faces)
            {
                if (face.cogTriggeredNumber != 0)
                {
                    bindings.faces[face.cogTriggeredNumber].push_back(faceNumber);
                }

                ++faceNumber;
            }
        }

        for (size_t index = 0; index < map.outdoor->entities.size(); ++index)
        {
            if (map.outdoor->entities[index].scriptEventId() != 0)
            {
                bindings.decorations[map.outdoor->entities[index].scriptEventId()].push_back(index);
            }
        }
    }

    return bindings;
}
}

MapOverview overviewOf(const LoadedMap &map)
{
    MapOverview overview;

    if (map.indoor)
    {
        overview.sectors = map.indoor->sectors.size();
        overview.faces = map.indoor->faces.size();
        overview.spawns = map.indoor->spawns.size();
        overview.decorations = map.indoor->entities.size();
        overview.lights = map.indoor->lights.size();
    }

    if (map.outdoor)
    {
        overview.bmodels = map.outdoor->bmodels.size();
        overview.spawns = map.outdoor->spawns.size();
        overview.decorations = map.outdoor->entities.size();

        for (const Game::OutdoorBModel &bmodel : map.outdoor->bmodels)
        {
            overview.faces += bmodel.faces.size();
        }
    }

    if (map.state)
    {
        overview.doors = map.state->doors.size();
        overview.actors = map.state->actors.size();
        overview.chests = map.state->chests.size();
    }

    if (map.indoorScene)
    {
        overview.containers = map.indoorScene->itemSources.lootContainers.size();
    }
    else if (map.outdoorScene)
    {
        overview.containers = map.outdoorScene->itemSources.lootContainers.size();
    }

    if (map.events)
    {
        overview.handlers = map.events->eventIds().size();
    }

    const Bindings bindings = collectBindings(map);
    std::set<uint16_t> bound;

    for (const std::pair<const uint16_t, std::vector<size_t>> &entry : bindings.faces)
    {
        bound.insert(entry.first);
    }

    for (const std::pair<const uint16_t, std::vector<size_t>> &entry : bindings.decorations)
    {
        bound.insert(entry.first);
    }

    overview.boundEvents = bound.size();
    return overview;
}

std::vector<AuditFinding> auditWiring(const LoadedMap &map)
{
    std::vector<AuditFinding> findings;

    if (!map.events)
    {
        return findings;
    }

    const Game::ScriptedEventProgram &events = *map.events;
    const Bindings bindings = collectBindings(map);

    // What the map calls must be handled.
    const auto reportUnhandled = [&events, &findings](
                                     const std::map<uint16_t, std::vector<size_t>> &callers, const char *pWhat)
    {
        for (const std::pair<const uint16_t, std::vector<size_t>> &entry : callers)
        {
            // An event registered with a hint but no handler is a house door or a name plate: the engine acts on it.
            if (!events.hasEvent(entry.first) && !events.getHint(entry.first)
                && !events.getContextActionMetadata(entry.first))
            {
                findings.push_back({
                    "event.unhandled",
                    "error",
                    "event " + std::to_string(entry.first) + " is called by " + pWhat + " " + joinNumbers(entry.second)
                        + " but the map's script has no handler for it",
                    "add the handler, or clear the event on those " + std::string(pWhat)});
            }
        }
    };
    reportUnhandled(bindings.faces, "faces");
    reportUnhandled(bindings.decorations, "decorations");

    // A handler nothing can run: not bound, not run on load or leave, not a timer or hook, not a hint, and not
    // named anywhere else in the script (handlers call each other by number).
    std::set<uint16_t> runByEngine;

    for (const std::vector<uint16_t> *pList : {
             &events.onLoadEventIds(), &events.onLeaveEventIds(), &events.canShowTopicEventIds(),
             &events.monsterKilledHookEventIds(), &events.monsterDamageHookEventIds()})
    {
        runByEngine.insert(pList->begin(), pList->end());
    }

    for (const Game::ScriptedEventProgram::TimerTrigger &timer : events.timerTriggers())
    {
        runByEngine.insert(timer.eventId);
    }

    // A destructible runs its events when it is damaged and when it breaks (the scene's `destructibles`).
    if (map.indoorScene)
    {
        for (const Game::IndoorDestructible &destructible : map.indoorScene->destructibles)
        {
            for (const uint16_t eventId : {destructible.destroyedEvent, destructible.damagedEvent})
            {
                if (eventId != 0)
                {
                    runByEngine.insert(eventId);
                }
            }
        }
    }

    // Outdoors too (Kore W-9), and a trigger volume runs its event outputs when the party walks in.
    if (map.outdoorScene)
    {
        for (const Game::OutdoorDestructible &destructible : map.outdoorScene->destructibles)
        {
            for (const uint16_t eventId : {destructible.destroyedEvent, destructible.damagedEvent})
            {
                if (eventId != 0)
                {
                    runByEngine.insert(eventId);
                }
            }
        }

        for (const Game::OutdoorTriggerVolume &volume : map.outdoorScene->triggerVolumes)
        {
            for (const Game::OutdoorTriggerOutput &output : volume.outputs)
            {
                if (output.action == Game::OutdoorTriggerAction::Event && output.eventId != 0)
                {
                    runByEngine.insert(output.eventId);
                }
            }
        }
    }

    // A cinematic's `event` cues run map events as it plays (or at once when it is skipped).
    if (map.cinematicsText)
    {
        std::string cinematicsError;

        if (const std::optional<Game::CinematicLibrary> library =
                Game::parseCinematicLibrary(*map.cinematicsText, cinematicsError))
        {
            for (const Game::CinematicDefinition &cinematic : library->cinematics)
            {
                for (const Game::CinematicCue &cue : cinematic.cues)
                {
                    if (cue.kind == Game::CinematicCueKind::Event && cue.eventId != 0)
                    {
                        runByEngine.insert(cue.eventId);
                    }
                }
            }
        }
    }

    for (const uint16_t eventId : events.eventIds())
    {
        if (bindings.faces.contains(eventId) || bindings.decorations.contains(eventId)
            || runByEngine.contains(eventId))
        {
            continue;
        }

        // Named elsewhere than in its own RegisterEvent line?
        const std::regex mention("\\b" + std::to_string(eventId) + "\\b");
        const size_t mentions = static_cast<size_t>(std::distance(
            std::sregex_iterator(map.scriptText.begin(), map.scriptText.end(), mention), std::sregex_iterator()));
        findings.push_back({
            "event.unbound",
            mentions <= 1 ? "warning" : "info",
            "the handler of event " + std::to_string(eventId)
                + (events.getHint(eventId) ? " (\"" + *events.getHint(eventId) + "\")" : std::string())
                + " is bound to no face or decoration and is not run on load, on leave, by a timer or by a destructible"
                + (mentions <= 1 ? "" : "; its number appears elsewhere in the script, so another handler may run it"),
            "bind it, or remove it if it is a leftover"});
    }

    // The doors the script moves must exist and have something to move.
    if (map.state)
    {
        std::map<uint32_t, const Game::MapDeltaDoor *> doors;

        for (const Game::MapDeltaDoor &door : map.state->doors)
        {
            doors[door.doorId] = &door;
        }

        const std::regex doorCall("SetDoorState\\(\\s*([0-9]+)");
        std::map<uint32_t, size_t> moved;

        for (std::sregex_iterator match(map.scriptText.begin(), map.scriptText.end(), doorCall);
             match != std::sregex_iterator(); ++match)
        {
            ++moved[static_cast<uint32_t>(std::stoul((*match)[1].str()))];
        }

        for (const std::pair<const uint32_t, size_t> &entry : moved)
        {
            const std::map<uint32_t, const Game::MapDeltaDoor *>::const_iterator door = doors.find(entry.first);

            if (door == doors.end())
            {
                findings.push_back({
                    "door.missing",
                    "warning",
                    "the script moves door " + std::to_string(entry.first) + " (" + std::to_string(entry.second)
                        + " calls) but the map has no door with that number",
                    "point the call at an existing door, or add the door"});
            }
            else if (door->second->vertexIds.empty())
            {
                const bool hasFaces = !door->second->faceIds.empty();
                findings.push_back({
                    "door.empty",
                    hasFaces ? "warning" : "error",
                    "the script moves door " + std::to_string(entry.first) + ", which has no vertices: nothing moves"
                        + (hasFaces
                              ? " (its " + std::to_string(door->second->faceIds.size())
                                    + " faces can only shift their textures)"
                              : std::string()),
                    "give the door its geometry, or remove the calls"});
            }
        }

        for (const Game::MapDeltaDoor &door : map.state->doors)
        {
            if (door.doorId != 0 && !moved.contains(door.doorId) && !door.faceIds.empty())
            {
                findings.push_back({
                    "door.unused",
                    "info",
                    "door " + std::to_string(door.doorId) + " is never moved by the map's script",
                    "wire it, or leave it if another script or the engine moves it"});
            }
        }
    }

    return findings;
}

std::vector<AuditFinding> auditCoplanarFaces(
    const LoadedMap &map,
    const std::vector<CoplanarPlace> *pOriginalPlaces,
    bool strict,
    CoplanarSummary &summary,
    const CoplanarNames &names,
    const OutdoorFaceParts &outdoorParts,
    const std::vector<OutdoorModelCopy> &modelCopies,
    const std::filesystem::path &assetRoot)
{
    std::vector<AuditFinding> findings;

    if (map.outdoor)
    {
        const std::vector<Game::OutdoorBModel> &models = map.outdoor->bmodels;
        std::vector<OutdoorCoplanarPair> pairs = findOutdoorCoplanarFaces(models);
        OutdoorShippedMaps shipped;
        summary.pairs = pairs.size();
        summary.asOriginal =
            pOriginalPlaces != nullptr ? markOutdoorPairsAsOriginal(models, pairs, *pOriginalPlaces) : 0;
        summary.asShipped = markOutdoorPairsAsShipped(models, pairs, false, modelCopies, assetRoot, shipped);
        const std::string shippedHint = "As the shipped model: leave it (`drop_overlaps: true` on the structure "
            "drops the smaller face of each such pair).";

        for (const OutdoorCoplanarPair &pair : pairs)
        {
            const bool known = pair.asOriginal || !pair.asShipped.empty();
            findings.push_back({"geometry.coplanar", known ? "info" : strict ? "error" : "warning",
                describeOutdoorCoplanarPair(models, pair, outdoorParts),
                pair.asOriginal ? "As the original: leave it, or do better than the original."
                    : !pair.asShipped.empty() ? shippedHint
                    : "Move one face off the other's plane or cut it where the other lies: two parts that are the "
                      "same, or run through each other along a wall, become one part or meet at the wall."});
        }

        // Back to back (P2 feedback F31): the game draws outdoor faces from both sides.
        std::vector<OutdoorCoplanarPair> backToBack = findOutdoorBackToBackFaces(models);
        markOutdoorPairsAsShipped(models, backToBack, true, modelCopies, assetRoot, shipped);

        for (const OutdoorCoplanarPair &pair : backToBack)
        {
            findings.push_back({"faces.back_to_back", !pair.asShipped.empty() ? "info" : strict ? "error" : "warning",
                describeOutdoorCoplanarPair(models, pair, outdoorParts, true),
                !pair.asShipped.empty() ? shippedHint
                    : "The game draws an outdoor model's faces from both sides: lay one face (hide the other if the "
                      "party must still meet it from behind), or move one off the other's plane. Two solids that "
                      "touch hide theirs: leave those."});
        }

        return findings;
    }

    if (!map.indoor)
    {
        return findings;
    }

    const Game::MapDeltaData *pState = map.state ? &*map.state : nullptr;
    std::vector<CoplanarPair> pairs = findCoplanarFaces(*map.indoor, pState);
    summary.pairs = pairs.size();
    summary.asOriginal =
        pOriginalPlaces != nullptr ? markPairsAsOriginal(*map.indoor, pairs, *pOriginalPlaces) : 0;

    for (const CoplanarPair &pair : pairs)
    {
        findings.push_back({"geometry.coplanar", pair.asOriginal ? "info" : strict ? "error" : "warning",
            describeCoplanarPair(*map.indoor, pState, pair, names),
            pair.asOriginal ? "As the original: leave it, or do better than the original."
                : "Move one face off the other's plane, cut it where the other lies, or let a moving part stop "
                  "short of the faces beside it."});
    }

    return findings;
}

std::vector<AuditFinding> auditEyeSectors(const LoadedMap &map)
{
    std::vector<AuditFinding> findings;

    if (!map.indoor)
    {
        return findings;
    }

    const Game::MapDeltaData *pState = map.state ? &*map.state : nullptr;

    for (const EyeSectorFinding &finding : findEyeOutsideSector(*map.indoor, pState))
    {
        findings.push_back({"geometry.eye_sector", "warning",
            describeEyeSectorFinding(*map.indoor, pState, finding, {}),
            "Put the floor into the sector whose space the eye is in (one sector for the top and the room over it), "
            "or keep the top a party's height under the room above."});
    }

    return findings;
}

// S8d (outdoor code list item 19, XD-01's stash keg): a solid decoration standing in a doorway's way. A portal of
// the map's that one walks through (upright, at least a party high and wide) and a decoration of the table that
// blocks (no MoveThrough or DontDraw, a radius) within its radius and the party's (37) of the straight line through
// the opening's middle, 0 to 128 to either side of it, catch the party one walk in six.
static void auditDoorwayDecorations(const Game::IndoorMapData &indoor, const std::string &decorationTableText,
    const std::set<int> &hanging, std::vector<AuditFinding> &findings)
{
    constexpr double PartyRadius = 37.0;
    constexpr double Reach = 128.0;
    // A doorway: an opening no wider than this (a wider portal divides a hall).
    constexpr double WidestDoorway = 512.0;
    // Each decoration's radius and whether it blocks, by its list id (its row's number less one): not one the party
    // walks through, not one that hangs on a wall or from a ceiling, not the party's start marker.
    std::map<int, std::pair<double, bool>> solids;
    std::istringstream table(decorationTableText);

    for (std::string line; std::getline(table, line);)
    {
        std::vector<std::string> cells;
        std::istringstream row(line);

        for (std::string cell; std::getline(row, cell, '\t');)
        {
            cells.push_back(cell);
        }

        if (cells.size() >= 12 && !cells[0].empty() && std::isdigit(static_cast<unsigned char>(cells[0][0])))
        {
            const double radius = std::atof(cells[4].c_str());
            std::string names = cells[1] + " " + cells[2];
            std::transform(names.begin(), names.end(), names.begin(), [](unsigned char character)
            {
                return static_cast<char>(std::tolower(character));
            });
            const bool blocks = radius > 0.0 && cells[11].find("MoveThrough") == std::string::npos
                && cells[11].find("DontDraw") == std::string::npos && !decorationHangs(cells[2])
                && names.find("party start") == std::string::npos;
            solids[std::atoi(cells[0].c_str()) - 1] = {radius, blocks};
        }
    }

    for (size_t faceIndex = 0; faceIndex < indoor.faces.size() && !solids.empty(); ++faceIndex)
    {
        const Game::IndoorFace &face = indoor.faces[faceIndex];

        if ((!face.isPortal && !Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::IsPortal))
            || face.vertexIndices.size() < 3)
        {
            continue;
        }

        // The opening: its middle, its horizontal normal and the way across it, its width and height.
        std::array<double, 3> middle = {0.0, 0.0, 0.0};
        std::array<double, 3> normal = {0.0, 0.0, 0.0};
        const size_t count = face.vertexIndices.size();
        bool inside = true;

        for (size_t index = 0; index < count; ++index)
        {
            inside = inside && face.vertexIndices[index] < indoor.vertices.size()
                && face.vertexIndices[(index + 1) % count] < indoor.vertices.size();

            if (!inside)
            {
                break;
            }

            const Game::IndoorVertex &a = indoor.vertices[face.vertexIndices[index]];
            const Game::IndoorVertex &b = indoor.vertices[face.vertexIndices[(index + 1) % count]];
            middle = {middle[0] + a.x / static_cast<double>(count), middle[1] + a.y / static_cast<double>(count),
                middle[2] + a.z / static_cast<double>(count)};
            normal[0] += static_cast<double>(a.y - b.y) * (a.z + b.z);
            normal[1] += static_cast<double>(a.z - b.z) * (a.x + b.x);
            normal[2] += static_cast<double>(a.x - b.x) * (a.y + b.y);
        }

        const double horizontal = std::hypot(normal[0], normal[1]);
        const double length = std::hypot(horizontal, normal[2]);

        if (!inside || length <= 0.0 || horizontal < 0.7 * length)
        {
            continue;
        }

        const std::array<double, 2> way = {normal[0] / horizontal, normal[1] / horizontal};
        const std::array<double, 2> across = {-way[1], way[0]};
        double least = 1.0e18;
        double most = -1.0e18;
        double low = 1.0e18;
        double high = -1.0e18;

        for (const uint16_t vertexIndex : face.vertexIndices)
        {
            const Game::IndoorVertex &vertex = indoor.vertices[vertexIndex];
            const double side = (vertex.x - middle[0]) * across[0] + (vertex.y - middle[1]) * across[1];
            least = std::min(least, side);
            most = std::max(most, side);
            low = std::min(low, static_cast<double>(vertex.z));
            high = std::max(high, static_cast<double>(vertex.z));
        }

        if (most - least < 2.0 * PartyRadius || most - least > WidestDoorway || high - low < 128.0)
        {
            continue;
        }

        const double centre = (least + most) * 0.5;

        for (size_t entityIndex = 0; entityIndex < indoor.entities.size(); ++entityIndex)
        {
            const Game::IndoorEntity &entity = indoor.entities[entityIndex];
            const std::map<int, std::pair<double, bool>>::const_iterator solid = solids.find(entity.decorationListId);

            if (solid == solids.end() || !solid->second.second || entity.z < low - 64.0 || entity.z > high - 64.0
                || hanging.contains(static_cast<int>(entityIndex)) || decorationHangs(entity.name)
                || entity.name.find("Party Start") != std::string::npos)
            {
                continue;
            }

            const double radius = solid->second.first;
            const double dx = entity.x - middle[0];
            const double dy = entity.y - middle[1];
            const double out = dx * way[0] + dy * way[1];
            const double off = dx * across[0] + dy * across[1] - centre;

            if (std::fabs(out) > Reach + radius || std::fabs(off) >= radius + PartyRadius)
            {
                continue;
            }

            findings.push_back({"thing.in_doorway", "warning", "decoration " + std::to_string(entityIndex) + " ("
                    + entity.name + ", radius " + std::to_string(static_cast<int>(radius)) + ") at ["
                    + std::to_string(entity.x) + ", " + std::to_string(entity.y) + ", " + std::to_string(entity.z)
                    + "] stands " + std::to_string(static_cast<int>(std::lround(std::fabs(off))))
                    + " from the line through the opening of face " + std::to_string(faceIndex) + " (sectors "
                    + std::to_string(face.roomNumber) + " and " + std::to_string(face.roomBehindNumber) + "), "
                    + std::to_string(static_cast<int>(std::lround(std::fabs(out)))) + " to its side: within its "
                    "radius and the party's (37), so a walk through catches on it",
                "Move it at least " + std::to_string(static_cast<int>(std::ceil(radius + PartyRadius - std::fabs(off))))
                    + " aside, or further than " + std::to_string(static_cast<int>(Reach + radius))
                    + " from the opening."});
        }
    }
}

// P3 2026-11-24 (XD-14's great hall: the party stopped at x 1381 in its west arch and its two side doors, passing
// only by jumping; the route planner found no way in): a doorway the party cannot walk out of. For each portal one
// walks through (upright, at least a party high and wide, at most WidestDoorway) and each of its sides: how far the
// party's middle gets from the portal, straight out along every line across the opening (each 8 apart, the party's
// radius inside its sides), before its body (radius 37) meets a face it cannot step over (not a portal, a door's
// moving leaf, a floor or ceiling or a face let through; standing more than MaximumRise from its foot to its top, its
// top more than MaximumRise over the sill, its foot under the opening's head and a body's height over the sill). An
// error when on no line it gets past the opening's reveal (its two jambs' depth on that side, up to DeepestReveal)
// by its radius, so it cannot turn aside: XD-14's long tables, 64 high and 64 off the wall, across its three doors.
// Moving leaves are left to the door rules; a face over the opening itself or a clicked panel across it (a plug, a
// secret door) is the opening's own closing. `strict` (Xeen's maps) makes it an error, else a warning.
static void auditDoorwayFaces(const Game::IndoorMapData &indoor, const Game::MapDeltaData *pState, bool strict,
    std::vector<AuditFinding> &findings)
{
    constexpr double PartyRadius = 37.0;
    constexpr double WidestDoorway = 512.0;
    // The engine's step up (game/indoor/IndoorMovementController.cpp MaximumRise) and a body's height (its
    // `height`, 160): a face whose foot is higher passes over the party's head.
    constexpr double MaximumRise = 50.0;
    constexpr double BodyHeight = 160.0;
    // A jamb longer than this is a corridor's wall, not a reveal through a wall: the party is in once through.
    constexpr double DeepestReveal = 256.0;
    const std::map<uint32_t, uint32_t> doorOf = pState != nullptr ? doorOfFaces(pState)
        : std::map<uint32_t, uint32_t>();
    std::set<std::pair<int, int>> said;

    // A face's corners, its normal (unnormalised) and its height range; false when it has a corner out of range.
    const auto shapeOf = [&indoor](const Game::IndoorFace &face, std::vector<std::array<double, 3>> &points,
        std::array<double, 3> &normal)
    {
        points.clear();
        normal = {0.0, 0.0, 0.0};

        for (const uint16_t vertexIndex : face.vertexIndices)
        {
            if (vertexIndex >= indoor.vertices.size())
            {
                return false;
            }

            const Game::IndoorVertex &vertex = indoor.vertices[vertexIndex];
            points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
        }

        for (size_t index = 0; index < points.size(); ++index)
        {
            const std::array<double, 3> &a = points[index];
            const std::array<double, 3> &b = points[(index + 1) % points.size()];
            normal[0] += (a[1] - b[1]) * (a[2] + b[2]);
            normal[1] += (a[2] - b[2]) * (a[0] + b[0]);
            normal[2] += (a[0] - b[0]) * (a[1] + b[1]);
        }

        return points.size() >= 3;
    };
    std::vector<std::array<double, 3>> points;
    std::array<double, 3> normal = {};

    for (size_t faceIndex = 0; faceIndex < indoor.faces.size(); ++faceIndex)
    {
        const Game::IndoorFace &face = indoor.faces[faceIndex];

        if ((!face.isPortal && !Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::IsPortal))
            || !shapeOf(face, points, normal))
        {
            continue;
        }

        const double horizontal = std::hypot(normal[0], normal[1]);

        if (horizontal <= 0.0 || horizontal < 0.7 * std::hypot(horizontal, normal[2]))
        {
            continue;
        }

        std::array<double, 2> middle = {0.0, 0.0};

        for (const std::array<double, 3> &point : points)
        {
            middle = {middle[0] + point[0] / double(points.size()), middle[1] + point[1] / double(points.size())};
        }

        const std::array<double, 2> way = {normal[0] / horizontal, normal[1] / horizontal};
        const std::array<double, 2> across = {-way[1], way[0]};
        const auto planOf = [&](const std::array<double, 3> &point)
        {
            return std::array<double, 2>{(point[0] - middle[0]) * way[0] + (point[1] - middle[1]) * way[1],
                (point[0] - middle[0]) * across[0] + (point[1] - middle[1]) * across[1]};
        };
        double least = 1.0e18;
        double most = -1.0e18;
        double low = 1.0e18;
        double high = -1.0e18;

        for (const std::array<double, 3> &point : points)
        {
            least = std::min(least, planOf(point)[1]);
            most = std::max(most, planOf(point)[1]);
            low = std::min(low, point[2]);
            high = std::max(high, point[2]);
        }

        if (most - least < 2.0 * PartyRadius || most - least > WidestDoorway || high - low < 128.0)
        {
            continue;
        }

        // The faces a body cannot step over, as footprints (their corners across the opening's plan).
        std::vector<std::pair<size_t, std::vector<std::array<double, 2>>>> solids;
        // The jambs: upright faces facing across along the opening's sides; how far they reach out each way, on
        // its one side and its other (a reveal through a wall has both; a corridor's end wall beside an opening at
        // its corner is no reveal).
        std::array<std::array<double, 2>, 2> jambs = {};
        std::vector<std::array<double, 3>> otherPoints;
        std::array<double, 3> otherNormal = {};

        for (size_t otherIndex = 0; otherIndex < indoor.faces.size(); ++otherIndex)
        {
            const Game::IndoorFace &other = indoor.faces[otherIndex];

            if (other.isPortal || Game::hasFaceAttribute(other.attributes, Game::FaceAttribute::IsPortal)
                || Game::hasFaceAttribute(other.attributes, Game::FaceAttribute::Untouchable)
                || doorOf.contains(static_cast<uint32_t>(otherIndex)) || !shapeOf(other, otherPoints, otherNormal))
            {
                continue;
            }

            const double length = std::hypot(otherNormal[0], otherNormal[1], otherNormal[2]);
            double bottom = 1.0e18;
            double top = -1.0e18;

            for (const std::array<double, 3> &point : otherPoints)
            {
                bottom = std::min(bottom, point[2]);
                top = std::max(top, point[2]);
            }

            if (length <= 0.0 || std::fabs(otherNormal[2]) >= 0.7 * length || top - bottom <= MaximumRise
                || top <= low + MaximumRise || bottom >= std::min(high, low + BodyHeight))
            {
                continue;
            }

            std::vector<std::array<double, 2>> plan;
            double nearestOut = 1.0e18;
            double farthestOut = -1.0e18;
            double leastAcross = 1.0e18;
            double mostAcross = -1.0e18;

            for (const std::array<double, 3> &point : otherPoints)
            {
                plan.push_back(planOf(point));
                nearestOut = std::min(nearestOut, plan.back()[0]);
                farthestOut = std::max(farthestOut, plan.back()[0]);
                leastAcross = std::min(leastAcross, plan.back()[1]);
                mostAcross = std::max(mostAcross, plan.back()[1]);
            }

            const double facingAcross = std::fabs(otherNormal[0] * across[0] + otherNormal[1] * across[1]) / length;
            const double facingWay = std::fabs(otherNormal[0] * way[0] + otherNormal[1] * way[1]) / length;

            if (facingAcross > 0.9 && mostAcross - leastAcross < 4.0
                && (std::fabs(leastAcross - least) < 4.0 || std::fabs(mostAcross - most) < 4.0))
            {
                // A jamb: from the portal's plane out to one side (a corridor's wall is none).
                const size_t edge = std::fabs(leastAcross - least) < 4.0 ? 0 : 1;

                if (nearestOut > -4.0 && nearestOut < 4.0 && farthestOut <= DeepestReveal)
                {
                    jambs[0][edge] = std::max(jambs[0][edge], farthestOut);
                }

                if (farthestOut > -4.0 && farthestOut < 4.0 && -nearestOut <= DeepestReveal)
                {
                    jambs[1][edge] = std::max(jambs[1][edge], -nearestOut);
                }
            }

            // A face laid over the opening itself (a plug of masonry, a cabinet's back: seen, not an invisible
            // wall), or a clicked panel square to the way across the opening's whole width (a secret door its
            // event opens), is the opening's own closing, not something in its way. A drawn face as high as the
            // opening is a wall one sees (a shallow cupboard's back: XD-04's), not an invisible one: the rule is
            // about what stands lower (a table, a chest, a ledge) or is not drawn.
            if ((facingWay > 0.9 && ((nearestOut > -2.0 && farthestOut < 2.0)
                    || (Game::hasFaceAttribute(other.attributes, Game::FaceAttribute::Clickable)
                        && leastAcross <= least + 1.0 && mostAcross >= most - 1.0)))
                || (top >= high - 32.0 && !Game::hasFaceAttribute(other.attributes, Game::FaceAttribute::Invisible)))
            {
                continue;
            }

            solids.push_back({otherIndex, std::move(plan)});
        }

        for (const int side : {0, 1})
        {
            const double sign = side == 0 ? 1.0 : -1.0;
            const double needed = std::min(jambs[side][0], jambs[side][1]) + PartyRadius;
            double best = -1.0e18;
            size_t stopper = 0;

            for (double line = least + PartyRadius; line <= most - PartyRadius + 1.0e-6 && best < needed; line += 8.0)
            {
                // The nearest place out along this line where a solid's footprint comes within the radius.
                double reach = 1.0e18;
                size_t first = 0;

                for (const auto &[otherIndex, plan] : solids)
                {
                    for (size_t index = 0; index < plan.size(); ++index)
                    {
                        std::array<double, 2> a = {plan[index][0] * sign, plan[index][1] - line};
                        std::array<double, 2> b = {plan[(index + 1) % plan.size()][0] * sign,
                            plan[(index + 1) % plan.size()][1] - line};

                        // The edge clipped to the body's width round the line and to the side's half.
                        const double band = PartyRadius - 0.5;
                        bool kept = true;

                        for (const double edge : {-band, band})
                        {
                            const bool aOut = edge < 0.0 ? a[1] < edge : a[1] > edge;
                            const bool bOut = edge < 0.0 ? b[1] < edge : b[1] > edge;

                            if (aOut && bOut)
                            {
                                kept = false;
                                break;
                            }

                            if (aOut != bOut)
                            {
                                const double share = (edge - a[1]) / (b[1] - a[1]);
                                const std::array<double, 2> cut = {a[0] + (b[0] - a[0]) * share, edge};
                                (aOut ? a : b) = cut;
                            }
                        }

                        if (!kept || (a[0] < 0.0 && b[0] < 0.0))
                        {
                            continue;
                        }

                        if (a[0] < 0.0 || b[0] < 0.0)
                        {
                            const double share = (0.0 - a[0]) / (b[0] - a[0]);
                            const std::array<double, 2> cut = {0.0, a[1] + (b[1] - a[1]) * share};
                            (a[0] < 0.0 ? a : b) = cut;
                        }

                        const double near = std::min(a[0], b[0]);

                        if (near < reach)
                        {
                            reach = near;
                            first = otherIndex;
                        }
                    }
                }

                if (reach - PartyRadius > best)
                {
                    best = reach - PartyRadius;
                    stopper = first;
                }
            }

            if (best >= needed || best > 1.0e17 || !said.insert({int(faceIndex), side}).second)
            {
                continue;
            }

            const Game::IndoorFace &other = indoor.faces[stopper];
            int otherLow = 1 << 30;
            int otherHigh = -(1 << 30);

            for (const uint16_t vertexIndex : other.vertexIndices)
            {
                otherLow = std::min(otherLow, static_cast<int>(indoor.vertices[vertexIndex].z));
                otherHigh = std::max(otherHigh, static_cast<int>(indoor.vertices[vertexIndex].z));
            }

            const int into = side == 0 ? face.roomNumber : face.roomBehindNumber;
            findings.push_back({"face.in_doorway", strict ? "error" : "warning", "the opening of face "
                    + std::to_string(faceIndex)
                    + " (sectors " + std::to_string(face.roomNumber) + " and " + std::to_string(face.roomBehindNumber)
                    + ", " + std::to_string(int(most - least)) + " wide, its middle at ["
                    + std::to_string(int(std::lround(middle[0]))) + ", " + std::to_string(int(std::lround(middle[1])))
                    + ", " + std::to_string(int(std::lround(low)))  + "]): walking out of it on the side of sector "
                    + std::to_string(into) + " the party's middle gets " + std::to_string(int(std::floor(best)))
                    + " from it at most, short of the " + std::to_string(int(std::ceil(needed)))
                    + " that clear its jambs: face " + std::to_string(stopper) + " (" + other.textureName + ", "
                    + std::to_string(otherLow) + " to " + std::to_string(otherHigh) + ") stands across the way, "
                    "too high to step over (" + std::to_string(int(MaximumRise)) + "): an invisible wall, only a "
                    "jump passes",
                "Move what stands there (a table, a platform, a pillar) clear of the opening, at least the party's "
                "width (74) past its jambs, or make it low enough to step on."});
        }
    }
}

std::vector<AuditFinding> auditLooks(
    const LoadedMap &map, const std::string &decorationTableText, const std::set<int> &hanging)
{
    std::vector<AuditFinding> findings;

    if (!map.indoor)
    {
        return findings;
    }

    const Game::IndoorMapData &indoor = *map.indoor;
    // Squashed pictures, by texture: how many faces and the worst.
    struct Squashed
    {
        size_t faces = 0;
        double ratio = 0.0;
        uint32_t face = 0;
        std::array<double, 2> rates = {};
    };
    std::map<std::string, Squashed> squashed;
    RayScene floors;

    for (size_t faceIndex = 0; faceIndex < indoor.faces.size(); ++faceIndex)
    {
        const Game::IndoorFace &face = indoor.faces[faceIndex];

        if (face.isPortal || Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::IsPortal)
            || face.vertexIndices.size() < 3)
        {
            continue;
        }

        std::vector<std::array<double, 3>> points;
        std::vector<std::array<double, 2>> texels;

        for (size_t corner = 0; corner < face.vertexIndices.size(); ++corner)
        {
            const Game::IndoorVertex &vertex = indoor.vertices[face.vertexIndices[corner]];
            points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});

            if (corner < face.textureUs.size() && corner < face.textureVs.size())
            {
                texels.push_back({double(face.textureUs[corner]) + face.textureDeltaU,
                    double(face.textureVs[corner]) + face.textureDeltaV});
            }
        }

        floors.addFace(points, {0.0, 0.0, 0.0}, static_cast<int32_t>(faceIndex), face.textureName);

        if (Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Invisible))
        {
            continue;
        }

        const std::optional<std::array<double, 2>> rates = texelRates(points, texels);

        if (!rates)
        {
            continue;
        }

        const double ratio = std::max((*rates)[0], (*rates)[1]) / std::min((*rates)[0], (*rates)[1]);

        if (ratio > 1.6)
        {
            Squashed &entry = squashed[face.textureName];
            ++entry.faces;

            if (ratio > entry.ratio)
            {
                entry = {entry.faces, ratio, static_cast<uint32_t>(faceIndex), *rates};
            }
        }
    }

    const auto rounded = [](double value)
    {
        std::ostringstream text;
        text << std::round(value * 100.0) / 100.0;
        return text.str();
    };

    // (Information: the shipped maps have none, and the studio's own tunnels and gullies lay theirs a third of their
    // size down the face, which a rebuild cannot say otherwise yet; the build warns of each.)
    for (const std::pair<const std::string, Squashed> &entry : squashed)
    {
        findings.push_back({"texture.squashed", "info", entry.first + " is squashed on "
                + std::to_string(entry.second.faces) + " face(s); the worst, face "
                + std::to_string(entry.second.face) + ", lays " + rounded(entry.second.rates[0])
                + " texels a unit across against " + rounded(entry.second.rates[1]) + " down",
            "Lay the picture on a face of its shape, at its own size, or choose a texture made for the face."});
    }

    // Decorations in the air: hints by the table's row number.
    std::map<int, std::string> hints;
    std::istringstream table(decorationTableText);

    for (std::string line; std::getline(table, line);)
    {
        std::vector<std::string> cells;
        std::istringstream row(line);

        for (std::string cell; std::getline(row, cell, '\t');)
        {
            cells.push_back(cell);
        }

        if (cells.size() >= 3 && !cells[0].empty() && std::isdigit(static_cast<unsigned char>(cells[0][0])))
        {
            // (A decoration's list id is its row's number less one.)
            hints[std::atoi(cells[0].c_str()) - 1] = cells[2];
        }
    }

    floors.build();

    for (size_t entityIndex = 0; entityIndex < indoor.entities.size() && !hints.empty(); ++entityIndex)
    {
        const Game::IndoorEntity &entity = indoor.entities[entityIndex];
        const std::map<int, std::string>::const_iterator hint = hints.find(entity.decorationListId);

        if (hint == hints.end() || decorationHangs(hint->second) || decorationHangs(entity.name)
            || hanging.contains(static_cast<int>(entityIndex)))
        {
            continue;
        }

        double under = -1.0e9;

        for (const std::pair<double, int32_t> &height : floors.heightsAt(entity.x, entity.y))
        {
            if (height.first <= entity.z + 4.0)
            {
                under = std::max(under, height.first);
            }
        }

        if (under > -1.0e8 && entity.z - under > 16.0)
        {
            findings.push_back({"thing.floating", "warning", "decoration " + std::to_string(entityIndex) + " ("
                    + entity.name + ", " + hint->second + ") at [" + std::to_string(entity.x) + ", "
                    + std::to_string(entity.y) + ", " + std::to_string(entity.z) + "] stands "
                    + std::to_string(static_cast<int>(std::lround(entity.z - under)))
                    + " over the highest floor or top under it",
                "Stand it on what is to hold it, or on the floor."});
        }
    }

    auditDoorwayDecorations(indoor, decorationTableText, hanging, findings);
    // An error on the maps built to Xeen's rules (decision D-7.2, as the dressing rules); a warning on the shipped
    // maps, whose steep cave floors and secret ways it cannot tell from a table (MM6-MM8: 32 on 120 maps).
    auditDoorwayFaces(indoor, map.state ? &*map.state : nullptr, map.world == "xeen", findings);
    return findings;
}

namespace
{
// An upright face seen from above: its two ends, its height range, the sectors on each side (outdoors: the model).
struct UprightFace
{
    size_t face = 0;
    std::array<double, 2> from = {};
    std::array<double, 2> to = {};
    double low = 0.0;
    double high = 0.0;
    int room = -1;
    int roomBehind = -1;

    double width() const
    {
        return std::hypot(to[0] - from[0], to[1] - from[1]);
    }

    std::array<double, 2> middle() const
    {
        return {(from[0] + to[0]) * 0.5, (from[1] + to[1]) * 0.5};
    }
};

// A polygon whose normal lies within about 45 degrees of level, seen from above: its ends (the vertices furthest along
// it each way) and its height range. Nothing for a polygon that is not upright.
std::optional<UprightFace> uprightPolygon(const std::vector<std::array<double, 3>> &points)
{
    const size_t count = points.size();

    if (count < 3)
    {
        return std::nullopt;
    }

    std::array<double, 3> normal = {0.0, 0.0, 0.0};

    for (size_t index = 0; index < count; ++index)
    {
        const std::array<double, 3> &a = points[index];
        const std::array<double, 3> &b = points[(index + 1) % count];
        normal[0] += (a[1] - b[1]) * (a[2] + b[2]);
        normal[1] += (a[2] - b[2]) * (a[0] + b[0]);
        normal[2] += (a[0] - b[0]) * (a[1] + b[1]);
    }

    const double horizontal = std::hypot(normal[0], normal[1]);

    if (horizontal <= 0.0 || horizontal < 0.7 * std::hypot(horizontal, normal[2]))
    {
        return std::nullopt;
    }

    // Along the face: the normal turned a quarter; its ends are the vertices furthest along each way.
    const std::array<double, 2> along = {-normal[1] / horizontal, normal[0] / horizontal};
    UprightFace upright;
    double least = 1.0e18;
    double most = -1.0e18;
    upright.low = 1.0e18;
    upright.high = -1.0e18;

    for (const std::array<double, 3> &point : points)
    {
        const double side = point[0] * along[0] + point[1] * along[1];

        if (side < least)
        {
            least = side;
            upright.from = {point[0], point[1]};
        }

        if (side > most)
        {
            most = side;
            upright.to = {point[0], point[1]};
        }

        upright.low = std::min(upright.low, point[2]);
        upright.high = std::max(upright.high, point[2]);
    }

    return upright;
}

std::optional<UprightFace> uprightFace(const Game::IndoorMapData &indoor, size_t faceIndex)
{
    const Game::IndoorFace &face = indoor.faces[faceIndex];
    std::vector<std::array<double, 3>> points;

    for (const uint16_t vertexIndex : face.vertexIndices)
    {
        if (vertexIndex >= indoor.vertices.size())
        {
            return std::nullopt;
        }

        const Game::IndoorVertex &vertex = indoor.vertices[vertexIndex];
        points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
    }

    std::optional<UprightFace> upright = uprightPolygon(points);

    if (upright)
    {
        upright->face = faceIndex;
        upright->room = face.roomNumber;
        upright->roomBehind = face.roomBehindNumber;
    }

    return upright;
}

// From a point to the segment between two points, seen from above; `along` gets how far past either end the point's
// foot lies (0 when it is between them).
double distanceToSegment(
    const std::array<double, 2> &point, const std::array<double, 2> &from, const std::array<double, 2> &to,
    double *pBeyond = nullptr)
{
    const double dx = to[0] - from[0];
    const double dy = to[1] - from[1];
    const double length = std::hypot(dx, dy);

    if (length <= 0.0)
    {
        if (pBeyond != nullptr)
        {
            *pBeyond = 0.0;
        }

        return std::hypot(point[0] - from[0], point[1] - from[1]);
    }

    const double t = ((point[0] - from[0]) * dx + (point[1] - from[1]) * dy) / length;

    if (pBeyond != nullptr)
    {
        *pBeyond = t < 0.0 ? -t : (t > length ? t - length : 0.0);
    }

    const double clamped = std::clamp(t, 0.0, length);
    return std::hypot(point[0] - (from[0] + dx / length * clamped), point[1] - (from[1] + dy / length * clamped));
}

std::string roundedUnits(double value)
{
    return std::to_string(static_cast<long>(std::lround(value)));
}

// docs/xeen/formats/DRESSING.md, "Measurements" (Warlord's Fortress and Castle Harmondale); decision D-7.1.
namespace Dressing
{
constexpr double WallReach = 240.0;
constexpr double StoreroomWallReach = 320.0;
constexpr double DoorClearance = 192.0;
constexpr double SideMargin = 64.0;
constexpr double DoorwayFrontClearance = 320.0;
constexpr double DoorwayBesideClearance = 192.0;
constexpr double WalkingLineMargin = 64.0;
constexpr double WalkingLineRadius = 24.0;
constexpr double FreeGap = 128.0;
constexpr double OnFloor = 24.0;
constexpr double ClumpDistance = 200.0;
constexpr size_t ClumpSize = 3;
constexpr size_t StoreroomContainers = 8;
constexpr double PartyRadius = 37.0;
constexpr double WidestDoorway = 512.0;
// Outdoors: a container this near a model's wall stands "by a house" and keeps to its wall; the walking line runs
// between two house doors this near each other with nothing built between them.
constexpr double ByAHouse = 512.0;
constexpr double DoorLineReach = 2048.0;
// A road is drawn along the line through its cells' middles: a prop's body keeps this far from that line.
constexpr double RoadMiddle = 64.0;
// Indoors, any blocking floor decoration in a doorway's span (tools/xeen/check_doorway_clear.py): an opening this wide
// and high is a way for the party, a prop within a step of its foot stands at it, and a sector with one opening and
// less floor than this is a niche (about 316 square: a hearth's or a forge's alcove holding its fire).
constexpr double DoorwayWay = 96.0;
constexpr double DoorwayHigh = 160.0;
constexpr double DoorwayStep = 56.0;
constexpr double NicheArea = 100000.0;
}

// A decoration row as the dressing rules read it: radius, whether it blocks, whether its hint or name makes it a
// container or a set piece.
struct DressingKind
{
    double radius = 0.0;
    // Its height (the prop overlap check: a sprite's body).
    double height = 0.0;
    bool blocks = false;
    bool container = false;
    bool setPiece = false;
    // Drawn in the game: not DontDraw, no unseen row (hint "null" or "pending": the party start, sounds, glows).
    bool drawn = true;
    std::string hint;
    // The row's internal name.
    std::string name;
};

// The rows by number and by internal name (lower case; the first row of a name), as the game resolves a placed
// decoration: by its name, else by its number.
struct DressingKinds
{
    std::map<int, DressingKind> byId;
    std::map<std::string, int> idByName;

    bool empty() const
    {
        return byId.empty();
    }
};

std::string trimmedLower(const std::string &text)
{
    const size_t begin = text.find_first_not_of(" \t\r");
    const size_t end = text.find_last_not_of(" \t\r");
    std::string lowered = begin == std::string::npos ? std::string() : text.substr(begin, end - begin + 1);
    std::transform(lowered.begin(), lowered.end(), lowered.begin(), [](unsigned char character)
    {
        return static_cast<char>(std::tolower(character));
    });
    return lowered;
}

DressingKinds readDressingKinds(const std::string &decorationTableText)
{
    DressingKinds kinds;
    std::istringstream table(decorationTableText);
    // MM6's bigbarel and bag01, MM7's barrels and casks; firewood and log piles (MM7's woodpiles, hint "wood") too.
    static const std::regex containerWords(
        "barrel|barel|cask|keg|sack|\\bbag|crate|\\bbox|bucket|firewood|woodpile|log pile");
    // A standing torch (flamb00, "flambeaux") is a set piece as a brazier is: it flanks a walk by design.
    static const std::regex setPieceWords("\\btree|statue|pillar|column|altar|hearth|fire(?!wood)|brazier|flambeaux"
        "|cauldron|\\bvat|fountain|pedestal|shrine|obelisk|\\bstall|\\brock|boulder");

    for (std::string line; std::getline(table, line);)
    {
        std::vector<std::string> cells;
        std::istringstream row(line);

        for (std::string cell; std::getline(row, cell, '\t');)
        {
            cells.push_back(cell);
        }

        if (cells.size() < 12 || cells[0].empty() || !std::isdigit(static_cast<unsigned char>(cells[0][0])))
        {
            continue;
        }

        std::string names = cells[1] + " " + cells[2];
        std::transform(names.begin(), names.end(), names.begin(), [](unsigned char character)
        {
            return static_cast<char>(std::tolower(character));
        });
        DressingKind kind;
        kind.radius = std::atof(cells[4].c_str());
        kind.height = std::atof(cells[5].c_str());
        kind.hint = cells[2];
        kind.name = cells[1];
        kind.blocks = kind.radius > 0.0 && cells[11].find("MoveThrough") == std::string::npos
            && cells[11].find("DontDraw") == std::string::npos && !decorationHangs(cells[2])
            && names.find("party start") == std::string::npos;
        kind.drawn = cells[11].find("DontDraw") == std::string::npos && trimmedLower(cells[2]) != "null"
            && trimmedLower(cells[2]) != "pending" && !trimmedLower(cells[1]).empty();
        kind.setPiece = std::regex_search(names, setPieceWords);
        kind.container = !kind.setPiece
            && (std::regex_search(names, containerWords) || trimmedLower(cells[2]) == "wood");
        const int id = std::atoi(cells[0].c_str()) - 1;
        kinds.byId[id] = kind;
        kinds.idByName.emplace(trimmedLower(cells[1]), id);
    }

    return kinds;
}

// The row of a placed decoration that is a prop: a blocking row, not hanging, no marker (the party's start, sounds and
// other unseen rows: hint "null" or "pending", no name). Null for anything else.
const DressingKind *propKindOf(
    const DressingKinds &kinds, int decorationListId, const std::string &name, bool hangs)
{
    const std::map<std::string, int>::const_iterator named = kinds.idByName.find(trimmedLower(name));
    const std::map<int, DressingKind>::const_iterator kind =
        kinds.byId.find(named != kinds.idByName.end() ? named->second : decorationListId);

    if (kind == kinds.byId.end() || !kind->second.blocks || hangs || decorationHangs(name) || name.empty()
        || name.find("Party Start") == 0 || kind->second.hint == "null" || kind->second.hint == "pending")
    {
        return nullptr;
    }

    return &kind->second;
}

enum class PropClass
{
    Container,
    SetPiece,
    Other,
};

// A blocking decoration with its sector (outdoors none), class and whether it stands on the floor.
struct DressingProp
{
    size_t entity = 0;
    std::string name;
    std::array<double, 2> at = {};
    double z = 0.0;
    int room = -1;
    const DressingKind *pKind = nullptr;
    PropClass propClass = PropClass::Other;
    bool onFloor = true;
};

// A clicked or event-bound decoration is a set piece, whatever it is.
PropClass propClassOf(const DressingKind &kind, bool hasEvent, bool onFloor)
{
    if (hasEvent || kind.setPiece)
    {
        return PropClass::SetPiece;
    }

    return kind.container && onFloor ? PropClass::Container : PropClass::Other;
}

std::string describeProp(const DressingProp &prop)
{
    return "decoration " + std::to_string(prop.entity) + " (" + prop.name + ", " + prop.pKind->hint + ", radius "
        + roundedUnits(prop.pKind->radius) + ") at [" + roundedUnits(prop.at[0]) + ", " + roundedUnits(prop.at[1])
        + ", " + roundedUnits(prop.z) + "]";
}

bool spansHeight(const UprightFace &face, double z)
{
    return z >= face.low - 64.0 && z <= face.high - 64.0;
}

// The nearest wall that spans a prop's height (1e18 when none does).
double nearestWall(const DressingProp &prop, const std::vector<UprightFace> &walls)
{
    double nearest = 1.0e18;

    for (const UprightFace &wall : walls)
    {
        if (spansHeight(wall, prop.z))
        {
            nearest = std::min(nearest, distanceToSegment(prop.at, wall.from, wall.to));
        }
    }

    return nearest;
}

// Groups of three or more containers each within 200 of another, as entity numbers.
std::vector<std::vector<size_t>> containerClumps(const std::vector<const DressingProp *> &members)
{
    std::vector<std::vector<size_t>> clumps;
    std::vector<int> group(members.size(), -1);

    for (size_t first = 0; first < members.size(); ++first)
    {
        if (group[first] >= 0)
        {
            continue;
        }

        group[first] = static_cast<int>(first);
        std::vector<size_t> open = {first};

        while (!open.empty())
        {
            const size_t current = open.back();
            open.pop_back();

            for (size_t other = 0; other < members.size(); ++other)
            {
                if (group[other] < 0
                    && std::hypot(members[other]->at[0] - members[current]->at[0],
                           members[other]->at[1] - members[current]->at[1]) <= Dressing::ClumpDistance)
                {
                    group[other] = static_cast<int>(first);
                    open.push_back(other);
                }
            }
        }

        std::vector<size_t> clump;

        for (size_t index = 0; index < members.size(); ++index)
        {
            if (group[index] == static_cast<int>(first))
            {
                clump.push_back(members[index]->entity);
            }
        }

        if (clump.size() >= Dressing::ClumpSize)
        {
            clumps.push_back(clump);
        }
    }

    return clumps;
}

std::string entityList(const std::vector<size_t> &entities)
{
    std::string list;

    for (const size_t entity : entities)
    {
        list += (list.empty() ? "" : ", ") + std::to_string(entity);
    }

    return list;
}

// An opening one walks through: doorways and doors side by side (parallel, in line, at most 64 apart) are one, from
// the outer end of the first to the outer end of the last.
struct Opening
{
    std::array<double, 2> from = {};
    std::array<double, 2> to = {};
    double low = 0.0;
    double high = 0.0;
    std::vector<size_t> faces;

    std::array<double, 2> middle() const
    {
        return {(from[0] + to[0]) * 0.5, (from[1] + to[1]) * 0.5};
    }

    double width() const
    {
        return std::hypot(to[0] - from[0], to[1] - from[1]);
    }
};

bool sideBySide(const UprightFace &first, const UprightFace &second)
{
    const double firstWidth = first.width();
    const double secondWidth = second.width();

    if (firstWidth <= 0.0 || secondWidth <= 0.0)
    {
        return false;
    }

    const std::array<double, 2> along = {
        (first.to[0] - first.from[0]) / firstWidth, (first.to[1] - first.from[1]) / firstWidth};
    const double parallel = std::abs(along[0] * (second.to[0] - second.from[0]) / secondWidth
        + along[1] * (second.to[1] - second.from[1]) / secondWidth);
    const std::array<double, 2> middle = second.middle();
    const double offset = std::abs((middle[0] - first.from[0]) * along[1] - (middle[1] - first.from[1]) * along[0]);
    const double gap = std::min({distanceToSegment(second.from, first.from, first.to),
        distanceToSegment(second.to, first.from, first.to), distanceToSegment(first.from, second.from, second.to),
        distanceToSegment(first.to, second.from, second.to)});
    return parallel >= 0.9 && offset <= Dressing::SideMargin && gap <= Dressing::SideMargin;
}

std::vector<Opening> mergedOpenings(const std::vector<const UprightFace *> &faces)
{
    std::vector<size_t> group(faces.size());

    for (size_t index = 0; index < faces.size(); ++index)
    {
        group[index] = index;
    }

    const auto root = [&group](size_t index)
    {
        while (group[index] != index)
        {
            index = group[index];
        }

        return index;
    };

    for (size_t first = 0; first < faces.size(); ++first)
    {
        for (size_t second = first + 1; second < faces.size(); ++second)
        {
            if (sideBySide(*faces[first], *faces[second]))
            {
                group[root(second)] = root(first);
            }
        }
    }

    std::map<size_t, std::vector<const UprightFace *>> merged;

    for (size_t index = 0; index < faces.size(); ++index)
    {
        merged[root(index)].push_back(faces[index]);
    }

    std::vector<Opening> openings;

    for (const std::pair<const size_t, std::vector<const UprightFace *>> &members : merged)
    {
        // The ends: the two points furthest apart along the first face.
        const UprightFace &first = *members.second.front();
        const double width = std::max(first.width(), 1.0);
        const std::array<double, 2> along = {(first.to[0] - first.from[0]) / width,
            (first.to[1] - first.from[1]) / width};
        Opening opening;
        opening.low = 1.0e18;
        opening.high = -1.0e18;
        double least = 1.0e18;
        double most = -1.0e18;

        for (const UprightFace *pFace : members.second)
        {
            for (const std::array<double, 2> &end : {pFace->from, pFace->to})
            {
                const double position = end[0] * along[0] + end[1] * along[1];

                if (position < least)
                {
                    least = position;
                    opening.from = end;
                }

                if (position > most)
                {
                    most = position;
                    opening.to = end;
                }
            }

            opening.low = std::min(opening.low, pFace->low);
            opening.high = std::max(opening.high, pFace->high);
            opening.faces.push_back(pFace->face);
        }

        openings.push_back(opening);
    }

    return openings;
}

// Free room on one side of a prop: along `direction` from its centre to the first wall that spans its height or the
// first other blocking floor prop of its room, less both radii (4096 when nothing is met).
double freeRoomBeside(const DressingProp &prop, const std::array<double, 2> &direction,
    const std::vector<UprightFace> &walls, const std::vector<DressingProp> &props)
{
    double free = 4096.0;

    for (const UprightFace &wall : walls)
    {
        if (!spansHeight(wall, prop.z))
        {
            continue;
        }

        // The ray against the wall's segment, seen from above.
        const double ex = wall.to[0] - wall.from[0];
        const double ey = wall.to[1] - wall.from[1];
        const double denominator = direction[0] * ey - direction[1] * ex;

        if (std::abs(denominator) < 1.0e-9)
        {
            continue;
        }

        const double wx = wall.from[0] - prop.at[0];
        const double wy = wall.from[1] - prop.at[1];
        const double t = (wx * ey - wy * ex) / denominator;
        const double s = (wx * direction[1] - wy * direction[0]) / denominator;

        if (t >= 0.0 && s >= 0.0 && s <= 1.0)
        {
            free = std::min(free, t - prop.pKind->radius);
        }
    }

    for (const DressingProp &other : props)
    {
        if (&other == &prop || other.room != prop.room || !other.onFloor)
        {
            continue;
        }

        const double ox = other.at[0] - prop.at[0];
        const double oy = other.at[1] - prop.at[1];
        const double ahead = ox * direction[0] + oy * direction[1];
        const double across = std::abs(ox * direction[1] - oy * direction[0]);

        if (ahead > 0.0 && across < other.pKind->radius)
        {
            free = std::min(free, ahead - std::sqrt(other.pKind->radius * other.pKind->radius - across * across)
                - prop.pKind->radius);
        }
    }

    return std::max(free, 0.0);
}

// One prop against one walking line from `from` to `to` (`where` names it, " the walking line between ..."): within
// its radius and 64 of the line, an error (a set piece: a warning) unless `onLine` says one was given; near the line
// and leaving under 128 free on both sides across it, an error unless `narrowed` says one was given.
void checkWalkingLine(const DressingProp &prop, const std::array<double, 2> &from, const std::array<double, 2> &to,
    const std::string &where, const std::vector<UprightFace> &walls, const std::vector<DressingProp> &props,
    bool &onLine, bool &narrowed, std::vector<AuditFinding> &findings)
{
    const bool setPiece = prop.propClass == PropClass::SetPiece;
    const double clearance = prop.pKind->radius + Dressing::WalkingLineMargin;
    const double distance = distanceToSegment(prop.at, from, to);

    if (!onLine && distance < clearance)
    {
        findings.push_back({"dressing.walking_line", setPiece ? "warning" : "error", describeProp(prop)
                + " stands " + roundedUnits(distance) + " from" + where + ": a prop keeps its radius and "
                + roundedUnits(Dressing::WalkingLineMargin) + " clear of it"
                + (setPiece ? " (a set piece: fix it or keep it under \"Dressing exceptions\")" : ""),
            "Move it at least " + roundedUnits(std::ceil(clearance - distance)) + " aside, towards a wall."});
        onLine = true;
    }

    const double length = std::hypot(to[0] - from[0], to[1] - from[1]);

    if (!narrowed && length > 0.0 && distance < prop.pKind->radius + Dressing::FreeGap)
    {
        const std::array<double, 2> across = {-(to[1] - from[1]) / length, (to[0] - from[0]) / length};
        const double left = freeRoomBeside(prop, across, walls, props);
        const double right = freeRoomBeside(prop, {-across[0], -across[1]}, walls, props);

        if (left < Dressing::FreeGap && right < Dressing::FreeGap)
        {
            findings.push_back({"dressing.walking_line", "error", describeProp(prop) + " leaves "
                    + roundedUnits(left) + " and " + roundedUnits(right) + " free on its two sides of" + where
                    + ": the party needs " + roundedUnits(Dressing::FreeGap) + " on one side",
                "Move it against a wall, or out of the passage."});
            narrowed = true;
        }
    }
}

// The events of an outdoor map's script whose handler enters a house (`RegisterEvent(n, ...)` up to the next one
// holds evt.EnterHouse): the house doors.
std::set<int> houseDoorEvents(const std::string &scriptText)
{
    static const std::regex registration("RegisterEvent\\(\\s*(\\d+)");
    std::vector<std::pair<size_t, int>> starts;

    for (std::sregex_iterator match(scriptText.begin(), scriptText.end(), registration);
         match != std::sregex_iterator(); ++match)
    {
        starts.push_back({size_t(match->position(0)), std::atoi(match->str(1).c_str())});
    }

    std::set<int> events;

    for (size_t index = 0; index < starts.size(); ++index)
    {
        const size_t end = index + 1 < starts.size() ? starts[index + 1].first : scriptText.size();

        if (scriptText.substr(starts[index].first, end - starts[index].first).find("EnterHouse(") != std::string::npos)
        {
            events.insert(starts[index].second);
        }
    }

    return events;
}

// Whether the segment from `a` to `b` crosses a wall's, seen from above.
bool crossesWall(const std::array<double, 2> &a, const std::array<double, 2> &b, const UprightFace &wall)
{
    const auto side = [](const std::array<double, 2> &p, const std::array<double, 2> &q, const std::array<double, 2> &r)
    {
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]);
    };
    const double d1 = side(a, b, wall.from);
    const double d2 = side(a, b, wall.to);
    const double d3 = side(wall.from, wall.to, a);
    const double d4 = side(wall.from, wall.to, b);
    return ((d1 > 0.0) != (d2 > 0.0)) && ((d3 > 0.0) != (d4 > 0.0));
}

// From a point to the middle line of the nearest road (the lines between the middles of road cells side by side, and
// each road cell's middle), seen from above; 1e18 when no road cell lies within two cells. `cellKinds`: core/
// OutdoorGround's outdoorCellKinds (3 a road).
double distanceToRoad(const std::array<double, 2> &point, const std::vector<uint8_t> &cellKinds)
{
    // The map's side from its cells (128 on a classic map).
    const int cells = static_cast<int>(std::lround(std::sqrt(static_cast<double>(cellKinds.size()))));
    const int half = cells / 2;
    constexpr double Size = Game::OutdoorMapData::TerrainTileSize;
    const auto road = [&cellKinds, cells](int x, int y)
    {
        return x >= 0 && y >= 0 && x < cells && y < cells && size_t(y * cells + x) < cellKinds.size()
            && cellKinds[size_t(y * cells + x)] == 3;
    };
    const auto middle = [half](int x, int y)
    {
        return std::array<double, 2>{(x - half + 0.5) * Size, (half - y - 0.5) * Size};
    };
    const int cellX = static_cast<int>(std::floor(point[0] / Size)) + half;
    const int cellY = half - static_cast<int>(std::ceil(point[1] / Size));
    double nearest = 1.0e18;

    for (int y = cellY - 2; y <= cellY + 2; ++y)
    {
        for (int x = cellX - 2; x <= cellX + 2; ++x)
        {
            if (!road(x, y))
            {
                continue;
            }

            nearest = std::min(nearest, distanceToSegment(point, middle(x, y), middle(x, y)));

            for (const std::array<int, 2> &next : {std::array<int, 2>{1, 0}, std::array<int, 2>{0, 1}})
            {
                if (road(x + next[0], y + next[1]))
                {
                    nearest = std::min(
                        nearest, distanceToSegment(point, middle(x, y), middle(x + next[0], y + next[1])));
                }
            }
        }
    }

    return nearest;
}

// The dressing rules outdoors (Audit.h): by a house as indoors by a room's walls and doors.
std::vector<AuditFinding> auditOutdoorDressing(const LoadedMap &map, const DressingKinds &kinds,
    const std::set<int> &hanging, const std::vector<uint8_t> &cellKinds)
{
    std::vector<AuditFinding> findings;
    const Game::OutdoorMapData &outdoor = *map.outdoor;
    const std::set<int> houseEvents = houseDoorEvents(map.scriptText);

    // The models' upright faces: the faces that enter a house are its doors (side by side: one door), the rest walls.
    struct HouseDoor
    {
        Opening opening;
        std::array<double, 2> outward = {};
        size_t model = 0;
        int event = 0;
    };
    std::vector<UprightFace> walls;
    std::vector<HouseDoor> doors;

    for (size_t modelIndex = 0; modelIndex < outdoor.bmodels.size(); ++modelIndex)
    {
        const Game::OutdoorBModel &model = outdoor.bmodels[modelIndex];
        std::map<int, std::vector<UprightFace>> doorFaces;

        for (size_t faceIndex = 0; faceIndex < model.faces.size(); ++faceIndex)
        {
            const Game::OutdoorBModelFace &face = model.faces[faceIndex];
            std::vector<std::array<double, 3>> points;

            for (const uint16_t vertexIndex : face.vertexIndices)
            {
                if (vertexIndex < model.vertices.size())
                {
                    const Game::OutdoorBModelVertex &vertex = model.vertices[vertexIndex];
                    points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
                }
            }

            std::optional<UprightFace> upright =
                points.size() == face.vertexIndices.size() ? uprightPolygon(points) : std::nullopt;

            if (!upright)
            {
                continue;
            }

            upright->face = faceIndex;
            upright->room = static_cast<int>(modelIndex);
            upright->roomBehind = static_cast<int>(modelIndex);

            if (houseEvents.contains(face.cogTriggeredNumber))
            {
                doorFaces[face.cogTriggeredNumber].push_back(*upright);
            }
            else if (!Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Invisible)
                || !Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Untouchable))
            {
                walls.push_back(*upright);
            }
        }

        // Out of the house: away from the model's middle.
        const std::array<double, 2> centre = {(model.minX + model.maxX) * 0.5, (model.minY + model.maxY) * 0.5};

        for (const std::pair<const int, std::vector<UprightFace>> &event : doorFaces)
        {
            std::vector<const UprightFace *> faces;

            for (const UprightFace &face : event.second)
            {
                faces.push_back(&face);
            }

            for (const Opening &opening : mergedOpenings(faces))
            {
                const double width = std::max(opening.width(), 1.0);
                HouseDoor door;
                door.opening = opening;
                door.model = modelIndex;
                door.event = event.first;
                door.outward = {-(opening.to[1] - opening.from[1]) / width, (opening.to[0] - opening.from[0]) / width};
                const std::array<double, 2> middle = opening.middle();

                if ((middle[0] - centre[0]) * door.outward[0] + (middle[1] - centre[1]) * door.outward[1] < 0.0)
                {
                    door.outward = {-door.outward[0], -door.outward[1]};
                }

                doors.push_back(door);
            }
        }
    }

    const auto doorName = [&map](const HouseDoor &door)
    {
        const std::optional<std::string> hint =
            map.events ? map.events->getHint(static_cast<uint16_t>(door.event)) : std::nullopt;
        return "the door of " + (hint && !hint->empty() ? *hint : std::string("a house")) + " (event "
            + std::to_string(door.event) + ", model " + std::to_string(door.model) + ")";
    };

    // The props, standing on the land or on a model's top.
    std::vector<DressingProp> props;

    for (size_t entityIndex = 0; entityIndex < outdoor.entities.size(); ++entityIndex)
    {
        const Game::OutdoorEntity &entity = outdoor.entities[entityIndex];
        const DressingKind *pKind = propKindOf(
            kinds, entity.decorationListId, entity.name, hanging.contains(static_cast<int>(entityIndex)));

        if (pKind == nullptr)
        {
            continue;
        }

        DressingProp prop;
        prop.entity = entityIndex;
        prop.name = entity.name;
        prop.at = {double(entity.x), double(entity.y)};
        prop.z = double(entity.z);
        prop.pKind = pKind;
        const double floor = Game::sampleOutdoorPlacementFloorHeight(
            outdoor, float(entity.x), float(entity.y), float(entity.z));
        prop.onFloor = prop.z - floor <= Dressing::OnFloor;
        prop.propClass = propClassOf(*pKind, entity.eventIdPrimary != 0 || entity.eventIdSecondary != 0, prop.onFloor);
        props.push_back(prop);
    }

    // The walking lines: from before one house door to before another, at most 2048 apart, nothing built between.
    struct DoorLine
    {
        std::array<double, 2> from = {};
        std::array<double, 2> to = {};
        double low = 0.0;
        double high = 0.0;
        std::string where;
    };
    std::vector<DoorLine> lines;

    for (size_t first = 0; first < doors.size(); ++first)
    {
        for (size_t second = first + 1; second < doors.size(); ++second)
        {
            const HouseDoor &a = doors[first];
            const HouseDoor &b = doors[second];
            const std::array<double, 2> aMiddle = a.opening.middle();
            const std::array<double, 2> bMiddle = b.opening.middle();
            DoorLine line;
            line.from = {aMiddle[0] + a.outward[0] * Dressing::SideMargin,
                aMiddle[1] + a.outward[1] * Dressing::SideMargin};
            line.to = {bMiddle[0] + b.outward[0] * Dressing::SideMargin,
                bMiddle[1] + b.outward[1] * Dressing::SideMargin};
            line.low = std::min(a.opening.low, b.opening.low);
            line.high = std::max(a.opening.low, b.opening.low);

            if (std::hypot(line.to[0] - line.from[0], line.to[1] - line.from[1]) > Dressing::DoorLineReach)
            {
                continue;
            }

            const bool blocked = std::any_of(walls.begin(), walls.end(), [&line](const UprightFace &wall)
            {
                return wall.low <= line.high + 64.0 && wall.high >= line.low + 64.0
                    && crossesWall(line.from, line.to, wall);
            });

            if (!blocked)
            {
                line.where = " the walking line between " + doorName(a) + " and " + doorName(b);
                lines.push_back(line);
            }
        }
    }

    for (const DressingProp &prop : props)
    {
        const bool setPiece = prop.propClass == PropClass::SetPiece;
        const bool walkingSize = prop.onFloor && prop.pKind->radius >= Dressing::WalkingLineRadius;
        const double wall = nearestWall(prop, walls);

        for (const HouseDoor &door : doors)
        {
            const Opening &opening = door.opening;
            const std::array<double, 2> toProp = {
                prop.at[0] - opening.middle()[0], prop.at[1] - opening.middle()[1]};

            // Not behind the door, in the house.
            if (toProp[0] * door.outward[0] + toProp[1] * door.outward[1] < 0.0
                || prop.z < opening.low - 64.0 || prop.z > opening.high)
            {
                continue;
            }

            double beyond = 0.0;
            const double distance = distanceToSegment(prop.at, opening.from, opening.to, &beyond);

            if (prop.propClass == PropClass::Container)
            {
                // As a doorway: 320 in front (its foot within the door and 64 past its ends), 192 beside it.
                const bool inFront = beyond <= Dressing::SideMargin;
                const double clearance = inFront ? Dressing::DoorwayFrontClearance : Dressing::DoorwayBesideClearance;

                if (distance < clearance)
                {
                    findings.push_back({"dressing.door", "error", describeProp(prop) + " stands "
                            + roundedUnits(distance) + (inFront ? " in front of " : " beside ") + doorName(door)
                            + ": a container keeps " + roundedUnits(Dressing::DoorwayFrontClearance)
                            + " clear in front of a house door and " + roundedUnits(Dressing::DoorwayBesideClearance)
                            + " beside it",
                        "Move it along the house's wall, away from the door, or to a corner of the house."});
                    break;
                }
            }
            else if (walkingSize && beyond <= prop.pKind->radius
                && distance - prop.pKind->radius < Dressing::FreeGap)
            {
                // Anything else before the door, within the party's 128 of it.
                findings.push_back({"dressing.door", setPiece ? "warning" : "error", describeProp(prop)
                        + " stands " + roundedUnits(distance) + " in front of " + doorName(door)
                        + ": nothing stands within " + roundedUnits(Dressing::FreeGap) + " before a house door"
                        + (setPiece ? " (a set piece: fix it or keep it under \"Dressing exceptions\")" : ""),
                    "Move it aside, clear of the door."});
                break;
            }
        }

        // Against a house's wall: a container by a house (within 512 of a model's wall) stands within 240 of it.
        if (prop.propClass == PropClass::Container && wall <= Dressing::ByAHouse && wall > Dressing::WallReach)
        {
            findings.push_back({"dressing.wall", "warning", describeProp(prop) + " stands " + roundedUnits(wall)
                    + " from the nearest wall of a model: by a house, containers stand against its wall, within "
                    + roundedUnits(Dressing::WallReach),
                "Set it against the house's wall or in a corner, away from the door."});
        }

        // On a road (its body within 64 of the road's middle line), unless against a wall (a house by the road).
        const double road = distanceToRoad(prop.at, cellKinds);

        if (walkingSize && wall > prop.pKind->radius + Dressing::WalkingLineMargin
            && road - prop.pKind->radius < Dressing::RoadMiddle)
        {
            findings.push_back({"dressing.road", setPiece ? "warning" : "error", describeProp(prop) + " stands "
                    + roundedUnits(road) + " from the middle of a road: no prop stands on a road away from a wall"
                    + (setPiece ? " (a set piece: fix it or keep it under \"Dressing exceptions\")" : ""),
                "Move it off the road, at least " + roundedUnits(std::ceil(prop.pKind->radius + Dressing::RoadMiddle
                    - road)) + " further to its verge."});
        }

        if (!walkingSize)
        {
            continue;
        }

        // A prop against a model's wall is off the walking lines (decision D-14); the free gap still counts.
        bool onLine = wall <= prop.pKind->radius + Dressing::WalkingLineMargin;
        bool narrowed = false;

        for (const DoorLine &line : lines)
        {
            if (prop.z >= line.low - 256.0 && prop.z <= line.high + 256.0)
            {
                checkWalkingLine(prop, line.from, line.to, line.where, walls, props, onLine, narrowed, findings);
            }
        }
    }

    findings.push_back({"dressing.outdoor", "info", std::to_string(props.size()) + " props, "
            + std::to_string(doors.size()) + " house doors and " + std::to_string(lines.size())
            + " walking lines between them checked", ""});

    // Clumps of three or more containers (outdoors no storerooms).
    std::vector<const DressingProp *> containers;

    for (const DressingProp &prop : props)
    {
        if (prop.propClass == PropClass::Container)
        {
            containers.push_back(&prop);
        }
    }

    for (const std::vector<size_t> &clump : containerClumps(containers))
    {
        findings.push_back({"dressing.clump", "warning", std::to_string(clump.size())
                + " containers stand together (decorations " + entityList(clump)
                + "): outdoors, keep singles and pairs by a house's wall",
            "Spread them along the walls in singles and pairs."});
    }

    return findings;
}

// tools/xeen/check_props_support.py, families F3 and F6 of the user's play feedback (2026-11-21): what props and
// chests stand on, what the chests look like and what they stand in front of.
namespace Support
{
// What the party steps onto counts as under a base; a footprint sample may sit this far over the ground.
constexpr double Step = 24.0;
constexpr double Overhang = 24.0;
// How far beyond the footprint an edge counts, and the drop there that makes one (a 45 degree slope over the reach is
// not one).
constexpr double EdgeReach = 48.0;
constexpr double EdgeDrop = 64.0;
constexpr double FloorNormalZ = 0.6;
// Indoors a table or a shelf is no deeper than this.
constexpr double Furniture = 128.0;
// Outdoors what a prop other than a container may hang over a hillside, and the drop beside it that still reads as a
// steep hillside, not an edge.
constexpr double SlopeOverhang = 48.0;
constexpr double SlopeEdgeDrop = 96.0;
constexpr double Cell = 512.0;
// A chest keeps this far in front of an opening (outdoors; indoors the indoor dressing's door clearance), and a cave
// mouth's dark door face, at the back of its arch, reaches this much further out.
constexpr double OutdoorOpeningReach = 320.0;
constexpr double IndoorOpeningReach = 192.0;
constexpr double MouthDepth = 256.0;
}

// A face as the support rules read it: its points, its plane (the stored normal, made unit), its texture (lower case),
// event, group (indoors the faces of its event, outdoors its model; -1 none), whether it is a floor and a portal.
struct SupportFace
{
    std::vector<std::array<double, 3>> points;
    std::array<double, 3> normal = {};
    double distance = 0.0;
    std::string texture;
    int event = 0;
    int64_t group = -1;
    bool floor = false;
    bool portal = false;
    std::array<double, 3> low = {};
    std::array<double, 3> high = {};
};

// Every face of a map, bucketed by 512 cells, and the terrain outdoors.
struct SupportWorld
{
    std::vector<SupportFace> faces;
    std::map<std::pair<int64_t, int64_t>, std::vector<size_t>> grid;
    const Game::OutdoorMapData *pOutdoor = nullptr;
};

int64_t supportCell(double value)
{
    return static_cast<int64_t>(std::floor(value / Support::Cell));
}

void addSupportFace(SupportWorld &world, const std::vector<std::array<double, 3>> &points,
    std::array<double, 3> normal, const std::string &texture, int event, int64_t group, bool portal)
{
    if (points.size() < 3)
    {
        return;
    }

    const double length = std::sqrt(normal[0] * normal[0] + normal[1] * normal[1] + normal[2] * normal[2]);
    const double scale = length > 0.0 ? length : 1.0;
    SupportFace face;
    face.points = points;
    face.normal = {normal[0] / scale, normal[1] / scale, normal[2] / scale};
    face.distance = -(face.normal[0] * points[0][0] + face.normal[1] * points[0][1] + face.normal[2] * points[0][2]);
    face.texture = trimmedLower(texture);
    face.event = event;
    face.group = group;
    face.portal = portal;
    face.floor = face.normal[2] >= Support::FloorNormalZ && !portal;
    face.low = points[0];
    face.high = points[0];

    for (const std::array<double, 3> &point : points)
    {
        for (size_t axis = 0; axis < 3; ++axis)
        {
            face.low[axis] = std::min(face.low[axis], point[axis]);
            face.high[axis] = std::max(face.high[axis], point[axis]);
        }
    }

    const size_t index = world.faces.size();
    world.faces.push_back(std::move(face));
    const SupportFace &added = world.faces.back();

    for (int64_t x = supportCell(added.low[0]); x <= supportCell(added.high[0]); ++x)
    {
        for (int64_t y = supportCell(added.low[1]); y <= supportCell(added.high[1]); ++y)
        {
            world.grid[{x, y}].push_back(index);
        }
    }
}

SupportWorld supportWorldOf(const LoadedMap &map)
{
    SupportWorld world;

    if (map.outdoor)
    {
        world.pOutdoor = &*map.outdoor;

        for (size_t modelIndex = 0; modelIndex < map.outdoor->bmodels.size(); ++modelIndex)
        {
            const Game::OutdoorBModel &model = map.outdoor->bmodels[modelIndex];

            for (const Game::OutdoorBModelFace &face : model.faces)
            {
                std::vector<std::array<double, 3>> points;

                for (const uint16_t vertexIndex : face.vertexIndices)
                {
                    if (vertexIndex < model.vertices.size())
                    {
                        const Game::OutdoorBModelVertex &vertex = model.vertices[vertexIndex];
                        points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
                    }
                }

                addSupportFace(world, points, {double(face.planeNormalX), double(face.planeNormalY),
                        double(face.planeNormalZ)}, face.textureName, face.cogTriggeredNumber,
                    static_cast<int64_t>(modelIndex), false);
            }
        }
    }
    else if (map.indoor)
    {
        const Game::IndoorMapData &indoor = *map.indoor;

        for (const Game::IndoorFace &face : indoor.faces)
        {
            std::vector<std::array<double, 3>> points;

            for (const uint16_t vertexIndex : face.vertexIndices)
            {
                if (vertexIndex < indoor.vertices.size())
                {
                    const Game::IndoorVertex &vertex = indoor.vertices[vertexIndex];
                    points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
                }
            }

            // The stored plane; a face without one by its polygon (Newell's normal).
            std::array<double, 3> normal = {0.0, 0.0, 0.0};

            if (face.planeNormal)
            {
                normal = {double((*face.planeNormal)[0]), double((*face.planeNormal)[1]),
                    double((*face.planeNormal)[2])};
            }
            else
            {
                for (size_t index = 0; index < points.size(); ++index)
                {
                    const std::array<double, 3> &a = points[index];
                    const std::array<double, 3> &b = points[(index + 1) % points.size()];
                    normal[0] += (a[1] - b[1]) * (a[2] + b[2]);
                    normal[1] += (a[2] - b[2]) * (a[0] + b[0]);
                    normal[2] += (a[0] - b[0]) * (a[1] + b[1]);
                }
            }

            addSupportFace(world, points, normal, face.textureName, face.cogTriggered,
                face.cogTriggered != 0 ? int64_t(face.cogTriggered) : -1, face.isPortal);
        }
    }

    return world;
}

// Inside a polygon seen from above; on (within 1 of) an edge counts as inside (a prop on a seam between two floors).
bool insidePlan(const std::vector<std::array<double, 3>> &points, double x, double y)
{
    bool inside = false;
    const size_t count = points.size();

    for (size_t index = 0; index < count; ++index)
    {
        const std::array<double, 3> &a = points[index];
        const std::array<double, 3> &b = points[(index + 1) % count];

        if ((a[1] > y) != (b[1] > y) && x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
        {
            inside = !inside;
        }
    }

    if (inside)
    {
        return true;
    }

    for (size_t index = 0; index < count; ++index)
    {
        const std::array<double, 3> &a = points[index];
        const std::array<double, 3> &b = points[(index + 1) % count];
        const double dx = b[0] - a[0];
        const double dy = b[1] - a[1];
        const double length = dx * dx + dy * dy;

        if (length == 0.0)
        {
            continue;
        }

        const double t = std::clamp(((x - a[0]) * dx + (y - a[1]) * dy) / length, 0.0, 1.0);
        const double ex = a[0] + t * dx - x;
        const double ey = a[1] + t * dy - y;

        if (ex * ex + ey * ey < 1.0)
        {
            return true;
        }
    }

    return false;
}

// The highest ground or floor at (x, y) no more than a step over z; z itself when the ground there rises over that
// (the prop's side is sunk in a slope, which holds it); nothing when there is nothing under it. The floors of
// `skipGroup` (a chest's own) do not count. The ground is the game's: its terrain triangles split north-west to
// south-east.
std::optional<double> supportUnder(const SupportWorld &world, double x, double y, double z, int64_t skipGroup = -1)
{
    std::optional<double> best;

    if (world.pOutdoor != nullptr)
    {
        const double ground = Game::outdoorNativeTerrainHeight(*world.pOutdoor,
            Game::outdoorWorldToGridXFloat(*world.pOutdoor, float(x)),
            Game::outdoorWorldToGridYFloat(*world.pOutdoor, float(y)));
        best = ground <= z + Support::Step ? ground : z;
    }

    const std::map<std::pair<int64_t, int64_t>, std::vector<size_t>>::const_iterator cell =
        world.grid.find({supportCell(x), supportCell(y)});

    if (cell == world.grid.end())
    {
        return best;
    }

    for (const size_t index : cell->second)
    {
        const SupportFace &face = world.faces[index];

        if (!face.floor || (skipGroup >= 0 && face.group == skipGroup)
            || x < face.low[0] - 0.5 || x > face.high[0] + 0.5 || y < face.low[1] - 0.5 || y > face.high[1] + 0.5
            || !insidePlan(face.points, x, y))
        {
            continue;
        }

        const double height = -(face.normal[0] * x + face.normal[1] * y + face.distance) / face.normal[2];

        if (height <= z + Support::Step && (!best || height > *best))
        {
            best = height;
        }
    }

    return best;
}

// Whether a wall (an upright face, not a portal) standing over z + 16 crosses the plan segment a-b.
bool supportWallBetween(const SupportWorld &world, const std::array<double, 2> &a, const std::array<double, 2> &b,
    double z)
{
    std::set<size_t> seen;

    for (const std::pair<int64_t, int64_t> &key : {std::pair<int64_t, int64_t>{supportCell(a[0]), supportCell(a[1])},
             std::pair<int64_t, int64_t>{supportCell(b[0]), supportCell(b[1])}})
    {
        const std::map<std::pair<int64_t, int64_t>, std::vector<size_t>>::const_iterator cell = world.grid.find(key);

        if (cell == world.grid.end())
        {
            continue;
        }

        for (const size_t index : cell->second)
        {
            if (!seen.insert(index).second)
            {
                continue;
            }

            const SupportFace &face = world.faces[index];

            if (face.portal || std::abs(face.normal[2]) >= 0.7 || z + 16.0 < face.low[2] || z + 16.0 > face.high[2])
            {
                continue;
            }

            // Its ends: the points furthest along it each way.
            UprightFace wall;
            double least = 0.0;
            double most = 0.0;

            for (size_t point = 0; point < face.points.size(); ++point)
            {
                const double along = -face.points[point][0] * face.normal[1] + face.points[point][1] * face.normal[0];

                if (point == 0 || along < least)
                {
                    least = along;
                    wall.from = {face.points[point][0], face.points[point][1]};
                }

                if (point == 0 || along > most)
                {
                    most = along;
                    wall.to = {face.points[point][0], face.points[point][1]};
                }
            }

            if (crossesWall(a, b, wall))
            {
                return true;
            }
        }
    }

    return false;
}

std::vector<std::array<double, 2>> supportRing(double x, double y, double radius)
{
    std::vector<std::array<double, 2>> points;

    for (int index = 0; index < 8; ++index)
    {
        const double angle = 2.0 * std::numbers::pi * index / 8.0;
        points.push_back({x + radius * std::cos(angle), y + radius * std::sin(angle)});
    }

    return points;
}

// The corners and edge middles of a box seen from above, grown by `grow`.
std::vector<std::array<double, 2>> supportBoxPoints(
    const std::array<double, 3> &low, const std::array<double, 3> &high, double grow)
{
    const std::array<double, 3> xs = {low[0] - grow, (low[0] + high[0]) * 0.5, high[0] + grow};
    const std::array<double, 3> ys = {low[1] - grow, (low[1] + high[1]) * 0.5, high[1] + grow};
    std::vector<std::array<double, 2>> points;

    for (size_t x = 0; x < 3; ++x)
    {
        for (size_t y = 0; y < 3; ++y)
        {
            if (x != 1 || y != 1)
            {
                points.push_back({xs[x], ys[y]});
            }
        }
    }

    return points;
}

// The worst overhang below the base under the footprint and the worst drop just beyond it. A point with no floor
// under it (indoors: in or behind a wall) or behind a wall from the prop's middle is no drop: the prop stands against
// that wall.
std::pair<double, double> judgeFootprint(const SupportWorld &world, double base,
    const std::vector<std::array<double, 2>> &footprint, const std::vector<std::array<double, 2>> &margin,
    const std::array<double, 2> &centre, int64_t skipGroup = -1)
{
    const auto worst = [&](const std::vector<std::array<double, 2>> &points)
    {
        double most = points.empty() ? 0.0 : -1.0e18;

        for (const std::array<double, 2> &point : points)
        {
            const std::optional<double> under = supportUnder(world, point[0], point[1], base, skipGroup);
            const double gap = !under || supportWallBetween(world, centre, point, base) ? 0.0 : base - *under;
            most = std::max(most, gap);
        }

        return most;
    };

    return {worst(footprint), worst(margin)};
}
}

std::vector<AuditFinding> auditDressing(const LoadedMap &map, const std::string &decorationTableText,
    const std::set<int> &hanging, const std::set<int> &storerooms, const std::vector<uint8_t> &cellKinds)
{
    std::vector<AuditFinding> findings;
    const DressingKinds kinds = readDressingKinds(decorationTableText);

    if (kinds.empty())
    {
        return findings;
    }

    if (map.outdoor)
    {
        return auditOutdoorDressing(map, kinds, hanging, cellKinds);
    }

    if (!map.indoor)
    {
        return findings;
    }

    const Game::IndoorMapData &indoor = *map.indoor;

    // The faces of doors, by face.
    std::set<size_t> doorFaces;

    if (map.state)
    {
        for (const Game::MapDeltaDoor &door : map.state->doors)
        {
            doorFaces.insert(door.faceIds.begin(), door.faceIds.end());
        }
    }

    // Walls, door leaves and doorways (portals one walks through: upright, a party wide, at most a door wide); the
    // level faces (floors, tops, ceilings) for what stands on the floor.
    std::vector<UprightFace> walls;
    std::vector<UprightFace> leaves;
    std::vector<UprightFace> doorways;
    RayScene levels;

    for (size_t faceIndex = 0; faceIndex < indoor.faces.size(); ++faceIndex)
    {
        const Game::IndoorFace &face = indoor.faces[faceIndex];
        const std::optional<UprightFace> upright = uprightFace(indoor, faceIndex);
        const bool portal = face.isPortal || Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::IsPortal);

        if (!upright)
        {
            if (!portal && face.vertexIndices.size() >= 3)
            {
                std::vector<std::array<double, 3>> points;

                for (const uint16_t vertexIndex : face.vertexIndices)
                {
                    if (vertexIndex < indoor.vertices.size())
                    {
                        const Game::IndoorVertex &vertex = indoor.vertices[vertexIndex];
                        points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
                    }
                }

                levels.addFace(points, {0.0, 0.0, 0.0}, static_cast<int32_t>(faceIndex), face.textureName);
            }

            continue;
        }

        const bool tall = upright->high - upright->low >= 128.0;
        const bool wide = upright->width() >= 2.0 * Dressing::PartyRadius;

        if (portal)
        {
            if (tall && wide && upright->width() <= Dressing::WidestDoorway)
            {
                doorways.push_back(*upright);
            }
        }
        else if (doorFaces.contains(faceIndex))
        {
            if (tall && wide)
            {
                leaves.push_back(*upright);
            }
        }
        else if (!Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Invisible)
            || !Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Untouchable))
        {
            walls.push_back(*upright);
        }
    }

    levels.build();

    // The props: blocking decorations of the table, with their sector, class and whether they stand on its floor.
    std::vector<DressingProp> props;
    std::map<size_t, int> entityRooms;

    for (size_t sectorIndex = 0; sectorIndex < indoor.sectors.size(); ++sectorIndex)
    {
        for (const uint16_t entityIndex : indoor.sectors[sectorIndex].decorationIds)
        {
            entityRooms[entityIndex] = static_cast<int>(sectorIndex);
        }
    }

    for (size_t entityIndex = 0; entityIndex < indoor.entities.size(); ++entityIndex)
    {
        const Game::IndoorEntity &entity = indoor.entities[entityIndex];
        const DressingKind *pKind = propKindOf(
            kinds, entity.decorationListId, entity.name, hanging.contains(static_cast<int>(entityIndex)));

        if (pKind == nullptr)
        {
            continue;
        }

        const std::map<size_t, int>::const_iterator room = entityRooms.find(entityIndex);
        DressingProp prop;
        prop.entity = entityIndex;
        prop.name = entity.name;
        prop.at = {double(entity.x), double(entity.y)};
        prop.z = double(entity.z);
        prop.room = room != entityRooms.end() ? room->second : -1;
        prop.pKind = pKind;

        // On the floor: within 24 of its sector's lowest level face under it (a goblet on a table is not).
        double lowest = 1.0e18;

        for (const std::pair<double, int32_t> &height : levels.heightsAt(prop.at[0], prop.at[1]))
        {
            if (height.second >= 0 && size_t(height.second) < indoor.faces.size()
                && indoor.faces[size_t(height.second)].roomNumber == prop.room && height.first <= prop.z + 4.0)
            {
                lowest = std::min(lowest, height.first);
            }
        }

        prop.onFloor = lowest > 1.0e17 || prop.z - lowest <= Dressing::OnFloor;
        prop.propClass = propClassOf(*pKind, entity.eventIdPrimary != 0 || entity.eventIdSecondary != 0, prop.onFloor);
        props.push_back(prop);
    }

    // Containers by room: storerooms hold 8 or more, or are tagged.
    std::map<int, std::vector<const DressingProp *>> roomContainers;

    for (const DressingProp &prop : props)
    {
        if (prop.propClass == PropClass::Container && prop.room >= 0)
        {
            roomContainers[prop.room].push_back(&prop);
        }
    }

    const auto storeroom = [&](int room)
    {
        const std::map<int, std::vector<const DressingProp *>>::const_iterator found = roomContainers.find(room);
        return storerooms.contains(room)
            || (found != roomContainers.end() && found->second.size() >= Dressing::StoreroomContainers);
    };

    for (const DressingProp &prop : props)
    {
        if (prop.propClass != PropClass::Container)
        {
            continue;
        }

        // Door faces: within 192 of the leaf's plane, beside it no further than its width and 64.
        for (const UprightFace &leaf : leaves)
        {
            double beyond = 0.0;
            const double distance = distanceToSegment(prop.at, leaf.from, leaf.to, &beyond);

            if (spansHeight(leaf, prop.z) && beyond <= Dressing::SideMargin && distance < Dressing::DoorClearance)
            {
                findings.push_back({"dressing.door", "error", describeProp(prop) + " stands "
                        + roundedUnits(distance) + " from the door face " + std::to_string(leaf.face)
                        + ": a container keeps " + roundedUnits(Dressing::DoorClearance) + " clear of a door",
                    "Move it along the wall, away from the door, or into a corner."});
                break;
            }
        }

        // Doorways: 320 in front of the opening (its foot within the opening and 64 past its ends), 192 beside it.
        for (const UprightFace &doorway : doorways)
        {
            double beyond = 0.0;
            const double distance = distanceToSegment(prop.at, doorway.from, doorway.to, &beyond);
            const bool inFront = beyond <= Dressing::SideMargin;
            const double clearance = inFront ? Dressing::DoorwayFrontClearance : Dressing::DoorwayBesideClearance;

            if (spansHeight(doorway, prop.z) && distance < clearance)
            {
                findings.push_back({"dressing.doorway", "error", describeProp(prop) + " stands "
                        + roundedUnits(distance) + (inFront ? " in front of" : " beside")
                        + " the doorway of face " + std::to_string(doorway.face) + " (sectors "
                        + std::to_string(doorway.room) + " and " + std::to_string(doorway.roomBehind)
                        + "): a container keeps " + roundedUnits(Dressing::DoorwayFrontClearance)
                        + " clear in front of an open doorway and " + roundedUnits(Dressing::DoorwayBesideClearance)
                        + " beside it",
                    "Move it into the room, against a wall away from the opening."});
                break;
            }
        }

        // Against a wall (of any sector: a room may be several).
        const bool stored = storeroom(prop.room);
        const double nearest = nearestWall(prop, walls);
        const double reach = stored ? Dressing::StoreroomWallReach : Dressing::WallReach;

        if (nearest < 1.0e17 && nearest > reach)
        {
            findings.push_back({"dressing.wall", "warning", describeProp(prop) + " stands " + roundedUnits(nearest)
                    + " from the nearest wall: containers stand against a wall, within " + roundedUnits(reach)
                    + (stored ? " in a storeroom" : " (320 in a storeroom)"),
                "Set it against a wall or in a corner, its centre about a radius and a hand from the wall."});
        }
    }

    // Clumps of three or more containers outside storerooms.
    for (const std::pair<const int, std::vector<const DressingProp *>> &room : roomContainers)
    {
        if (storeroom(room.first))
        {
            continue;
        }

        for (const std::vector<size_t> &clump : containerClumps(room.second))
        {
            findings.push_back({"dressing.clump", "warning", std::to_string(clump.size())
                    + " containers stand together in sector " + std::to_string(room.first) + " (decorations "
                    + entityList(clump) + "), which holds " + std::to_string(room.second.size())
                    + ": clumps of three or more belong in storerooms (8 or more containers, or `store: true`)",
                "Keep singles and pairs along the walls, or make the room a storeroom."});
        }
    }

    // The openings of each sector (doorways and doors), side by side ones merged.
    std::map<int, std::vector<const UprightFace *>> sectorFaces;

    for (const std::vector<UprightFace> *pFaces : {&doorways, &leaves})
    {
        for (const UprightFace &face : *pFaces)
        {
            sectorFaces[face.room].push_back(&face);

            if (face.roomBehind != face.room)
            {
                sectorFaces[face.roomBehind].push_back(&face);
            }
        }
    }

    std::map<int, std::vector<Opening>> openings;

    for (const std::pair<const int, std::vector<const UprightFace *>> &sector : sectorFaces)
    {
        openings[sector.first] = mergedOpenings(sector.second);
    }

    const auto faceList = [](const Opening &opening)
    {
        std::string list;

        for (const size_t face : opening.faces)
        {
            list += (list.empty() ? "" : "+") + std::to_string(face);
        }

        return list;
    };

    // Every other blocking floor decoration (a brazier, a statue, a standing torch: F91, XD-19's brazier in the
    // middle of a door) in a door's or a doorway's span, as tools/xeen/check_doorway_clear.py holds it: in front of
    // an opening a party can walk through (96 wide, 160 high), on its floor, nearer than 192 to a door (320 to an
    // open doorway), and leaving under 128 on both sides: to the opening's jambs, or along its wall to the room's
    // walls (a rock in a tunnel as wide as its mouth). A niche's fire (its sector's only opening, its floor under
    // 100,000 square) stands where it belongs; plants are no dressing.
    {
        static const std::regex plantWords("tree|plant|bush|flower|fern|shrub|grass|reed|vine|lily|weed|cactus");
        std::map<int, double> floorAreas;

        for (const Game::IndoorFace &face : indoor.faces)
        {
            if (face.isPortal || face.vertexIndices.size() < 3)
            {
                continue;
            }

            std::array<double, 3> normal = {0.0, 0.0, 0.0};
            double twiceArea = 0.0;

            for (size_t index = 0; index < face.vertexIndices.size(); ++index)
            {
                const Game::IndoorVertex &a = indoor.vertices[face.vertexIndices[index]];
                const Game::IndoorVertex &b =
                    indoor.vertices[face.vertexIndices[(index + 1) % face.vertexIndices.size()]];
                normal[0] += double(a.y - b.y) * double(a.z + b.z);
                normal[1] += double(a.z - b.z) * double(a.x + b.x);
                normal[2] += double(a.x - b.x) * double(a.y + b.y);
                twiceArea += double(a.x) * double(b.y) - double(b.x) * double(a.y);
            }

            const double length = std::sqrt(normal[0] * normal[0] + normal[1] * normal[1] + normal[2] * normal[2]);

            if (length > 0.0 && normal[2] > 0.5 * length)
            {
                floorAreas[face.roomNumber] += std::abs(twiceArea) * 0.5;
            }
        }

        const auto walkable = [](const Opening &opening)
        {
            return opening.width() >= Dressing::DoorwayWay && opening.high - opening.low >= Dressing::DoorwayHigh;
        };

        for (const DressingProp &prop : props)
        {
            const std::map<int, std::vector<Opening>>::const_iterator room = openings.find(prop.room);

            if (prop.propClass == PropClass::Container || prop.room < 0 || room == openings.end() || !prop.onFloor
                || std::regex_search(trimmedLower(prop.pKind->name + " " + prop.pKind->hint), plantWords))
            {
                continue;
            }

            const size_t ways = size_t(std::count_if(room->second.begin(), room->second.end(), walkable));
            const std::map<int, double>::const_iterator area = floorAreas.find(prop.room);

            if (ways <= 1 && (area == floorAreas.end() || area->second < Dressing::NicheArea))
            {
                continue;
            }

            for (const Opening &opening : room->second)
            {
                const double width = opening.width();

                if (!walkable(opening) || std::abs(prop.z - opening.low) > Dressing::DoorwayStep || width <= 0.0)
                {
                    continue;
                }

                const std::array<double, 2> along = {
                    (opening.to[0] - opening.from[0]) / width, (opening.to[1] - opening.from[1]) / width};
                const double dx = prop.at[0] - opening.from[0];
                const double dy = prop.at[1] - opening.from[1];
                const double sideways = dx * along[0] + dy * along[1];
                const double depth = std::abs(dx * along[1] - dy * along[0]);
                const bool door = std::any_of(opening.faces.begin(), opening.faces.end(),
                    [&doorFaces](size_t face) { return doorFaces.contains(face); })
                    || std::any_of(leaves.begin(), leaves.end(), [&opening](const UprightFace &leaf)
                    {
                        return distanceToSegment(leaf.middle(), opening.from, opening.to) <= Dressing::SideMargin;
                    });
                const double reach = door ? Dressing::DoorClearance : Dressing::DoorwayFrontClearance;

                if (depth >= reach || sideways < 0.0 || sideways > width)
                {
                    continue;
                }

                const double radius = prop.pKind->radius;
                const std::array<double, 2> jambs = {
                    std::hypot(prop.at[0] - opening.from[0], prop.at[1] - opening.from[1]) - radius,
                    std::hypot(prop.at[0] - opening.to[0], prop.at[1] - opening.to[1]) - radius};
                const std::array<double, 2> sides = {freeRoomBeside(prop, {-along[0], -along[1]}, walls, {}),
                    freeRoomBeside(prop, along, walls, {})};
                const bool byJambs = std::max(jambs[0], jambs[1]) < Dressing::FreeGap;

                if (byJambs || std::max(sides[0], sides[1]) < Dressing::FreeGap)
                {
                    const std::array<double, 2> &free = byJambs ? jambs : sides;
                    findings.push_back({door ? "dressing.door" : "dressing.doorway", "error", describeProp(prop)
                            + " stands " + roundedUnits(depth) + " in front of the "
                            + (door ? "door" : "doorway") + " of faces " + faceList(opening) + " (sector "
                            + std::to_string(prop.room) + ", " + roundedUnits(width) + " wide) and leaves "
                            + roundedUnits(std::max(0.0, free[0])) + " and " + roundedUnits(std::max(0.0, free[1]))
                            + " free beside it" + (byJambs ? "" : " to the room's walls") + ": nothing that blocks "
                            "stands in a doorway's span leaving under " + roundedUnits(Dressing::FreeGap)
                            + " on both sides",
                        "Move it out of the doorway's span, beside the opening or along the wall."});
                    break;
                }
            }
        }
    }

    // The walking lines between two openings of a prop's sector.
    for (const DressingProp &prop : props)
    {
        const std::map<int, std::vector<Opening>>::const_iterator room = openings.find(prop.room);

        if (prop.room < 0 || room == openings.end() || !prop.onFloor
            || prop.pKind->radius < Dressing::WalkingLineRadius)
        {
            continue;
        }

        const std::vector<Opening> &ways = room->second;
        bool onLine = false;
        bool narrowed = false;

        for (size_t first = 0; first < ways.size(); ++first)
        {
            for (size_t second = first + 1; second < ways.size(); ++second)
            {
                const Opening &a = ways[first];
                const Opening &b = ways[second];

                // At the openings' level (stairs between them included).
                if (prop.z < std::min(a.low, b.low) - Dressing::OnFloor
                    || prop.z > std::max(a.low, b.low) + Dressing::OnFloor)
                {
                    continue;
                }

                const std::string where = " the walking line between the openings of faces " + faceList(a) + " and "
                    + faceList(b) + " of sector " + std::to_string(prop.room);
                checkWalkingLine(prop, a.middle(), b.middle(), where, walls, props, onLine, narrowed, findings);
            }
        }
    }

    return findings;
}

namespace
{
// A face as the chest audit reads it, indoors or out.
struct ChestAuditFace
{
    std::vector<std::array<double, 3>> points;
    std::string texture;
    int room = -1;
    int roomBehind = -1;
    size_t face = 0;
    bool portal = false;
    bool leaf = false;
    bool houseDoor = false;
    bool hidden = false;
};

// A chest found by its pictures: faces of a chest kind's pictures touching one another.
struct AuditedChest
{
    std::vector<size_t> faces;
    std::array<double, 2> centre = {};
    double low = 0.0;
    double high = 0.0;
    double frontRadians = 0.0;
    bool frontKnown = false;
    double width = 0.0;
    double depth = 0.0;
    int room = -1;
};

std::array<double, 2> horizontalMiddle(const std::vector<std::array<double, 3>> &points)
{
    std::array<double, 2> middle = {0.0, 0.0};

    for (const std::array<double, 3> &point : points)
    {
        middle = {middle[0] + point[0] / points.size(), middle[1] + point[1] / points.size()};
    }

    return middle;
}

// The sloping lids' own pictures (7gt002e, gt002e, ch001f ... ch006f): the front.
bool chestFrontPicture(const std::string &texture)
{
    std::string lower = trimmedLower(texture);

    for (const char *pName : {"7gt002", "gt002", "ch001", "ch002", "ch003", "ch004", "ch005", "ch006"})
    {
        const std::optional<ChestKind> kind = chestKindOf(pName);

        if (kind && kind->sloped && lower == kind->slopeMiddle)
        {
            return true;
        }
    }

    return false;
}

std::vector<AuditedChest> findChests(const std::vector<ChestAuditFace> &faces)
{
    std::vector<size_t> members;

    for (size_t index = 0; index < faces.size(); ++index)
    {
        if (!faces[index].portal && faces[index].points.size() >= 3 && isChestTexture(faces[index].texture))
        {
            members.push_back(index);
        }
    }

    // Faces that share a corner are one chest.
    std::vector<size_t> group(members.size());
    std::map<std::array<long, 3>, size_t> firstAtCorner;

    for (size_t index = 0; index < members.size(); ++index)
    {
        group[index] = index;
    }

    const auto root = [&group](size_t index)
    {
        while (group[index] != index)
        {
            index = group[index] = group[group[index]];
        }

        return index;
    };

    for (size_t index = 0; index < members.size(); ++index)
    {
        for (const std::array<double, 3> &point : faces[members[index]].points)
        {
            const std::array<long, 3> key = {std::lround(point[0]), std::lround(point[1]), std::lround(point[2])};
            const auto [found, added] = firstAtCorner.emplace(key, index);

            if (!added)
            {
                group[root(index)] = root(found->second);
            }
        }
    }

    std::map<size_t, std::vector<size_t>> groups;

    for (size_t index = 0; index < members.size(); ++index)
    {
        groups[root(index)].push_back(members[index]);
    }

    std::vector<AuditedChest> chests;

    for (const std::pair<const size_t, std::vector<size_t>> &found : groups)
    {
        AuditedChest chest;
        chest.faces = found.second;
        std::vector<std::array<double, 3>> points;
        double least[2] = {1.0e18, 1.0e18};
        double most[2] = {-1.0e18, -1.0e18};
        chest.low = 1.0e18;
        chest.high = -1.0e18;

        for (const size_t face : chest.faces)
        {
            for (const std::array<double, 3> &point : faces[face].points)
            {
                points.push_back(point);
                least[0] = std::min(least[0], point[0]);
                least[1] = std::min(least[1], point[1]);
                most[0] = std::max(most[0], point[0]);
                most[1] = std::max(most[1], point[1]);
                chest.low = std::min(chest.low, point[2]);
                chest.high = std::max(chest.high, point[2]);
            }
        }

        chest.room = faces[chest.faces.front()].room;
        // Its middle: the middle of its corners' spread along its own axes, found below; first the box's.
        chest.centre = {(least[0] + most[0]) / 2.0, (least[1] + most[1]) / 2.0};
        std::optional<std::array<double, 2>> toward;
        double nearestSide = 1.0e18;

        for (const size_t face : chest.faces)
        {
            const std::optional<UprightFace> upright = uprightPolygon(faces[face].points);
            const std::array<double, 2> middle = horizontalMiddle(faces[face].points);
            const std::array<double, 2> offset = {middle[0] - chest.centre[0], middle[1] - chest.centre[1]};
            const double distance = std::hypot(offset[0], offset[1]);

            if (distance <= 1.0)
            {
                continue;
            }

            if (chestFrontPicture(faces[face].texture))
            {
                toward = std::array<double, 2>{offset[0] / distance, offset[1] / distance};
                chest.frontKnown = true;
                break;
            }

            // A long side is the upright face nearest the middle (half the depth against half the width).
            if (upright && distance < nearestSide)
            {
                nearestSide = distance;
                toward = std::array<double, 2>{offset[0] / distance, offset[1] / distance};
            }
        }

        if (!toward)
        {
            continue;
        }

        chest.frontRadians = std::atan2((*toward)[1], (*toward)[0]);
        // The middle and size along its own axes (a chest turned off the axes has a wider box from above).
        const std::array<double, 2> across = {-(*toward)[1], (*toward)[0]};
        double lowFront = 1.0e18;
        double highFront = -1.0e18;
        double lowAcross = 1.0e18;
        double highAcross = -1.0e18;

        for (const std::array<double, 3> &point : points)
        {
            const double f = point[0] * (*toward)[0] + point[1] * (*toward)[1];
            const double a = point[0] * across[0] + point[1] * across[1];
            lowFront = std::min(lowFront, f);
            highFront = std::max(highFront, f);
            lowAcross = std::min(lowAcross, a);
            highAcross = std::max(highAcross, a);
        }

        const double f = (lowFront + highFront) / 2.0;
        const double a = (lowAcross + highAcross) / 2.0;
        chest.centre = {(*toward)[0] * f + across[0] * a, (*toward)[1] * f + across[1] * a};
        chest.depth = highFront - lowFront;
        chest.width = highAcross - lowAcross;
        chests.push_back(chest);
    }

    return chests;
}

std::string chestLabel(const AuditedChest &chest, const std::vector<ChestAuditFace> &faces, bool indoors)
{
    return "the chest at [" + roundedUnits(chest.centre[0]) + ", " + roundedUnits(chest.centre[1]) + ", "
        + roundedUnits(chest.low) + "]" + (indoors ? " in sector " + std::to_string(chest.room) : std::string())
        + " (faces " + std::to_string(faces[chest.faces.front()].face) + " ...)";
}
}

std::vector<AuditFinding> auditChests(const LoadedMap &map)
{
    std::vector<AuditFinding> findings;
    std::vector<ChestAuditFace> faces;
    const bool indoors = map.indoor.has_value();

    if (indoors)
    {
        const Game::IndoorMapData &indoor = *map.indoor;
        std::set<size_t> doorFaces;

        if (map.state)
        {
            for (const Game::MapDeltaDoor &door : map.state->doors)
            {
                doorFaces.insert(door.faceIds.begin(), door.faceIds.end());
            }
        }

        for (size_t faceIndex = 0; faceIndex < indoor.faces.size(); ++faceIndex)
        {
            const Game::IndoorFace &face = indoor.faces[faceIndex];
            ChestAuditFace read;
            read.texture = face.textureName;
            read.room = face.roomNumber;
            read.roomBehind = face.roomBehindNumber;
            read.face = faceIndex;
            read.portal = face.isPortal || Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::IsPortal);
            read.leaf = doorFaces.contains(faceIndex);
            read.hidden = Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Invisible)
                && Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Untouchable);

            for (const uint16_t vertexIndex : face.vertexIndices)
            {
                if (vertexIndex < indoor.vertices.size())
                {
                    const Game::IndoorVertex &vertex = indoor.vertices[vertexIndex];
                    read.points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
                }
            }

            faces.push_back(read);
        }
    }
    else if (map.outdoor)
    {
        const std::set<int> houseEvents = houseDoorEvents(map.scriptText);
        size_t number = 0;

        for (const Game::OutdoorBModel &model : map.outdoor->bmodels)
        {
            for (const Game::OutdoorBModelFace &face : model.faces)
            {
                ChestAuditFace read;
                read.texture = face.textureName;
                read.face = number++;
                read.houseDoor = houseEvents.contains(face.cogTriggeredNumber);

                for (const uint16_t vertexIndex : face.vertexIndices)
                {
                    if (vertexIndex < model.vertices.size())
                    {
                        const Game::OutdoorBModelVertex &vertex = model.vertices[vertexIndex];
                        read.points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
                    }
                }

                faces.push_back(read);
            }
        }
    }
    else
    {
        return findings;
    }

    const std::vector<AuditedChest> chests = findChests(faces);

    if (chests.empty())
    {
        return findings;
    }

    std::set<size_t> chestFaces;

    for (const AuditedChest &chest : chests)
    {
        chestFaces.insert(chest.faces.begin(), chest.faces.end());
    }

    // The upright faces: walls (door leaves too, as the map starts) and the ways (doorways, door leaves, house doors).
    std::vector<std::pair<size_t, UprightFace>> uprights;

    for (size_t index = 0; index < faces.size(); ++index)
    {
        if (chestFaces.contains(index) || faces[index].hidden)
        {
            continue;
        }

        if (std::optional<UprightFace> upright = uprightPolygon(faces[index].points))
        {
            upright->face = faces[index].face;
            upright->room = faces[index].room;
            upright->roomBehind = faces[index].roomBehind;
            uprights.push_back({index, *upright});
        }
    }

    // Indoors: the sectors' rooms from the party's start, through the portals, for the free chests' entrances.
    std::map<int, int> roomGroups;
    const std::function<int(int)> roomOf = [&roomGroups, &roomOf](int sector)
    {
        const std::map<int, int>::const_iterator parent = roomGroups.find(sector);
        return parent == roomGroups.end() || parent->second == sector ? sector : roomOf(parent->second);
    };
    std::map<int, int> hops;
    std::optional<std::array<double, 2>> start;
    int startSector = -1;

    if (indoors)
    {
        std::optional<Game::IndoorPartyStartPoint> point = map.indoor->partyStartPoint;

        if (map.indoorScene && !map.indoorScene->partyStartPoints.empty())
        {
            point = map.indoorScene->partyStartPoints.front().startPoint;
        }

        if (point)
        {
            start = std::array<double, 2>{double(point->x), double(point->y)};
            double smallest = 1.0e18;

            for (size_t sector = 0; sector < map.indoor->sectors.size(); ++sector)
            {
                const Game::IndoorSector &bounds = map.indoor->sectors[sector];
                const double volume = (double(bounds.maxX) - bounds.minX) * (double(bounds.maxY) - bounds.minY)
                    * std::max(1.0, double(bounds.maxZ) - bounds.minZ);

                if (point->x >= bounds.minX && point->x <= bounds.maxX && point->y >= bounds.minY
                    && point->y <= bounds.maxY && point->z >= bounds.minZ - 64 && point->z <= bounds.maxZ
                    && volume < smallest)
                {
                    smallest = volume;
                    startSector = static_cast<int>(sector);
                }
            }
        }

        // A big room may be several sectors: sectors joined by a portal wider than any doorway are one room.
        for (const ChestAuditFace &face : faces)
        {
            const std::optional<UprightFace> upright = face.portal ? uprightPolygon(face.points) : std::nullopt;

            if (upright && upright->width() > Dressing::WidestDoorway && face.room != face.roomBehind)
            {
                const int a = roomOf(face.room);
                const int b = roomOf(face.roomBehind);

                if (a != b)
                {
                    roomGroups[b] = a;
                }
            }
        }

        if (startSector >= 0)
        {
            std::map<int, std::set<int>> joins;

            for (const ChestAuditFace &face : faces)
            {
                const int a = roomOf(face.room);
                const int b = roomOf(face.roomBehind);

                if (face.portal && a != b)
                {
                    joins[a].insert(b);
                    joins[b].insert(a);
                }
            }

            const int first = roomOf(startSector);
            hops[first] = 0;
            std::vector<int> queue = {first};

            for (size_t next = 0; next < queue.size(); ++next)
            {
                for (const int there : joins[queue[next]])
                {
                    if (!hops.contains(there))
                    {
                        hops[there] = hops[queue[next]] + 1;
                        queue.push_back(there);
                    }
                }
            }
        }
    }

    for (const AuditedChest &chest : chests)
    {
        const double middle = chest.low + 32.0;
        std::vector<ChestWall> walls;
        std::vector<const UprightFace *> wayFaces;
        std::vector<ChestDoorway> houseDoors;
        std::optional<std::array<double, 2>> entrance;
        int entranceHops = -1;

        for (const std::pair<size_t, UprightFace> &entry : uprights)
        {
            const ChestAuditFace &face = faces[entry.first];
            const UprightFace &upright = entry.second;

            // The doorway its room is entered by (as near or far as it is).
            if (face.portal)
            {
                const int here = roomOf(chest.room);
                const int a = roomOf(face.room);
                const int b = roomOf(face.roomBehind);

                if (a != b && (a == here || b == here) && hops.contains(a) && hops.contains(b))
                {
                    const int other = hops[a == here ? b : a];

                    if (entranceHops < 0 || other < entranceHops)
                    {
                        entranceHops = other;
                        entrance = upright.middle();
                    }
                }
            }

            if (distanceToSegment(chest.centre, upright.from, upright.to) > 2048.0)
            {
                continue;
            }

            const bool spans = upright.low <= middle && upright.high >= middle;
            const bool touches = !indoors || face.room == chest.room || face.roomBehind == chest.room;
            // A way through at the chest's floor: a party wide and tall.
            const bool way = upright.width() >= 2.0 * Dressing::PartyRadius && upright.high - upright.low >= 128.0
                && upright.width() <= Dressing::WidestDoorway && upright.low <= chest.low + 64.0 && spans;

            if (face.portal)
            {
                if (touches && way)
                {
                    wayFaces.push_back(&upright);
                }

                continue;
            }

            // A wall stands higher than the chest (a dais, a step or a low platform beside it is none).
            if (spans && upright.high >= chest.high + 16.0)
            {
                walls.push_back({upright.from, upright.to});
            }

            if (face.leaf && touches && way)
            {
                wayFaces.push_back(&upright);
            }

            if (face.houseDoor && spans)
            {
                houseDoors.push_back({upright.from, upright.to, "the house door of face " + std::to_string(face.face)});
            }
        }

        if (indoors && startSector >= 0 && roomOf(chest.room) == roomOf(startSector) && start)
        {
            entrance = start;
        }

        const std::string label = chestLabel(chest, faces, indoors);
        std::optional<double> entranceDegrees;

        if (entrance)
        {
            const double dx = (*entrance)[0] - chest.centre[0];
            const double dy = (*entrance)[1] - chest.centre[1];
            const double length = std::hypot(dx, dy);

            if (length > 1.0)
            {
                entranceDegrees = std::acos(std::clamp((dx * std::cos(chest.frontRadians)
                    + dy * std::sin(chest.frontRadians)) / length, -1.0, 1.0)) * 180.0 / std::numbers::pi;
            }
        }

        const std::string fault = chestFacingFault(
            chestGaps(walls, chest.centre, chest.frontRadians, chest.width, chest.depth), chest.frontKnown,
            chest.frontKnown ? entranceDegrees : std::nullopt);

        if (!fault.empty())
        {
            findings.push_back({"chest.facing", "error", label + ": " + fault + " (D-99)",
                "Stand it with its back to the wall and its front to the room (in a niche facing out, standing free "
                "toward its room's entrance): drop its `facing` and the studio turns it so."});
        }

        // Its ways: the doorways and doors of its sector, side by side ones as one.
        std::vector<ChestDoorway> ways;

        for (const Opening &opening : mergedOpenings(wayFaces))
        {
            std::string list;

            for (const size_t face : opening.faces)
            {
                list += (list.empty() ? "" : "+") + std::to_string(face);
            }

            ways.push_back({opening.from, opening.to, "the way through face " + list});
        }

        const std::array<std::array<double, 2>, 4> footprint =
            chestFootprint(chest.centre, chest.frontRadians, chest.width, chest.depth);
        std::string placed = chestPlacementFault(footprint, ways, true);

        if (placed.empty())
        {
            placed = chestPlacementFault(footprint, houseDoors, false);
        }

        if (!placed.empty())
        {
            findings.push_back({"chest.placement", "error", label + ": " + placed + " (D-99)",
                "Move it against a wall, into a corner or a niche, off the ways through its room."});
        }
    }

    return findings;
}

std::vector<AuditFinding> auditPropSupport(const LoadedMap &map, const std::string &decorationTableText,
    const std::string &flowJson, const std::set<int> &hanging)
{
    std::vector<AuditFinding> findings;

    if (!map.indoor && !map.outdoor)
    {
        return findings;
    }

    const bool outdoors = map.outdoor.has_value();
    const SupportWorld world = supportWorldOf(map);
    const DressingKinds kinds = readDressingKinds(decorationTableText);
    // Plants grow on slopes; natural rocks lie where the land puts them, half sunk or at a cliff's lip: not judged.
    static const std::regex naturalWords("\\brock|boulder|basalt|stalagmite|crag|plant|bush|flower|fern|shrub|grass"
        "|reed|mushroom|weed|cactus|vine|lily|stump|log\\b");
    const auto at = [](double x, double y, double z)
    {
        return " at [" + roundedUnits(x) + ", " + roundedUnits(y) + ", " + roundedUnits(z) + "]";
    };

    // The props: the decorations (outdoors the scene's) whose rows block, not hanging, no markers, no plants or rocks.
    const size_t entityCount = outdoors ? map.outdoor->entities.size() : map.indoor->entities.size();

    for (size_t entityIndex = 0; entityIndex < entityCount; ++entityIndex)
    {
        std::string name;
        int listId = 0;
        std::array<double, 3> position = {};
        int event = 0;

        if (outdoors)
        {
            const Game::OutdoorEntity &entity = map.outdoor->entities[entityIndex];
            name = entity.name;
            listId = entity.decorationListId;
            position = {double(entity.x), double(entity.y), double(entity.z)};
            event = entity.eventIdSecondary != 0 ? entity.eventIdSecondary : entity.eventIdPrimary;
        }
        else
        {
            const Game::IndoorEntity &entity = map.indoor->entities[entityIndex];
            name = entity.name;
            listId = entity.decorationListId;
            position = {double(entity.x), double(entity.y), double(entity.z)};
            event = entity.eventIdSecondary != 0 ? entity.eventIdSecondary : entity.eventIdPrimary;
        }

        if (hanging.contains(static_cast<int>(entityIndex)))
        {
            continue;
        }

        // The row by its name, else by its number.
        const std::map<std::string, int>::const_iterator named = kinds.idByName.find(trimmedLower(name));
        std::map<int, DressingKind>::const_iterator row =
            kinds.byId.find(named != kinds.idByName.end() ? named->second : listId);

        if (row == kinds.byId.end())
        {
            row = kinds.byId.find(listId);
        }

        if (row == kinds.byId.end())
        {
            continue;
        }

        const DressingKind &kind = row->second;
        const std::string hint = trimmedLower(kind.hint);
        const std::string rowName = trimmedLower(kind.name);

        if (!kind.blocks || hint.empty() || hint == "null" || hint == "pending" || decorationHangs(name)
            || rowName.starts_with("7tree") || rowName.starts_with("tree") || hint.find("tree") != std::string::npos
            || std::regex_search(rowName + " " + hint, naturalWords))
        {
            continue;
        }

        const double x = position[0];
        const double y = position[1];
        const double z = position[2];
        const double radius = kind.radius;
        const std::string label = "decoration " + std::to_string(entityIndex) + " (" + name + ", row "
            + kind.name + ", radius " + roundedUnits(radius) + ")" + at(x, y, z);
        const std::optional<double> middle = supportUnder(world, x, y, z);

        if (!middle || z - *middle > Support::Step)
        {
            // Over another decoration (within its radius, above its foot) it stands on that one: the glowing orb over
            // a dimensional travel pedestal, which a scene overlay adds (the Python tool read no overlays).
            bool onDecoration = false;

            for (size_t otherIndex = 0; otherIndex < entityCount && !onDecoration; ++otherIndex)
            {
                std::array<double, 3> other = {};
                int otherListId = 0;
                std::string otherName;

                if (outdoors)
                {
                    const Game::OutdoorEntity &entity = map.outdoor->entities[otherIndex];
                    other = {double(entity.x), double(entity.y), double(entity.z)};
                    otherListId = entity.decorationListId;
                    otherName = entity.name;
                }
                else
                {
                    const Game::IndoorEntity &entity = map.indoor->entities[otherIndex];
                    other = {double(entity.x), double(entity.y), double(entity.z)};
                    otherListId = entity.decorationListId;
                    otherName = entity.name;
                }

                const std::map<std::string, int>::const_iterator otherNamed =
                    kinds.idByName.find(trimmedLower(otherName));
                const std::map<int, DressingKind>::const_iterator otherRow =
                    kinds.byId.find(otherNamed != kinds.idByName.end() ? otherNamed->second : otherListId);
                onDecoration = otherIndex != entityIndex && otherRow != kinds.byId.end() && other[2] < z
                    && std::hypot(other[0] - x, other[1] - y) <= otherRow->second.radius;
            }

            if (onDecoration)
            {
                continue;
            }

            findings.push_back({"support.floating", "error", label + " floats: nothing under its middle within "
                    + roundedUnits(Support::Step) + (middle ? " (ground " + roundedUnits(*middle) + ")" : ""),
                "Stand it on the ground or floor under it, or mark it as hanging."});
            continue;
        }

        const double base = std::max(z, *middle);
        const bool setPiece = kind.setPiece || event != 0;
        std::vector<std::array<double, 2>> margin = supportRing(x, y, radius + Support::EdgeReach);
        const std::vector<std::array<double, 2>> inner = supportRing(x, y, radius + Support::EdgeReach / 2.0);
        margin.insert(margin.end(), inner.begin(), inner.end());
        std::pair<double, double> judged =
            judgeFootprint(world, base, supportRing(x, y, radius * 0.85), margin, {x, y});
        double overhang = judged.first;
        double drop = judged.second;
        const std::string propClass = kind.container ? "container" : setPiece ? "set piece" : "other";

        // Indoors small things stand on tables and shelves (a candle, a cup, a crystal ball): only a drop deeper than
        // furniture counts for them. Containers stand on the floor. Outdoors a bone pile or a skull pole may lie on a
        // hillside: only a container must stand level.
        if (!kind.container)
        {
            const double overhangAllowed = outdoors ? Support::SlopeOverhang : Support::Furniture;
            const double dropAllowed = outdoors ? Support::SlopeEdgeDrop : Support::Furniture;
            overhang = overhang > overhangAllowed ? overhang : 0.0;
            drop = drop > dropAllowed ? drop : 0.0;
        }

        if (overhang > Support::Overhang)
        {
            findings.push_back({"support.overhang", setPiece ? "warning" : "error", label + ", a " + propClass
                    + ": part of its footprint is " + roundedUnits(std::min(overhang, 9999.0))
                    + " over the ground or floor",
                "Move it onto the ground or floor, clear of the edge."});
        }
        else if (drop > Support::EdgeDrop)
        {
            findings.push_back({"support.edge", setPiece ? "warning" : "error", label + ", a " + propClass
                    + ": a drop of " + roundedUnits(std::min(drop, 9999.0)) + " within "
                    + roundedUnits(Support::EdgeReach) + " of its footprint (it stands at an edge)",
                "Move it back from the edge, against a wall or into the room."});
        }
    }

    // The chests: things whose click opens one, or clicked things built mostly of chest pieces (a chest that asks a
    // question first is a panel).
    std::map<int, std::string> modelNames;
    const std::vector<InteractiveThing> things = outdoors ? listOutdoorInteractiveThings(map, flowJson, modelNames)
        : listInteractiveThings(map, flowJson, CoplanarNames());
    std::map<std::string, std::set<int>> eventsByKind;

    for (const InteractiveThing &thing : things)
    {
        eventsByKind[thing.kind].insert(thing.eventId);
    }

    // MM6's chest kinds (ch1 to ch5 pieces, ch001 to ch006).
    static const std::regex mm6Chest("^ch[1-5](frle|frntb?|frre|side|top|tople|topre|topb|toplb|toprb|tpbv|tplev"
        "|tprev|topv|bkre|bkle)$|^ch00[1-6][a-h]$");
    static const std::regex bookcase("books|cab");
    static const std::regex furniture(
        "sarcophag|coffin|cabinet|bookcase|shelf|desk|wardrobe|cupboard|dresser", std::regex::icase);
    // Titles that name a place rather than the box that opens.
    static const std::regex placeWords("\\b(den|cave|cavern|mine|adit|lair|hall|tower|house|camp|gate|grotto|hole"
        "|tunnel|passage|entrance|crypt|tomb|barrow|ruin|ruins|keep|fort|shrine|temple|well)\\b", std::regex::icase);
    static const std::regex containerTitleWords("chest|box|cache|crate|coffer|strongbox|hoard|loot|plunder|supplies"
        "|pack|goods|offerings|bag|sack|purse|trunk|casket|cask|barrel|stash|kit|satchel|case|haul|spoils|treasure"
        "|bundle|basket|urn|jar", std::regex::icase);
    static const std::set<std::string> crateTextures = {"7gt001a", "gt001a", "cr64", "crside"};
    static const std::set<std::string> mouthTextures = {"7solid01", "solid01", "blackwal"};
    static const std::array<const char *, 4> openingKinds = {"house", "exit", "door", "teleport"};
    const auto openingKindOf = [&eventsByKind](int event) -> const char *
    {
        for (const char *pKind : openingKinds)
        {
            const std::map<std::string, std::set<int>>::const_iterator kind = eventsByKind.find(pKind);

            if (kind != eventsByKind.end() && kind->second.contains(event))
            {
                return pKind;
            }
        }

        return nullptr;
    };

    // The openings: upright faces that enter a house, leave, open, teleport, or show a cave mouth's dark door.
    std::vector<size_t> openings;

    for (size_t index = 0; index < world.faces.size(); ++index)
    {
        const SupportFace &face = world.faces[index];

        if (!face.floor && std::abs(face.normal[2]) < 0.5
            && ((face.event != 0 && openingKindOf(face.event) != nullptr) || mouthTextures.contains(face.texture)))
        {
            openings.push_back(index);
        }
    }

    for (const InteractiveThing &thing : things)
    {
        std::map<std::string, int> textures;

        for (const std::pair<const std::string, int> &texture : thing.textures)
        {
            textures[trimmedLower(texture.first)] += texture.second;
        }

        int chestPieces = 0;

        for (const std::pair<const std::string, int> &texture : textures)
        {
            if (texture.first.starts_with("7gt002") || texture.first.starts_with("gt002")
                || std::regex_match(texture.first, mm6Chest))
            {
                chestPieces += texture.second;
            }
        }

        const int faceCount = static_cast<int>(thing.faces.size());

        if (thing.kind != "chest" && !(faceCount >= 9 && chestPieces * 2 > faceCount))
        {
            continue;
        }

        std::vector<size_t> chestFaces;

        for (size_t index = 0; index < world.faces.size(); ++index)
        {
            if (world.faces[index].event == thing.eventId)
            {
                chestFaces.push_back(index);
            }
        }

        if (chestFaces.empty())
        {
            continue;
        }

        std::array<double, 3> low = world.faces[chestFaces[0]].low;
        std::array<double, 3> high = world.faces[chestFaces[0]].high;

        for (const size_t index : chestFaces)
        {
            for (size_t axis = 0; axis < 3; ++axis)
            {
                low[axis] = std::min(low[axis], world.faces[index].low[axis]);
                high[axis] = std::max(high[axis], world.faces[index].high[axis]);
            }
        }

        const std::array<double, 2> middle = {(low[0] + high[0]) * 0.5, (low[1] + high[1]) * 0.5};
        const std::map<int, std::string>::const_iterator modelName = modelNames.find(thing.sector);
        const std::string group = !outdoors ? "sector " + std::to_string(thing.sector)
            : modelName != modelNames.end() ? modelName->second : "model " + std::to_string(thing.sector);
        const std::string label = "chest \"" + thing.title + "\" (event " + std::to_string(thing.eventId) + ", "
            + group + ")" + at(middle[0], middle[1], low[2]);

        // Shipped: MM7's or MM8's chest model (19 faces of the a, b, c, e and g pieces of 7gt002 or gt002), MM6's
        // chest kinds, a crate, a bookcase; and furniture that opens like a chest is no chest.
        bool shipped = faceCount >= 18;

        for (const char *pSuffix : {"a", "b", "c", "e", "g"})
        {
            shipped = shipped && (textures.contains(std::string("7gt002") + pSuffix)
                || textures.contains(std::string("gt002") + pSuffix));
        }

        bool allMm6 = true;
        bool allCrate = true;
        bool anyBookcase = false;

        for (const std::pair<const std::string, int> &texture : textures)
        {
            allMm6 = allMm6 && std::regex_match(texture.first, mm6Chest);
            allCrate = allCrate && crateTextures.contains(texture.first);
            anyBookcase = anyBookcase || std::regex_search(texture.first, bookcase);
        }

        shipped = shipped || allMm6 || allCrate || anyBookcase || std::regex_search(thing.title, furniture);

        if (!shipped)
        {
            std::string pieces;

            for (const std::pair<const std::string, int> &texture : textures)
            {
                pieces += (pieces.empty() ? "" : ", ") + texture.first + " " + std::to_string(texture.second);
            }

            findings.push_back({"chest.look", "error", label + ": " + std::to_string(faceCount) + " faces of " + pieces
                    + ": not a shipped chest (MM7/MM8 19 faces of 7gt002/gt002 pieces, MM6 ch1-ch5, a crate)",
                "Build it as one of the shipped chests (the studio's chest model) or a crate."});
        }

        if (std::regex_search(thing.title, placeWords) && !std::regex_search(thing.title, containerTitleWords))
        {
            findings.push_back({"chest.title", "warning", label + ": its hover title names a place, not the chest",
                "Name what opens: a chest, a crate, a cache."});
        }

        // In front of an opening: the chest's footprint against each opening face (outdoors 320 in front, 192 beside;
        // indoors the indoor dressing's 192 from a door's plane).
        const Game::IndoorSector *pSector = !outdoors && thing.sector >= 0
                && size_t(thing.sector) < map.indoor->sectors.size()
            ? &map.indoor->sectors[size_t(thing.sector)] : nullptr;

        for (const size_t index : openings)
        {
            const SupportFace &face = world.faces[index];
            const bool mouth = mouthTextures.contains(face.texture);
            const double reach = (outdoors ? Support::OutdoorOpeningReach : Support::IndoorOpeningReach)
                + (mouth && outdoors ? Support::MouthDepth : 0.0);

            if (face.event == thing.eventId || face.high[2] < low[2] - 64.0 || face.low[2] > high[2] + 64.0)
            {
                continue;
            }

            const double plan = std::hypot(face.normal[0], face.normal[1]);
            const std::array<double, 2> normal = {face.normal[0] / (plan > 0.0 ? plan : 1.0),
                face.normal[1] / (plan > 0.0 ? plan : 1.0)};
            const std::array<double, 2> centre = {
                (face.low[0] + face.high[0]) * 0.5, (face.low[1] + face.high[1]) * 0.5};

            // A cupboard: the chest's sector is a dead end (one portal) too shallow for anything in it to stand
            // `reach` from this face (XD-04's cabinet behind its wainscot panel). The door is the cupboard's own.
            if (pSector != nullptr && pSector->portalFaceIds.size() == 1)
            {
                double deepest = 0.0;

                for (const double cornerX : {double(pSector->minX), double(pSector->maxX)})
                {
                    for (const double cornerY : {double(pSector->minY), double(pSector->maxY)})
                    {
                        deepest = std::max(deepest,
                            std::abs((cornerX - centre[0]) * normal[0] + (cornerY - centre[1]) * normal[1]));
                    }
                }

                if (deepest <= reach + 64.0)
                {
                    continue;
                }
            }

            const std::array<double, 2> along = {-normal[1], normal[0]};
            double half = 0.0;

            for (const std::array<double, 3> &point : face.points)
            {
                half = std::max(half, std::abs((point[0] - centre[0]) * along[0] + (point[1] - centre[1]) * along[1]));
            }

            std::optional<double> worst;

            for (const std::array<double, 2> &point : supportBoxPoints(low, high, 0.0))
            {
                const double ahead = (point[0] - centre[0]) * normal[0] + (point[1] - centre[1]) * normal[1];
                const double side = std::abs((point[0] - centre[0]) * along[0] + (point[1] - centre[1]) * along[1]);

                if (std::abs(ahead) <= reach && side <= half + 64.0 && (!worst || std::abs(ahead) < std::abs(*worst)))
                {
                    worst = ahead;
                }
            }

            if (worst)
            {
                const char *pKind = openingKindOf(face.event);
                std::string other = face.texture;

                for (const InteractiveThing &opening : things)
                {
                    if (opening.eventId == face.event)
                    {
                        other = opening.title;
                        break;
                    }
                }

                findings.push_back({"chest.entrance", "error", label + " stands " + roundedUnits(std::abs(*worst))
                        + " from the " + (pKind != nullptr ? pKind : "cave mouth") + " face of \"" + other
                        + "\" (event " + std::to_string(face.event) + ", " + face.texture
                        + "), within its opening's width",
                    "Move it aside, out of the way in or out."});
                break;
            }
        }

        // What it stands on: the lowest corner of its faces, its own faces (indoors its event's, outdoors its model)
        // not counted.
        const std::pair<double, double> judged = judgeFootprint(world, low[2], supportBoxPoints(low, high, -4.0),
            supportBoxPoints(low, high, Support::EdgeReach), middle, world.faces[chestFaces[0]].group);

        if (judged.first > Support::Overhang)
        {
            findings.push_back({"support.overhang", "error", label + ": part of its footprint is "
                    + roundedUnits(std::min(judged.first, 9999.0)) + " over the ground or floor",
                "Move it onto the ground or floor, clear of the edge."});
        }
        else if (judged.second > Support::EdgeDrop)
        {
            findings.push_back({"support.edge", "error", label + ": a drop of "
                    + roundedUnits(std::min(judged.second, 9999.0)) + " within " + roundedUnits(Support::EdgeReach)
                    + " of its footprint (it stands at an edge)",
                "Move it back from the edge, against a wall or into the room."});
        }
    }

    return findings;
}

DressingFacts projectDressingFacts(const Project &built)
{
    DressingFacts facts;
    const YAML::Node identity = built.has("project.yml") ? built.document("project.yml")["identity"] : YAML::Node();

    if (identity && identity.IsMap() && identity["shape"] && identity["shape"].IsScalar())
    {
        facts.identityShape = identity["shape"].Scalar();
    }

    // D-91: the cave mouths that lead nowhere and are neither a shelter nor blocked.
    const YAML::Node structures = built.has("sketch.yml") ? built.document("sketch.yml")["structures"] : YAML::Node();

    for (size_t index = 0; structures.IsDefined() && structures.IsSequence() && index < structures.size(); ++index)
    {
        const YAML::Node structure = structures[index];

        if (structure.IsMap() && structure["kind"] && structure["kind"].IsScalar()
            && structure["kind"].Scalar() == "cave_mouth" && !structure["into"] && !structure["form"])
        {
            facts.blindMouths.push_back(structure["id"] && structure["id"].IsScalar() ? structure["id"].Scalar()
                : "structures[" + std::to_string(index) + "]");
        }
    }

    if (!built.has("ids.lock.yml"))
    {
        return facts;
    }

    const YAML::Node lock = built.document("ids.lock.yml");
    const YAML::Node decorationNumbers = lock["decorations"];

    for (const YAML::Node &decoration : built.document("objects.yml")["decorations"])
    {
        const std::string id = decoration["id"] ? decoration["id"].Scalar() : std::string();
        const bool hangs = (decoration["hangs"] && decoration["hangs"].Scalar() == "true")
            || decoration["wall"].IsDefined();

        if (hangs && decorationNumbers.IsMap() && decorationNumbers[id])
        {
            facts.hanging.insert(decorationNumbers[id].as<int>());
        }
    }

    const YAML::Node doorNumbers = lock["doors"];

    for (const YAML::Node &lift : built.document("objects.yml")["lifts"])
    {
        const std::string id = lift["id"] ? lift["id"].Scalar() : std::string();

        if (lift["trap"] && lift["trap"].Scalar() == "true" && doorNumbers.IsMap() && doorNumbers[id])
        {
            facts.traps.insert(doorNumbers[id].as<int>());
        }
    }

    const YAML::Node sectorNumbers = lock["sectors"];

    for (const YAML::Node &room : built.document("rooms.yml")["rooms"])
    {
        const std::string id = room["id"] ? room["id"].Scalar() : std::string();

        if (room["store"] && room["store"].Scalar() == "true" && sectorNumbers.IsMap() && sectorNumbers[id])
        {
            facts.storerooms.insert(sectorNumbers[id].as<int>());
        }
    }

    return facts;
}

DressingFacts studioFileDressingFacts(const YAML::Node &studioFile)
{
    DressingFacts facts;

    for (const std::pair<const char *, std::set<int> *> list :
        {std::pair<const char *, std::set<int> *>{"hanging_decorations", &facts.hanging},
            std::pair<const char *, std::set<int> *>{"storerooms", &facts.storerooms},
            std::pair<const char *, std::set<int> *>{"trap_doors", &facts.traps}})
    {
        const YAML::Node numbers = studioFile.IsMap() ? studioFile[list.first] : YAML::Node();

        for (size_t index = 0; numbers.IsDefined() && numbers.IsSequence() && index < numbers.size(); ++index)
        {
            list.second->insert(numbers[index].as<int>());
        }
    }

    const YAML::Node identity = studioFile.IsMap() ? studioFile["identity"] : YAML::Node();

    if (identity && identity.IsMap() && identity["shape"] && identity["shape"].IsScalar())
    {
        facts.identityShape = identity["shape"].Scalar();
    }

    const YAML::Node blind = studioFile.IsMap() ? studioFile["blind_mouths"] : YAML::Node();

    for (size_t index = 0; blind.IsDefined() && blind.IsSequence() && index < blind.size(); ++index)
    {
        facts.blindMouths.push_back(blind[index].Scalar());
    }

    return facts;
}

std::vector<AuditFinding> auditBlindMouths(const std::vector<std::string> &blindMouths)
{
    std::vector<AuditFinding> findings;

    for (const std::string &id : blindMouths)
    {
        findings.push_back({"caves.blind_mouth", "error", "the cave mouth " + id + " shows a dark way in that "
                "leads nowhere (no `into`)",
            "Give it `into` (a way in), or make it `form: shelter` (a shallow open overhang, its back and floor lit, "
            "a light inside) or `form: blocked` (rubble fills the mouth) with a click line (D-91)."});
    }

    return findings;
}

std::vector<AuditFinding> auditQuestions(const LoadedMap &map, const std::string &flowJson, const SolveResult *pSolved)
{
    std::vector<AuditFinding> findings;

    if (!map.indoor || !map.state)
    {
        return findings;
    }

    // Each handler's title, its texts and the answers it asks for.
    struct Handler
    {
        std::string title;
        std::vector<std::string> texts;
        std::vector<std::string> answers;
    };
    std::map<int, Handler> handlers;
    const std::regex handlerPattern(R"re(RegisterEvent\((\d+),\s*(nil|"((?:[^"\\]|\\.)*)"),\s*function)re");
    // (A status line may name its seconds: evt.StatusText("...", 5).)
    const std::regex textPattern(
        R"re(evt\.(?:SetMessage|SimpleMessage|StatusText)\("((?:[^"\\]|\\.)*)"(?:,\s*[0-9.]+)?\))re");
    const std::regex askPattern(R"re(evt\.AskQuestion\([^{]*\{([^}]*)\}\))re");
    const std::regex answerPattern(R"re("((?:[^"\\]|\\.)*)")re");
    const std::string &script = map.scriptText;
    std::vector<std::pair<size_t, int>> starts;

    for (std::sregex_iterator match(script.begin(), script.end(), handlerPattern), end; match != end; ++match)
    {
        const int eventId = std::stoi((*match)[1].str());
        handlers[eventId].title = (*match)[3].str();
        starts.push_back({static_cast<size_t>(match->position()), eventId});
    }

    for (size_t index = 0; index < starts.size(); ++index)
    {
        const size_t from = starts[index].first;
        const size_t to = index + 1 < starts.size() ? starts[index + 1].first : script.size();
        const std::string body = script.substr(from, to - from);
        Handler &handler = handlers[starts[index].second];

        for (std::sregex_iterator match(body.begin(), body.end(), textPattern), end; match != end; ++match)
        {
            handler.texts.push_back((*match)[1].str());
        }

        for (std::sregex_iterator match(body.begin(), body.end(), askPattern), end; match != end; ++match)
        {
            const std::string list = (*match)[1].str();

            for (std::sregex_iterator answer(list.begin(), list.end(), answerPattern), stop; answer != stop; ++answer)
            {
                std::string word = (*answer)[1].str();
                std::string lower = word;
                std::transform(lower.begin(), lower.end(), lower.begin(),
                    [](unsigned char character) { return static_cast<char>(std::tolower(character)); });

                // A yes or no needs no clue (a question of yes-forms alone is asked with buttons: questionCall).
                if (lower.size() > 1 && !isYesAnswer(lower) && lower != "no")
                {
                    handler.answers.push_back(lower);
                }
            }
        }
    }

    // Nothing asked: nothing to find, and no solve to walk (the walk is most of an audit's time on a large map).
    if (std::none_of(handlers.begin(), handlers.end(),
            [](const std::pair<const int, Handler> &handler) { return !handler.second.answers.empty(); }))
    {
        return findings;
    }

    // The step at which the party first reaches each event: the first wave of the solve that reaches one of the
    // sectors it is used from (its faces' sectors, a decoration's).
    const SolveResult solved = pSolved != nullptr ? *pSolved : solveMap(map, flowJson);
    std::map<size_t, size_t> waveOfSector;

    for (size_t wave = 0; wave < solved.waves.size(); ++wave)
    {
        for (const size_t sector : solved.waves[wave].sectors)
        {
            waveOfSector.emplace(sector, wave + 1);
        }
    }

    std::map<int, size_t> stepOf;
    const auto reachedAt = [&stepOf, &waveOfSector](int eventId, size_t sector)
    {
        const std::map<size_t, size_t>::const_iterator wave = waveOfSector.find(sector);

        if (eventId != 0 && wave != waveOfSector.end()
            && (!stepOf.contains(eventId) || wave->second < stepOf[eventId]))
        {
            stepOf[eventId] = wave->second;
        }
    };

    for (const Game::IndoorFace &face : map.indoor->faces)
    {
        reachedAt(face.cogTriggered, face.roomNumber);
    }

    for (const Game::IndoorEntity &entity : map.indoor->entities)
    {
        const std::optional<int16_t> sector = Game::findIndoorSectorForPoint(*map.indoor, map.indoor->vertices,
            {float(entity.x), float(entity.y), float(entity.z) + 16.0f});
        reachedAt(entity.scriptEventId(), sector ? static_cast<size_t>(*sector) : 0);
    }

    const auto stepText = [&stepOf](int eventId)
    {
        return stepOf.contains(eventId) ? "step " + std::to_string(stepOf.at(eventId)) : std::string("no step");
    };

    for (const std::pair<const int, Handler> &question : handlers)
    {
        for (const std::string &answer : question.second.answers)
        {
            std::string where;
            bool given = false;
            bool givenWell = false;

            for (const std::pair<const int, Handler> &other : handlers)
            {
                if (other.first == question.first)
                {
                    continue;
                }

                for (const std::string &text : other.second.texts)
                {
                    std::string lower = text;
                    std::transform(lower.begin(), lower.end(), lower.begin(),
                        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });

                    if (lower.find(answer) == std::string::npos)
                    {
                        continue;
                    }

                    given = true;
                    const bool named = !other.second.title.empty();
                    const bool before = stepOf.contains(other.first) && (!stepOf.contains(question.first)
                        || stepOf.at(other.first) <= stepOf.at(question.first));
                    givenWell = givenWell || (named && before);
                    where += (where.empty() ? "" : "; ") + std::string("event ") + std::to_string(other.first) + " (\""
                        + other.second.title + "\", " + stepText(other.first) + (named ? "" : ", no hover name")
                        + ")";
                    break;
                }
            }

            const std::string asked = "event " + std::to_string(question.first) + " (\"" + question.second.title
                + "\", " + stepText(question.first) + ") asks for \"" + answer + "\"";

            if (!given)
            {
                findings.push_back({"question.answer", "warning", asked + ": no message, sign or status line of the "
                        "map gives it (NPC topics are not read)",
                    "Give the answer in a text the player meets before the question: a sign, a message of a thing "
                    "that has a hover name."});
            }
            else if (!givenWell)
            {
                findings.push_back({"question.answer", "warning", asked + ": given only by " + where
                        + ", which the player is not shown to meet before it with a name that invites a click",
                    "Give the answer by a thing with a hover name (a Sign, a Note) that the party reaches before "
                    "the question."});
            }
            else
            {
                findings.push_back({"question.answer", "info", asked + ": given by " + where, ""});
            }
        }
    }

    return findings;
}

std::vector<AuditFinding> auditRides(
    const LoadedMap &map, const std::string &flowJson, const CoplanarNames &names, const std::set<int> &traps)
{
    std::vector<AuditFinding> findings;

    if (!map.indoor || !map.state || flowJson.empty() || map.state->doors.empty())
    {
        return findings;
    }

    YAML::Node events;

    try
    {
        events = YAML::Load(flowJson);
    }
    catch (const YAML::Exception &)
    {
        return findings;
    }

    // The game's reach for a click (GameSettings' interaction depth) from the party's eye.
    constexpr double Reach = 512.0;
    constexpr double Eye = 160.0;
    const Game::IndoorMapData &indoor = *map.indoor;
    std::map<uint32_t, std::set<int>> eventsByDoor;

    for (const YAML::Node &event : events)
    {
        for (const YAML::Node &path : event["paths"])
        {
            for (const YAML::Node &effect : path["effects"])
            {
                if (effect.IsScalar() && effect.Scalar().starts_with("door "))
                {
                    eventsByDoor[static_cast<uint32_t>(std::stoul(effect.Scalar().substr(5)))].insert(
                        event["event"].as<int>());
                }
            }
        }
    }

    std::map<int, std::vector<uint32_t>> clickedFaces;

    for (size_t faceIndex = 0; faceIndex < indoor.faces.size(); ++faceIndex)
    {
        const Game::IndoorFace &face = indoor.faces[faceIndex];

        if (face.cogTriggered != 0 && !face.isPortal
            && Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Clickable))
        {
            clickedFaces[face.cogTriggered].push_back(static_cast<uint32_t>(faceIndex));
        }
    }

    // The two poses: as the map starts, and every moving part at the other end of its way.
    Game::EventRuntimeState moved;

    for (const Game::MapDeltaDoor &door : map.state->doors)
    {
        const bool startsOpen = door.state == static_cast<uint16_t>(Game::EvtMechanismState::Open)
            || door.state == static_cast<uint16_t>(Game::EvtMechanismState::Opening);
        Game::RuntimeMechanismState pose;
        pose.state = static_cast<uint16_t>(
            startsOpen ? Game::EvtMechanismState::Closed : Game::EvtMechanismState::Open);
        pose.currentDistance = startsOpen ? static_cast<float>(door.moveLength) : 0.0f;
        moved.mechanisms[door.doorId] = pose;
    }

    const std::array<std::vector<Game::IndoorVertex>, 2> poses = {
        Game::buildIndoorMechanismAdjustedVertices(indoor, &*map.state, nullptr),
        Game::buildIndoorMechanismAdjustedVertices(indoor, &*map.state, &moved)};
    using Point = std::array<double, 3>;
    const auto pointsOf = [&indoor](const std::vector<Game::IndoorVertex> &vertices, uint32_t faceIndex)
    {
        std::vector<Point> points;

        for (const uint16_t vertex : indoor.faces[faceIndex].vertexIndices)
        {
            if (vertex < vertices.size())
            {
                points.push_back({static_cast<double>(vertices[vertex].x), static_cast<double>(vertices[vertex].y),
                    static_cast<double>(vertices[vertex].z)});
            }
        }

        return points;
    };
    // Newell's normal, the way the face looks (as core/Coplanar reads it), not made unit.
    const auto normalOf = [](const std::vector<Point> &points)
    {
        Point normal = {};

        for (size_t index = 0; index < points.size(); ++index)
        {
            const Point &current = points[index];
            const Point &next = points[(index + 1) % points.size()];
            normal[0] += (current[1] - next[1]) * (current[2] + next[2]);
            normal[1] += (current[2] - next[2]) * (current[0] + next[0]);
            normal[2] += (current[0] - next[0]) * (current[1] + next[1]);
        }

        return normal;
    };
    const auto middleOf = [](const std::vector<Point> &points)
    {
        Point middle = {};

        for (const Point &point : points)
        {
            for (int axis = 0; axis < 3; ++axis)
            {
                middle[axis] += point[axis] / static_cast<double>(points.size());
            }
        }

        return middle;
    };

    const std::map<uint32_t, uint32_t> doorOf = doorOfFaces(&*map.state);
    // Whether the straight line from `from` to `to` passes through a drawn face other than `except` (the clicked
    // thing's own faces) on its way: a wall between a rider and a lever.
    const auto blocked = [&](const std::vector<Game::IndoorVertex> &vertices, const Point &from, const Point &to,
                             const std::set<uint32_t> &except)
    {
        const Point way = {to[0] - from[0], to[1] - from[1], to[2] - from[2]};

        for (size_t faceIndex = 0; faceIndex < indoor.faces.size(); ++faceIndex)
        {
            const Game::IndoorFace &face = indoor.faces[faceIndex];

            if (face.isPortal || Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Invisible)
                || except.contains(static_cast<uint32_t>(faceIndex)))
            {
                continue;
            }

            const std::vector<Point> points = pointsOf(vertices, static_cast<uint32_t>(faceIndex));

            if (points.size() < 3)
            {
                continue;
            }

            const Point normal = normalOf(points);
            const double across = normal[0] * way[0] + normal[1] * way[1] + normal[2] * way[2];

            if (std::abs(across) < 1.0e-9)
            {
                continue;
            }

            const double share = (normal[0] * (points[0][0] - from[0]) + normal[1] * (points[0][1] - from[1])
                + normal[2] * (points[0][2] - from[2])) / across;

            if (share <= 0.01 || share >= 0.99)
            {
                continue;
            }

            const Point hit = {from[0] + way[0] * share, from[1] + way[1] * share, from[2] + way[2] * share};
            // Inside the face: on the plane of its two widest axes.
            const int dropped =
                std::abs(normal[2]) >= std::abs(normal[0]) && std::abs(normal[2]) >= std::abs(normal[1]) ? 2
                : std::abs(normal[1]) >= std::abs(normal[0]) ? 1 : 0;
            const int u = dropped == 0 ? 1 : 0;
            const int v = dropped == 2 ? 1 : 2;
            bool inside = false;

            for (size_t index = 0, previous = points.size() - 1; index < points.size(); previous = index++)
            {
                const Point &a = points[index];
                const Point &b = points[previous];

                if ((a[v] > hit[v]) != (b[v] > hit[v])
                    && hit[u] < (b[u] - a[u]) * (hit[v] - a[v]) / (b[v] - a[v]) + a[u])
                {
                    inside = !inside;
                }
            }

            if (inside)
            {
                return true;
            }
        }

        return false;
    };
    // Level floors that are no moving part, by their height and plan, for whether a deck stops beside one.
    std::vector<std::pair<double, std::vector<Point>>> floors;

    for (size_t faceIndex = 0; faceIndex < indoor.faces.size(); ++faceIndex)
    {
        const std::vector<Point> points = pointsOf(poses[0], static_cast<uint32_t>(faceIndex));
        const Point normal = normalOf(points);
        const double length = std::sqrt(normal[0] * normal[0] + normal[1] * normal[1] + normal[2] * normal[2]);

        if (!indoor.faces[faceIndex].isPortal && !doorOf.contains(static_cast<uint32_t>(faceIndex))
            && points.size() >= 3 && length > 1.0 && normal[2] / length > 0.7)
        {
            floors.push_back({middleOf(points)[2], points});
        }
    }

    // Whether the deck stops with a floor beside it at its own height (within a step), so a party boards it there.
    const auto boardable = [&floors](const std::vector<Point> &deckPoints)
    {
        const auto near = [](const Point &point, const Point &a, const Point &b)
        {
            const double dx = b[0] - a[0];
            const double dy = b[1] - a[1];
            const double lengthSquared = dx * dx + dy * dy;
            const double share = lengthSquared < 1.0e-9 ? 0.0
                : std::clamp(((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / lengthSquared, 0.0, 1.0);
            const double ex = a[0] + dx * share - point[0];
            const double ey = a[1] + dy * share - point[1];
            return ex * ex + ey * ey <= 96.0 * 96.0;
        };
        const double deckHeight = deckPoints.empty() ? 0.0 : deckPoints[0][2];

        for (const std::pair<double, std::vector<Point>> &floor : floors)
        {
            if (std::abs(floor.first - deckHeight) > 48.0)
            {
                continue;
            }

            // A deck standing in a floor (a lift drawn level with it).
            for (const Point &corner : deckPoints)
            {
                bool inside = false;

                for (size_t index = 0, previous = floor.second.size() - 1; index < floor.second.size();
                     previous = index++)
                {
                    const Point &a = floor.second[index];
                    const Point &b = floor.second[previous];

                    if ((a[1] > corner[1]) != (b[1] > corner[1])
                        && corner[0] < (b[0] - a[0]) * (corner[1] - a[1]) / (b[1] - a[1]) + a[0])
                    {
                        inside = !inside;
                    }
                }

                if (inside)
                {
                    return true;
                }
            }

            for (size_t index = 0; index < floor.second.size(); ++index)
            {
                const Point &a = floor.second[index];
                const Point &b = floor.second[(index + 1) % floor.second.size()];

                for (size_t corner = 0; corner < deckPoints.size(); ++corner)
                {
                    if (near(deckPoints[corner], a, b)
                        || near(a, deckPoints[corner], deckPoints[(corner + 1) % deckPoints.size()]))
                    {
                        return true;
                    }
                }
            }
        }

        return false;
    };

    for (const Game::MapDeltaDoor &door : map.state->doors)
    {
        const std::map<uint32_t, std::set<int>>::const_iterator moving = eventsByDoor.find(door.doorId);

        // A ride carries the party (as the game does: up and down, or a slide whose mover says so) and travels further
        // than a button or a step.
        // (A trapdoor carries the party down once: no ride.)
        if (moving == eventsByDoor.end() || door.moveLength < 64 || traps.contains(static_cast<int>(door.doorId))
            || !Game::indoorDoorCarriesPartySupport(door, Game::findIndoorMoverDefinition(indoor, door.doorId)))
        {
            continue;
        }

        const std::set<uint16_t> movingVertices(door.vertexIds.begin(), door.vertexIds.end());

        const std::set<uint32_t> own(door.faceIds.begin(), door.faceIds.end());
        // Its deck: the widest level top among its faces, 64 or more across both ways.
        std::optional<uint32_t> deck;
        double deckArea = 0.0;

        for (const uint16_t faceIndex : door.faceIds)
        {
            if (faceIndex >= indoor.faces.size() || indoor.faces[faceIndex].isPortal)
            {
                continue;
            }

            const std::vector<Point> points = pointsOf(poses[0], faceIndex);
            const Point normal = normalOf(points);
            const double length = std::sqrt(normal[0] * normal[0] + normal[1] * normal[1] + normal[2] * normal[2]);
            // (The whole top moves: a bridge that stretches from its stub is walked, not ridden.)
            const bool whole = std::all_of(indoor.faces[faceIndex].vertexIndices.begin(),
                indoor.faces[faceIndex].vertexIndices.end(),
                [&movingVertices](uint16_t vertex) { return movingVertices.contains(vertex); });

            if (points.size() < 3 || length < 1.0 || normal[2] / length < 0.99 || !whole)
            {
                continue;
            }

            Point low = points[0];
            Point high = points[0];

            for (const Point &point : points)
            {
                for (int axis = 0; axis < 2; ++axis)
                {
                    low[axis] = std::min(low[axis], point[axis]);
                    high[axis] = std::max(high[axis], point[axis]);
                }
            }

            if (high[0] - low[0] >= 64.0 && high[1] - low[1] >= 64.0 && length / 2.0 > deckArea)
            {
                deck = faceIndex;
                deckArea = length / 2.0;
            }
        }

        // A ride stops with a floor beside its deck at both ends (a falling rock, a sinking slab are no rides).
        if (!deck || !boardable(pointsOf(poses[0], *deck)) || !boardable(pointsOf(poses[1], *deck)))
        {
            continue;
        }

        std::vector<uint32_t> switches;
        bool ownClick = false;

        for (const int eventId : moving->second)
        {
            const std::map<int, std::vector<uint32_t>>::const_iterator faces = clickedFaces.find(eventId);

            for (const uint32_t faceIndex : faces == clickedFaces.end() ? std::vector<uint32_t>() : faces->second)
            {
                ownClick = ownClick || own.contains(faceIndex);

                if (!own.contains(faceIndex))
                {
                    switches.push_back(faceIndex);
                }
            }
        }

        // Moved only by steps, timers or its own faces' clicks with nothing else: no switch is meant for riders.
        if (switches.empty())
        {
            continue;
        }

        std::vector<std::string> unserved;
        double nearestAway = 0.0;
        uint32_t nearestFace = 0;

        for (size_t pose = 0; pose < poses.size(); ++pose)
        {
            const std::vector<Point> deckPoints = pointsOf(poses[pose], *deck);
            const Point deckMiddle = middleOf(deckPoints);
            // Where a rider's eye can be: over the deck's middle and over each corner a body's width in from it.
            std::vector<Point> eyes = {{deckMiddle[0], deckMiddle[1], deckMiddle[2] + Eye}};

            for (const Point &corner : deckPoints)
            {
                const double dx = deckMiddle[0] - corner[0];
                const double dy = deckMiddle[1] - corner[1];
                const double inward = std::min(1.0, 32.0 / std::max(1.0, std::sqrt(dx * dx + dy * dy)));
                eyes.push_back({corner[0] + dx * inward, corner[1] + dy * inward, corner[2] + Eye});
            }

            bool served = false;
            double nearest = 1.0e12;
            uint32_t nearestHere = switches.front();

            for (const uint32_t faceIndex : switches)
            {
                const std::vector<Point> points = pointsOf(poses[pose], faceIndex);

                if (points.size() < 3)
                {
                    continue;
                }

                const Point middle = middleOf(points);
                const Point normal = normalOf(points);
                // (The clicked thing's own faces, all of its event's, do not hide it.)
                std::set<uint32_t> itself;

                for (const uint32_t other : switches)
                {
                    itself.insert(other);
                }

                for (const Point &eye : eyes)
                {
                    const double distance = std::sqrt((eye[0] - middle[0]) * (eye[0] - middle[0])
                        + (eye[1] - middle[1]) * (eye[1] - middle[1]) + (eye[2] - middle[2]) * (eye[2] - middle[2]));
                    const bool facing = (eye[0] - middle[0]) * normal[0] + (eye[1] - middle[1]) * normal[1]
                        + (eye[2] - middle[2]) * normal[2] > 0.0
                        && !blocked(poses[pose], eye, middle, itself);

                    if (facing && distance < nearest)
                    {
                        nearest = distance;
                        nearestHere = faceIndex;
                    }

                    served = served || (facing && distance < Reach);
                }
            }

            if (!served)
            {
                unserved.push_back(pose == 0 ? "where it starts" : "at the other end of its way");

                if (nearest > nearestAway && nearest < 1.0e11)
                {
                    nearestAway = nearest;
                    nearestFace = nearestHere;
                }
            }
        }

        if (unserved.empty())
        {
            continue;
        }

        const std::map<int, std::string>::const_iterator name = names.doors.find(static_cast<int>(door.doorId));
        const int switchEvent = indoor.faces[switches.front()].cogTriggered;
        const std::map<int, std::string>::const_iterator eventName = names.events.find(switchEvent);
        findings.push_back({"ride.no_switch", "warning",
            "door " + std::to_string(door.doorId) + (name == names.doors.end() ? "" : " (" + name->second + ")")
                + " carries the party on its top (face " + std::to_string(*deck) + "), and " + unserved.front()
                + (unserved.size() > 1 ? " and " + unserved.back() : "") + " none of the " + std::to_string(
                    switches.size()) + " clicked faces that move it (event " + std::to_string(switchEvent)
                + (eventName == names.events.end() ? "" : " " + eventName->second) + " ...) is within "
                + std::to_string(static_cast<int>(Reach)) + " of a rider's eye on the deck and facing him"
                + (nearestAway > 0.0 ? " (the nearest that faces the deck, face " + std::to_string(nearestFace)
                    + ", is " + std::to_string(std::lround(nearestAway)) + " away)" : " (none faces the deck)")
                + (ownClick ? "; its own faces run the event, which nothing tells a rider" : ""),
            "Put a switch at each stop on the riders' side, facing the deck within reach of its edge (XD-02's riders' "
            "levers beside each gate)"});
    }

    return findings;
}

std::vector<AuditFinding> auditSilentClicks(const LoadedMap &map, const std::string &flowJson)
{
    std::vector<AuditFinding> findings;

    if (!map.indoor || flowJson.empty())
    {
        return findings;
    }

    std::set<int> clicked;

    // (A face whose event runs when the party steps on it, without the clickable bit, is no click: the user's walk
    // through the Abandoned Temple, round seven.)
    for (const Game::IndoorFace &face : map.indoor->faces)
    {
        if (face.cogTriggered != 0 && !Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::IsPortal)
            && Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Clickable))
        {
            clicked.insert(face.cogTriggered);
        }
    }

    for (const Game::IndoorEntity &entity : map.indoor->entities)
    {
        if (entity.scriptEventId() != 0)
        {
            clicked.insert(entity.scriptEventId());
        }
    }

    YAML::Node events;

    try
    {
        events = YAML::Load(flowJson);
    }
    catch (const YAML::Exception &)
    {
        return findings;
    }

    // What a player sees happen (anything else changes only state: variables, bits).
    const auto seen = [](const std::string &effect)
    {
        for (const char *pWord : {"StatusText", "SimpleMessage", "SetMessage", "AskQuestion", "AskChoice", "door ",
                 "open chest", "GiveItem", "leave to", "teleport", "MoveToMap", "DamagePlayer", "SetTexture",
                 "SetSprite", "SummonMonsters", "SetLight", "CameraShake", "SetFacetBit", "SpeakNPC", "CastSpell",
                 "gold", "Gold", "PlaySound", "ShowMovie", "SetMonGroupBit", "Experience", "RemovePartyBuff"})
        {
            if (effect.find(pWord) != std::string::npos)
            {
                return true;
            }
        }

        return false;
    };

    for (const YAML::Node &event : events)
    {
        const int eventId = event["event"] ? event["event"].as<int>() : 0;

        if (!clicked.contains(eventId))
        {
            continue;
        }

        for (const YAML::Node &path : event["paths"])
        {
            bool visible = false;

            for (const YAML::Node &effect : path["effects"])
            {
                visible = visible || (effect.IsScalar() && seen(effect.Scalar()));
            }

            // A question's continuation that shows nothing is the answer refused: the player saw the question.
            const bool continuation = path["tests"].size() > 0 && path["tests"][0]["what"]
                && path["tests"][0]["what"].Scalar().starts_with("answered:");

            if (visible || continuation)
            {
                continue;
            }

            std::string tests;

            for (const YAML::Node &test : path["tests"])
            {
                tests += (tests.empty() ? "" : ", ") + std::string(test["taken"].Scalar() == "true" ? "" : "not ")
                    + test["what"].Scalar();
            }

            const std::string title = event["title"] ? event["title"].Scalar() : std::string();
            findings.push_back({"click.silent", "info", "event " + std::to_string(eventId) + " (\"" + title
                    + "\"): " + (tests.empty() ? std::string("always") : "when " + tests)
                    + ", a click shows nothing (no text, nothing moves or is given)",
                "Say why in the status bar on that branch (`locked_text`, `else_effects` with `text`), as the "
                "shipped maps' locked doors and spent things do."});
        }
    }

    return findings;
}

std::vector<AuditFinding> auditEntranceWindows(const LoadedMap &map)
{
    std::vector<AuditFinding> findings;
    const std::string &script = map.scriptText;
    const std::regex handlerPattern(R"re(RegisterEvent\((\d+),\s*(nil|"((?:[^"\\]|\\.)*)"),\s*function)re");
    // evt.MoveToMap(x, y, z, direction, look, speed, text, picture, "map.blv"[, {options}])
    const std::regex movePattern(
        R"re(evt\.MoveToMap\(([^")]*)"([^"]+\.[bB][lL][vV])"\s*(,\s*\{([^}]*)\})?\s*\))re");
    const std::regex yesNoPattern(
        R"re((evt\.AskQuestion\([^{]*\{[^}]*"(?:[Yy]es|[Yy]|[Nn]o)"[^}]*\})|)re"
        R"re((AskChoiceWithAnswerSteps\([\s\S]*?Answer\s*=\s*"(?:[Yy]es|[Nn]o)"))re");
    std::string ownMap = map.fileName;
    std::transform(ownMap.begin(), ownMap.end(), ownMap.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    std::vector<std::pair<size_t, std::smatch>> starts;

    for (std::sregex_iterator match(script.begin(), script.end(), handlerPattern), end; match != end; ++match)
    {
        starts.push_back({static_cast<size_t>(match->position()), *match});
    }

    for (size_t index = 0; index < starts.size(); ++index)
    {
        const size_t from = starts[index].first;
        const size_t to = index + 1 < starts.size() ? starts[index + 1].first : script.size();
        const std::string body = script.substr(from, to - from);
        const std::string eventText = "event " + starts[index].second[1].str() + " (\""
            + starts[index].second[3].str() + "\")";
        bool movesIntoDungeon = false;

        for (std::sregex_iterator move(body.begin(), body.end(), movePattern), end; move != end; ++move)
        {
            std::string target = (*move)[2].str();
            std::transform(target.begin(), target.end(), target.begin(),
                [](unsigned char character) { return static_cast<char>(std::tolower(character)); });

            if (target == ownMap)
            {
                continue;
            }

            movesIntoDungeon = true;
            std::vector<std::string> numbers;
            std::stringstream arguments((*move)[1].str());
            std::string argument;

            while (std::getline(arguments, argument, ','))
            {
                argument.erase(std::remove_if(argument.begin(), argument.end(),
                    [](unsigned char character) { return std::isspace(character) != 0; }), argument.end());

                if (!argument.empty())
                {
                    numbers.push_back(argument);
                }
            }

            const bool direct = (*move)[4].str().find("direct") != std::string::npos;
            const bool noWindow = numbers.size() >= 8 && numbers[6] == "0" && numbers[7] == "0";

            if (noWindow && !direct)
            {
                findings.push_back({"entrance.no_window", "warning", eventText + " moves into " + (*move)[2].str()
                        + " with no entrance window (text and picture 0)",
                    "Leave `screen` out (the studio writes the standard window, picture 1), or say `screen: none` "
                    "for a move that has decided already (a fall, a throw, an answered question)."});
            }
        }

        if (movesIntoDungeon && std::regex_search(body, yesNoPattern))
        {
            findings.push_back({"entrance.question", "error", eventText + " asks Yes or No before a move into a "
                    "dungeon: the entrance window asks (OK, Close)",
                "Drop the question; a line of its own goes into the world's trans.txt and the door's `screen: "
                "{text: <its row>}` (D-90)."});
        }
    }

    return findings;
}

std::vector<AuditFinding> auditCaveShape(const LoadedMap &map, const std::string &identityShape)
{
    std::vector<AuditFinding> findings;

    if (!map.indoor || (identityShape != "cave" && identityShape != "mine"))
    {
        return findings;
    }

    const CaveShape shape = caveShapeOf(*map.indoor);
    const CaveShapeTargets targets = caveShapeTargets();
    const auto percent = [](double share) { return std::to_string(static_cast<int>(std::lround(share * 100.0))); };
    const std::string what = "a " + identityShape + " (identity.shape) ";

    if (shape.floorUnevenShare < targets.floorUnevenShare)
    {
        findings.push_back({"identity.cave_shape", "warning", what + "with " + percent(shape.floorUnevenShare)
                + " % of its floor uneven (shipped caves " + percent(targets.floorUnevenShare) + " % or more)",
            "Slope the floors (`floor_points`, rubble ramps) of the natural rooms, as MM8's Dragon Cave and MM6's "
            "mines are laid (oymap metrics: cave_shape.rooms lists the flattest)."});
    }

    if (shape.ceilingSpread < targets.ceilingSpread)
    {
        findings.push_back({"identity.cave_shape", "warning", what + "whose ceilings vary by "
                + std::to_string(static_cast<int>(std::lround(shape.ceilingSpread))) + " on average (shipped caves "
                + std::to_string(static_cast<int>(std::lround(targets.ceilingSpread))) + " or more)",
            "Give the natural rooms vaulted, broken ceilings (`ceiling_points`, stalactites)."});
    }

    if (shape.wallRoughShare < targets.wallRoughShare)
    {
        findings.push_back({"identity.cave_shape", "warning", what + "with " + percent(shape.wallRoughShare)
                + " % of its wall area rough (shipped caves " + percent(targets.wallRoughShare) + " % or more)",
            "Draw the natural rooms with irregular outlines off the grid and `rough` walls."});
    }

    return findings;
}

std::vector<AuditFinding> auditVoid(const LoadedMap &map)
{
    std::vector<AuditFinding> findings;

    if (!map.outdoor || map.outdoor->voidCells.empty())
    {
        return findings;
    }

    const Game::OutdoorMapData &outdoor = *map.outdoor;
    const auto inVoid = [&outdoor](double x, double y)
    {
        return Game::isOutdoorVoidCell(outdoor, int(std::floor(Game::outdoorWorldToGridXFloat(outdoor, float(x)))),
            int(std::floor(Game::outdoorWorldToGridYFloat(outdoor, float(y)))));
    };
    const auto occupied = [&findings](const std::string &what, double x, double y)
    {
        findings.push_back({"void.occupied", "error", what + " stands over the void at (" + roundedUnits(x) + ", "
            + roundedUnits(y) + "): nothing but the hull, the falls and sounds belongs there",
            "Move it onto the land, or take that part out of the sketch's void."});
    };

    if (map.state)
    {
        for (size_t index = 0; index < map.state->actors.size(); ++index)
        {
            const Game::MapDeltaActor &actor = map.state->actors[index];

            if (inVoid(actor.x, actor.y))
            {
                occupied("actor " + std::to_string(index) + " (" + actor.name + ")", actor.x, actor.y);
            }
        }

        for (size_t index = 0; index < map.state->spriteObjects.size(); ++index)
        {
            const Game::MapDeltaSpriteObject &object = map.state->spriteObjects[index];

            if (inVoid(object.x, object.y))
            {
                occupied("item " + std::to_string(index), object.x, object.y);
            }
        }
    }

    for (size_t index = 0; index < outdoor.spawns.size(); ++index)
    {
        const Game::OutdoorSpawn &spawn = outdoor.spawns[index];

        if (inVoid(spawn.x, spawn.y))
        {
            occupied("encounter " + std::to_string(index), spawn.x, spawn.y);
        }
    }

    // Decorations (D-109): only the world's hull and the sand and lava falls hang over the void; ambient sounds are
    // no decorations.
    for (size_t index = 0; index < outdoor.entities.size(); ++index)
    {
        const Game::OutdoorEntity &entity = outdoor.entities[index];
        std::string name = entity.name;
        std::transform(name.begin(), name.end(), name.begin(),
            [](unsigned char character) { return static_cast<char>(std::tolower(character)); });

        if (inVoid(entity.x, entity.y) && !name.starts_with("xeen_hull") && name != "xeen_sandfall"
            && name != "xeen_lavafall")
        {
            occupied("the decoration " + std::to_string(index) + " (" + entity.name + ")", entity.x, entity.y);
        }
    }

    for (const Game::OutdoorBModel &model : outdoor.bmodels)
    {
        std::string name = model.name;
        std::transform(name.begin(), name.end(), name.begin(),
            [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
        const double x = 0.5 * (model.minX + model.maxX);
        const double y = 0.5 * (model.minY + model.maxY);

        // A decoration's hidden collision (`collision:<structure id>`, core/OutdoorDecorationCollision.h) stands
        // where its decoration does, which the decorations' rule above judges (the hull over the void is right).
        if (name.find("fall") == std::string::npos && !name.starts_with("collision:") && inVoid(x, y))
        {
            occupied("the model " + model.name, x, y);
        }
    }

    return findings;
}

// Props inside props or walls, and pick-ups hidden in them (F40, 2026-11-24): tools/xeen/check_prop_overlap.py.
namespace
{
namespace Overlap
{
// Overlap or wall depth that still reads as touching; an item's smallest pick half extent (game/items/
// WorldItemShape.cpp MinPickHalfExtent); an item this far in a wall is hidden; a gap narrower than this between two
// blockers, open at both ends, traps walkers; a prop whose base is within this of another's top stands on it.
constexpr double Tolerance = 8.0;
constexpr double ItemPick = 20.0;
constexpr double ItemWall = 10.0;
constexpr double Squeeze = 96.0;
constexpr double Stack = 12.0;
constexpr double Step = 24.0;
constexpr int Directions = 32;
constexpr double WallNormalZ = 0.7;
constexpr double Cell = 512.0;
// The outlines of PropModelShape: whole, lower body, middle.
constexpr size_t Whole = 0;
constexpr size_t Lower = 1;
constexpr size_t Middle = 2;
constexpr std::array<std::array<double, 2>, 3> Bands = {{{0.0, 1.0}, {0.12, 0.4}, {0.45, 0.75}}};
}

using PlanPolygon = std::vector<std::array<double, 2>>;

PlanPolygon convexHull(std::vector<std::array<double, 2>> points)
{
    std::sort(points.begin(), points.end());
    points.erase(std::unique(points.begin(), points.end()), points.end());

    if (points.size() <= 2)
    {
        return points;
    }

    const auto cross = [](const std::array<double, 2> &o, const std::array<double, 2> &a,
                           const std::array<double, 2> &b)
    {
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    };
    PlanPolygon hull;

    for (int pass = 0; pass < 2; ++pass)
    {
        const size_t start = hull.size();

        for (size_t index = 0; index < points.size(); ++index)
        {
            const std::array<double, 2> &point = pass == 0 ? points[index] : points[points.size() - 1 - index];

            while (hull.size() >= start + 2 && cross(hull[hull.size() - 2], hull.back(), point) <= 0.0)
            {
                hull.pop_back();
            }

            hull.push_back(point);
        }

        hull.pop_back();
    }

    return hull;
}

// game/maps/DecorationModelSet.cpp placementRandom.
double overlapPlacementRandom(int x, int y, uint32_t salt)
{
    uint32_t hash = (static_cast<uint32_t>(x) * 0x9e3779b1u) ^ (static_cast<uint32_t>(y) * 0x85ebca77u)
        ^ (salt * 0xc2b2ae3du);
    hash ^= hash >> 15;
    hash *= 0x2c1b3c6du;
    hash ^= hash >> 12;
    hash *= 0x297a2d39u;
    hash ^= hash >> 15;
    return static_cast<double>(hash & 0xffffffu) / static_cast<double>(0x1000000u);
}

PlanPolygon overlapCircle(double x, double y, double radius, int count = 16)
{
    PlanPolygon points;

    for (int index = 0; index < count; ++index)
    {
        const double angle = 2.0 * std::numbers::pi * index / count;
        points.push_back({x + radius * std::cos(angle), y + radius * std::sin(angle)});
    }

    return points;
}

// How far two convex plan polygons overlap (the least push that parts them); <= 0 when apart.
double separatingDepth(const PlanPolygon &a, const PlanPolygon &b)
{
    double best = 1.0e18;

    for (const PlanPolygon *pPolygon : {&a, &b})
    {
        const PlanPolygon &polygon = *pPolygon;

        for (size_t index = 0; index < polygon.size(); ++index)
        {
            const std::array<double, 2> &from = polygon[index];
            const std::array<double, 2> &to = polygon[(index + 1) % polygon.size()];
            double nx = to[1] - from[1];
            double ny = from[0] - to[0];
            const double length = std::hypot(nx, ny);

            if (length < 1.0e-9)
            {
                continue;
            }

            nx /= length;
            ny /= length;
            const auto span = [nx, ny](const PlanPolygon &points)
            {
                double low = 1.0e18;
                double high = -1.0e18;

                for (const std::array<double, 2> &point : points)
                {
                    low = std::min(low, point[0] * nx + point[1] * ny);
                    high = std::max(high, point[0] * nx + point[1] * ny);
                }

                return std::array<double, 2>{low, high};
            };
            const std::array<double, 2> spanA = span(a);
            const std::array<double, 2> spanB = span(b);
            const double overlap = std::min(spanA[1], spanB[1]) - std::max(spanA[0], spanB[0]);

            if (overlap <= 0.0)
            {
                return overlap;
            }

            best = std::min(best, overlap);
        }
    }

    return best;
}

bool planPointIn(const PlanPolygon &polygon, double x, double y)
{
    bool inside = false;

    for (size_t index = 0; index < polygon.size(); ++index)
    {
        const std::array<double, 2> &a = polygon[index];
        const std::array<double, 2> &b = polygon[(index + 1) % polygon.size()];

        if ((a[1] > y) != (b[1] > y) && x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
        {
            inside = !inside;
        }
    }

    return inside;
}

bool planPointOnEdge(const PlanPolygon &polygon, double x, double y, double tolerance)
{
    for (size_t index = 0; index < polygon.size(); ++index)
    {
        const std::array<double, 2> &a = polygon[index];
        const std::array<double, 2> &b = polygon[(index + 1) % polygon.size()];
        const double dx = b[0] - a[0];
        const double dy = b[1] - a[1];
        const double length = dx * dx + dy * dy;

        if (length == 0.0)
        {
            continue;
        }

        const double t = std::clamp(((x - a[0]) * dx + (y - a[1]) * dy) / length, 0.0, 1.0);

        if (std::pow(a[0] + t * dx - x, 2.0) + std::pow(a[1] + t * dy - y, 2.0) < tolerance * tolerance)
        {
            return true;
        }
    }

    return false;
}

// The upright faces a prop may stand in: no portals, floors, ceilings, door leaves or chests' faces.
struct OverlapWall
{
    std::vector<std::array<double, 3>> points;
    std::array<double, 3> normal = {};
    double distance = 0.0;
    std::array<double, 3> low = {};
    std::array<double, 3> high = {};
};

struct OverlapWalls
{
    std::vector<OverlapWall> walls;
    std::map<std::pair<int64_t, int64_t>, std::vector<size_t>> grid;

    static int64_t cell(double value)
    {
        return static_cast<int64_t>(std::floor(value / Overlap::Cell));
    }

    std::vector<const OverlapWall *> near(double x, double y, double reach) const
    {
        std::set<size_t> seen;
        std::vector<const OverlapWall *> found;

        for (int64_t gx = cell(x - reach); gx <= cell(x + reach); ++gx)
        {
            for (int64_t gy = cell(y - reach); gy <= cell(y + reach); ++gy)
            {
                const std::map<std::pair<int64_t, int64_t>, std::vector<size_t>>::const_iterator bucket =
                    grid.find({gx, gy});

                if (bucket == grid.end())
                {
                    continue;
                }

                for (const size_t index : bucket->second)
                {
                    if (seen.insert(index).second)
                    {
                        found.push_back(&walls[index]);
                    }
                }
            }
        }

        return found;
    }
};

// Along a level ray from (x, y, z): the distance to the first wall it meets within reach (1e18 when none).
double overlapRay(const std::vector<const OverlapWall *> &walls, double x, double y, double z, double dx, double dy,
    double reach)
{
    double best = 1.0e18;

    for (const OverlapWall *pWall : walls)
    {
        const OverlapWall &wall = *pWall;

        if (z < wall.low[2] || z > wall.high[2])
        {
            continue;
        }

        const double denominator = wall.normal[0] * dx + wall.normal[1] * dy;

        if (std::abs(denominator) < 1.0e-6)
        {
            continue;
        }

        const double t = -(wall.normal[0] * x + wall.normal[1] * y + wall.normal[2] * z + wall.distance) / denominator;

        if (t < -1.0e-3 || t > reach || t >= best)
        {
            continue;
        }

        // Inside the face: seen along its dominant axis.
        const std::array<double, 3> hit = {x + t * dx, y + t * dy, z};
        size_t dominant = 0;

        for (size_t axis = 1; axis < 3; ++axis)
        {
            dominant = std::abs(wall.normal[axis]) > std::abs(wall.normal[dominant]) ? axis : dominant;
        }

        const size_t first = dominant == 0 ? 1 : 0;
        const size_t second = dominant == 2 ? 1 : 2;
        PlanPolygon polygon;

        for (const std::array<double, 3> &point : wall.points)
        {
            polygon.push_back({point[first], point[second]});
        }

        if (planPointIn(polygon, hit[first], hit[second]) || planPointOnEdge(polygon, hit[first], hit[second], 0.5))
        {
            best = std::max(t, 0.0);
        }
    }

    return best;
}

struct ProfileRow
{
    double angle = 0.0;
    double extent = 0.0;
    double wall = 0.0;
};

// Per direction: the footprint's extent from its middle and the nearest wall at the worst of the given heights.
std::vector<ProfileRow> wallProfile(const OverlapWalls &walls, const PlanPolygon &polygon, double cx, double cy,
    const std::vector<double> &heights, double reachExtra = Overlap::Squeeze + 8.0)
{
    double reach = 0.0;

    for (const std::array<double, 2> &point : polygon)
    {
        reach = std::max(reach, std::hypot(point[0] - cx, point[1] - cy));
    }

    reach += reachExtra;
    const std::vector<const OverlapWall *> near = walls.near(cx, cy, reach);
    std::vector<ProfileRow> rows;

    for (int direction = 0; direction < Overlap::Directions; ++direction)
    {
        const double angle = 2.0 * std::numbers::pi * direction / Overlap::Directions;
        const double dx = std::cos(angle);
        const double dy = std::sin(angle);
        double extent = -1.0e18;

        for (const std::array<double, 2> &point : polygon)
        {
            extent = std::max(extent, (point[0] - cx) * dx + (point[1] - cy) * dy);
        }

        double hit = 1.0e18;

        for (const double z : heights)
        {
            hit = std::min(hit, overlapRay(near, cx, cy, z, dx, dy, extent + reachExtra));
        }

        rows.push_back({angle, extent, hit});
    }

    return rows;
}

struct OverlapProp
{
    std::string label;
    double x = 0.0;
    double y = 0.0;
    double z = 0.0;
    double top = 0.0;
    double radius = 0.0;
    std::array<PlanPolygon, 3> shapes;
    // "formation", "loose" or "solid".
    std::string propClass;
    bool chest = false;
};
}

std::optional<PropModelShape> readPropModelShape(const std::filesystem::path &glbPath)
{
    cgltf_options options = {};
    cgltf_data *pData = nullptr;
    const std::string path = glbPath.string();

    if (cgltf_parse_file(&options, path.c_str(), &pData) != cgltf_result_success)
    {
        return std::nullopt;
    }

    const std::unique_ptr<cgltf_data, decltype(&cgltf_free)> owned(pData, &cgltf_free);

    if (cgltf_load_buffers(&options, pData, path.c_str()) != cgltf_result_success)
    {
        return std::nullopt;
    }

    static const std::regex lodWords("_lod[0-9]");
    std::vector<std::array<double, 3>> points;

    for (size_t nodeIndex = 0; nodeIndex < pData->nodes_count; ++nodeIndex)
    {
        const cgltf_node &node = pData->nodes[nodeIndex];

        if (node.mesh == nullptr || std::regex_search(trimmedLower(std::string(node.mesh->name ? node.mesh->name : "")
                + (node.name ? node.name : "")), lodWords))
        {
            continue;
        }

        float matrix[16];
        cgltf_node_transform_world(&node, matrix);

        for (size_t primitiveIndex = 0; primitiveIndex < node.mesh->primitives_count; ++primitiveIndex)
        {
            const cgltf_primitive &primitive = node.mesh->primitives[primitiveIndex];

            for (size_t attributeIndex = 0; attributeIndex < primitive.attributes_count; ++attributeIndex)
            {
                const cgltf_attribute &attribute = primitive.attributes[attributeIndex];

                if (attribute.type != cgltf_attribute_type_position || attribute.data == nullptr)
                {
                    continue;
                }

                for (size_t vertex = 0; vertex < attribute.data->count; ++vertex)
                {
                    float local[3] = {0.0f, 0.0f, 0.0f};
                    cgltf_accessor_read_float(attribute.data, vertex, local, 3);
                    points.push_back({
                        double(matrix[0] * local[0] + matrix[4] * local[1] + matrix[8] * local[2] + matrix[12]),
                        double(matrix[1] * local[0] + matrix[5] * local[1] + matrix[9] * local[2] + matrix[13]),
                        double(matrix[2] * local[0] + matrix[6] * local[1] + matrix[10] * local[2] + matrix[14])});
                }
            }
        }
    }

    if (points.empty())
    {
        return std::nullopt;
    }

    double low = points.front()[1];
    double high = low;

    for (const std::array<double, 3> &point : points)
    {
        low = std::min(low, point[1]);
        high = std::max(high, point[1]);
    }

    PropModelShape shape;
    shape.height = high - low;
    const double height = std::max(shape.height, 1.0e-6);
    const auto rounded = [](double value)
    {
        return std::round(value * 100.0) / 100.0;
    };

    for (size_t band = 0; band < Overlap::Bands.size(); ++band)
    {
        std::vector<std::array<double, 2>> chosen;
        std::vector<std::array<double, 2>> all;

        for (const std::array<double, 3> &point : points)
        {
            // glTF -x is OpenYAMM x, glTF z is OpenYAMM y (gltfModelPlacement).
            const std::array<double, 2> plan = {rounded(-point[0]), rounded(point[2])};
            const double up = rounded((point[1] - low) / height);
            all.push_back(plan);

            if (up >= Overlap::Bands[band][0] && up <= Overlap::Bands[band][1])
            {
                chosen.push_back(plan);
            }
        }

        shape.outlines[band] = convexHull(chosen.size() >= 3 ? chosen : all);
    }

    return shape;
}

std::vector<AuditFinding> auditPropOverlap(const LoadedMap &map, const PropOverlapData &data,
    const std::string &flowJson, const std::set<int> &hanging)
{
    std::vector<AuditFinding> findings;

    if (!map.indoor)
    {
        return findings;
    }

    const Game::IndoorMapData &indoor = *map.indoor;
    const SupportWorld world = supportWorldOf(map);
    const DressingKinds kinds = readDressingKinds(data.decorationTableText);
    const std::vector<InteractiveThing> things = listInteractiveThings(map, flowJson, CoplanarNames());
    std::set<int> chestEvents;

    for (const InteractiveThing &thing : things)
    {
        if (thing.kind == "chest")
        {
            chestEvents.insert(thing.eventId);
        }
    }

    // The walls: upright faces that are no portal, door leaf or chest face.
    std::set<size_t> doorFaces;

    if (map.state)
    {
        for (const Game::MapDeltaDoor &door : map.state->doors)
        {
            doorFaces.insert(door.faceIds.begin(), door.faceIds.end());
        }
    }

    OverlapWalls walls;

    for (size_t faceIndex = 0; faceIndex < indoor.faces.size(); ++faceIndex)
    {
        const Game::IndoorFace &face = indoor.faces[faceIndex];

        if (face.isPortal || doorFaces.contains(faceIndex) || chestEvents.contains(face.cogTriggered)
            || face.vertexIndices.size() < 3)
        {
            continue;
        }

        OverlapWall wall;

        for (const uint16_t vertexIndex : face.vertexIndices)
        {
            if (vertexIndex < indoor.vertices.size())
            {
                const Game::IndoorVertex &vertex = indoor.vertices[vertexIndex];
                wall.points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
            }
        }

        std::array<double, 3> normal = {0.0, 0.0, 0.0};

        if (face.planeNormal)
        {
            normal = {double((*face.planeNormal)[0]), double((*face.planeNormal)[1]), double((*face.planeNormal)[2])};
        }
        else
        {
            for (size_t index = 0; index < wall.points.size(); ++index)
            {
                const std::array<double, 3> &a = wall.points[index];
                const std::array<double, 3> &b = wall.points[(index + 1) % wall.points.size()];
                normal[0] += (a[1] - b[1]) * (a[2] + b[2]);
                normal[1] += (a[2] - b[2]) * (a[0] + b[0]);
                normal[2] += (a[0] - b[0]) * (a[1] + b[1]);
            }
        }

        const double length = std::sqrt(normal[0] * normal[0] + normal[1] * normal[1] + normal[2] * normal[2]);

        if (wall.points.size() < 3 || length <= 0.0 || std::abs(normal[2] / length) >= Overlap::WallNormalZ)
        {
            continue;
        }

        wall.normal = {normal[0] / length, normal[1] / length, normal[2] / length};
        wall.distance = -(wall.normal[0] * wall.points[0][0] + wall.normal[1] * wall.points[0][1]
            + wall.normal[2] * wall.points[0][2]);
        wall.low = wall.points[0];
        wall.high = wall.points[0];

        for (const std::array<double, 3> &point : wall.points)
        {
            for (size_t axis = 0; axis < 3; ++axis)
            {
                wall.low[axis] = std::min(wall.low[axis], point[axis]);
                wall.high[axis] = std::max(wall.high[axis], point[axis]);
            }
        }

        const size_t index = walls.walls.size();
        walls.walls.push_back(std::move(wall));
        const OverlapWall &added = walls.walls.back();

        for (int64_t gx = OverlapWalls::cell(added.low[0]); gx <= OverlapWalls::cell(added.high[0]); ++gx)
        {
            for (int64_t gy = OverlapWalls::cell(added.low[1]); gy <= OverlapWalls::cell(added.high[1]); ++gy)
            {
                walls.grid[{gx, gy}].push_back(index);
            }
        }
    }

    // The model bindings of this map: the engine's, then the world's replacing them by name; in each file the last
    // entry for this map (`maps`) or for every map.
    const std::string mapFile = trimmedLower(map.fileName);
    std::map<std::string, YAML::Node> bindings;

    for (const std::string &text : data.bindingTexts)
    {
        YAML::Node document;

        try
        {
            document = YAML::Load(text);
        }
        catch (const YAML::Exception &)
        {
            continue;
        }

        std::map<std::string, YAML::Node> own;

        for (const YAML::Node &entry : document["decorations"])
        {
            if (!entry.IsMap() || !entry["name"])
            {
                continue;
            }

            if (const YAML::Node maps = entry["maps"])
            {
                bool here = false;

                for (const YAML::Node &mapName : maps)
                {
                    here = here || trimmedLower(mapName.Scalar()) == mapFile;
                }

                if (!here)
                {
                    continue;
                }
            }

            own[trimmedLower(entry["name"].Scalar())] = entry;
        }

        for (const std::pair<const std::string, YAML::Node> &entry : own)
        {
            bindings[entry.first] = entry.second;
        }
    }

    static const std::regex plantWords("tree|plant|bush|flower|fern|shrub|grass|reed|vine|lily|weed|cactus");
    static const std::regex formationWords("rock|boulder|stalag|stlmite|crystal|crys|geode|mushroom|mushrm");
    static const std::regex looseWords("heap|pile|bone|skull|skelet|dirt|straw|rubble|guano|muck|nest|ash|corpse"
        "|carcass|trash|debris|chaff|spoil|sklpl|dec05|dec29");
    std::map<std::string, std::optional<PropModelShape>> shapes;
    const auto at = [](double x, double y, double z)
    {
        return "[" + roundedUnits(x) + ", " + roundedUnits(y) + ", " + roundedUnits(z) + "]";
    };

    // The floor props.
    std::vector<OverlapProp> props;

    for (size_t entityIndex = 0; entityIndex < indoor.entities.size(); ++entityIndex)
    {
        const Game::IndoorEntity &entity = indoor.entities[entityIndex];

        if (hanging.contains(static_cast<int>(entityIndex)) || decorationHangs(entity.name))
        {
            continue;
        }

        const std::map<std::string, int>::const_iterator named = kinds.idByName.find(trimmedLower(entity.name));
        std::map<int, DressingKind>::const_iterator row =
            kinds.byId.find(named != kinds.idByName.end() ? named->second : entity.decorationListId);

        if (row == kinds.byId.end())
        {
            row = kinds.byId.find(entity.decorationListId);
        }

        if (row == kinds.byId.end() || !row->second.blocks || row->second.height <= 0.0)
        {
            continue;
        }

        const DressingKind &kind = row->second;
        const std::map<std::string, YAML::Node>::const_iterator bound = bindings.find(trimmedLower(kind.name));
        const YAML::Node binding = bound != bindings.end() ? bound->second : YAML::Node();
        std::string model;

        if (binding)
        {
            if ((binding["mount"] && binding["mount"].Scalar() == "wall") || binding["swing"])
            {
                continue;
            }

            model = binding["model"] ? binding["model"].Scalar() : std::string();
        }

        const std::string modelStem = std::filesystem::path(model).stem().string();
        const std::string words = trimmedLower(kind.name + " " + kind.hint + " " + modelStem);

        if (std::regex_search(words, plantWords))
        {
            continue;
        }

        OverlapProp prop;
        prop.propClass = std::regex_search(words, formationWords) ? "formation"
            : std::regex_search(words, looseWords) ? "loose" : "solid";
        prop.x = entity.x;
        prop.y = entity.y;
        prop.z = entity.z;
        prop.radius = kind.radius;
        double height = kind.height;
        const PlanPolygon circle = overlapCircle(prop.x, prop.y, kind.radius);
        prop.shapes = {circle, circle, circle};

        if (!model.empty() && data.readModel && binding["height"])
        {
            if (!shapes.contains(model))
            {
                shapes[model] = data.readModel(model);
            }

            const std::optional<PropModelShape> &shape = shapes[model];

            if (shape && shape->height > 0.0)
            {
                const double jitter = 1.0 + (binding["height_jitter"] ? binding["height_jitter"].as<double>() : 0.0)
                    * (2.0 * overlapPlacementRandom(entity.x, entity.y, 1) - 1.0);
                const double boundHeight = binding["height"].as<double>();
                const double scale = boundHeight / shape->height * jitter;
                const bool randomYaw = !binding["yaw"] || binding["yaw"].Scalar() == "random";
                const double yaw = (randomYaw ? overlapPlacementRandom(entity.x, entity.y, 2) * 2.0 * std::numbers::pi
                    : entity.facing * std::numbers::pi / 180.0)
                    + (binding["yaw_offset"] ? binding["yaw_offset"].as<double>() : 0.0);
                const double c = std::cos(yaw);
                const double s = std::sin(yaw);

                for (size_t band = 0; band < 3; ++band)
                {
                    if (shape->outlines[band].size() < 3)
                    {
                        continue;
                    }

                    PlanPolygon placed;

                    for (const std::array<double, 2> &point : shape->outlines[band])
                    {
                        placed.push_back({prop.x + scale * (point[0] * c - point[1] * s),
                            prop.y + scale * (point[0] * s + point[1] * c)});
                    }

                    prop.shapes[band] = placed;
                }

                height = boundHeight * jitter;
                prop.z += binding["z_offset"] ? binding["z_offset"].as<double>() : 0.0;
            }
        }

        prop.top = prop.z + height;
        prop.label = "decoration " + std::to_string(entityIndex) + " (" + entity.name + ", " + kind.name
            + (modelStem.empty() ? std::string() : ", " + modelStem) + ", radius " + roundedUnits(kind.radius) + ")"
            + " at " + at(entity.x, entity.y, entity.z);
        props.push_back(std::move(prop));
    }

    // Chests: the boxes of their clicked faces.
    for (const InteractiveThing &thing : things)
    {
        if (thing.kind != "chest")
        {
            continue;
        }

        std::array<double, 3> low = {1.0e18, 1.0e18, 1.0e18};
        std::array<double, 3> high = {-1.0e18, -1.0e18, -1.0e18};

        for (const Game::IndoorFace &face : indoor.faces)
        {
            if (face.cogTriggered != thing.eventId)
            {
                continue;
            }

            for (const uint16_t vertexIndex : face.vertexIndices)
            {
                if (vertexIndex < indoor.vertices.size())
                {
                    const Game::IndoorVertex &vertex = indoor.vertices[vertexIndex];
                    const std::array<double, 3> point = {double(vertex.x), double(vertex.y), double(vertex.z)};

                    for (size_t axis = 0; axis < 3; ++axis)
                    {
                        low[axis] = std::min(low[axis], point[axis]);
                        high[axis] = std::max(high[axis], point[axis]);
                    }
                }
            }
        }

        if (low[0] > high[0])
        {
            continue;
        }

        OverlapProp chest;
        const PlanPolygon box = {{low[0], low[1]}, {high[0], low[1]}, {high[0], high[1]}, {low[0], high[1]}};
        chest.label = "chest event " + std::to_string(thing.eventId) + " \"" + thing.title + "\"";
        chest.x = (low[0] + high[0]) / 2.0;
        chest.y = (low[1] + high[1]) / 2.0;
        chest.z = low[2];
        chest.top = high[2];
        chest.radius = 0.5 * std::max(high[0] - low[0], high[1] - low[1]);
        chest.shapes = {box, box, box};
        chest.propClass = "solid";
        chest.chest = true;
        props.push_back(std::move(chest));
    }

    // 1. Props inside props, and slots between two.
    for (size_t first = 0; first < props.size(); ++first)
    {
        for (size_t second = first + 1; second < props.size(); ++second)
        {
            const OverlapProp &a = props[first];
            const OverlapProp &b = props[second];
            const double distance = std::hypot(a.x - b.x, a.y - b.y);

            // Stacked (one stands on the other's top) or a composite (two decorations at one spot drawn as one).
            if ((a.chest && b.chest) || distance > 1024.0 || b.z >= a.top - Overlap::Stack
                || a.z >= b.top - Overlap::Stack || distance < 2.0)
            {
                continue;
            }

            const double depth = separatingDepth(a.shapes[Overlap::Lower], b.shapes[Overlap::Lower]);

            if (depth > Overlap::Tolerance)
            {
                const double collide = a.radius + b.radius - distance;
                const bool natural = a.propClass == "formation" && b.propClass == "formation";
                findings.push_back({"prop.overlap", natural ? "warning" : "error", a.label + " and " + b.label
                        + ": drawn " + roundedUnits(depth) + " into each other, centres " + roundedUnits(distance)
                        + " apart" + (collide > 0.0 ? ", collision cylinders " + roundedUnits(collide)
                            + " into each other" : std::string()),
                    "Move one of them clear of the other's drawn outline (its 3D model is wider than its radius)."});
                continue;
            }

            if (a.chest || b.chest)
            {
                continue;
            }

            const double gap = distance - a.radius - b.radius;

            if (gap < 1.0 || gap >= Overlap::Squeeze)
            {
                continue;
            }

            // Open at both ends: across the gap's middle, sideways, a floor at the same height and no wall or prop.
            const double mx = a.x + (b.x - a.x) * (a.radius + gap / 2.0) / distance;
            const double my = a.y + (b.y - a.y) * (a.radius + gap / 2.0) / distance;
            const double base = std::max(a.z, b.z);
            const double ux = -(b.y - a.y) / distance;
            const double uy = (b.x - a.x) / distance;
            const double reach = std::max(a.radius, b.radius) + 128.0;
            bool openEnds = true;

            for (const double sign : {1.0, -1.0})
            {
                const double ex = mx + sign * ux * reach;
                const double ey = my + sign * uy * reach;
                const std::optional<double> ground = supportUnder(world, ex, ey, base);
                bool blocked = !ground || std::abs(*ground - base) > Overlap::Step
                    || supportWallBetween(world, {mx, my}, {ex, ey}, base);

                for (size_t other = 0; other < props.size() && !blocked; ++other)
                {
                    blocked = other != first && other != second
                        && planPointIn(props[other].shapes[Overlap::Whole], ex, ey);
                }

                openEnds = openEnds && !blocked;
            }

            if (openEnds)
            {
                findings.push_back({"prop.squeeze", "warning", a.label + " and " + b.label + " leave a gap of "
                        + roundedUnits(gap) + " between their collision cylinders, open at both ends",
                    "Close the gap (stand them together) or open it to 96 or more, so nothing tries a slot it does "
                    "not fit."});
            }
        }
    }

    // 2. Props in walls.
    for (const OverlapProp &prop : props)
    {
        if (prop.chest)
        {
            continue;
        }

        const std::optional<double> ground = supportUnder(world, prop.x, prop.y, prop.z);

        if (!ground)
        {
            findings.push_back({"prop.wall", "error", prop.label + " has no floor under its middle within "
                    + roundedUnits(Overlap::Step) + " (in the rock or over a hole)",
                "Move it onto the floor of its room."});
            continue;
        }

        const double height = prop.top - prop.z;
        std::vector<ProfileRow> rows;

        for (const size_t band : {Overlap::Lower, Overlap::Middle})
        {
            const double z = prop.z + std::max(8.0, height * (Overlap::Bands[band][0] + Overlap::Bands[band][1]) / 2.0);
            const std::vector<ProfileRow> bandRows = wallProfile(walls, prop.shapes[band], prop.x, prop.y, {z});
            rows.insert(rows.end(), bandRows.begin(), bandRows.end());
        }

        const ProfileRow &worst = *std::max_element(rows.begin(), rows.end(),
            [](const ProfileRow &one, const ProfileRow &other)
            {
                return one.extent - one.wall < other.extent - other.wall;
            });
        const double depth = worst.extent - worst.wall;

        if (depth > Overlap::Tolerance)
        {
            const bool loose = prop.propClass != "solid" && depth <= 0.5 * worst.extent;
            findings.push_back({"prop.wall", loose ? "warning" : "error", prop.label + " reaches "
                    + roundedUnits(depth) + " into a wall (towards " + roundedUnits(worst.angle * 180.0 / std::numbers::pi)
                    + " degrees; its drawn outline " + roundedUnits(worst.extent) + " from its middle, the wall "
                    + roundedUnits(worst.wall) + ")",
                "Move it out from the wall by at least that much (its 3D model is drawn wider than its radius)."});
        }
    }

    // 3. Items: the scene's sprite objects that are no missiles, and the treasure spawns.
    struct GroundItem
    {
        std::string what;
        double x = 0.0;
        double y = 0.0;
        double z = 0.0;
    };

    std::vector<GroundItem> items;

    if (map.state)
    {
        for (size_t index = 0; index < map.state->spriteObjects.size(); ++index)
        {
            const Game::MapDeltaSpriteObject &object = map.state->spriteObjects[index];

            if (object.spellId != 0 || (object.attributes & 0x4) != 0)
            {
                continue;
            }

            items.push_back({"sprite object " + std::to_string(index) + " (object "
                    + std::to_string(object.objectDescriptionId) + ")", double(object.x), double(object.y),
                double(object.z)});
        }
    }

    for (size_t index = 0; index < indoor.spawns.size(); ++index)
    {
        const Game::IndoorSpawn &spawn = indoor.spawns[index];

        if (spawn.typeId == 2)
        {
            items.push_back({"treasure spawn " + std::to_string(index) + " (level " + std::to_string(spawn.index) + ")",
                double(spawn.x), double(spawn.y), double(spawn.z)});
        }
    }

    for (const GroundItem &item : items)
    {
        const std::string where = item.what + " at " + at(item.x, item.y, item.z);
        const std::optional<double> ground = supportUnder(world, item.x, item.y, item.z + 8.0);
        const double lying = ground.value_or(item.z);
        bool judged = false;

        for (const OverlapProp &prop : props)
        {
            if (lying < prop.z - Overlap::Step || lying >= prop.top - 4.0)
            {
                continue;
            }

            const double distance = std::hypot(item.x - prop.x, item.y - prop.y);
            const bool inside = planPointIn(prop.shapes[Overlap::Whole], item.x, item.y);

            if (inside || distance < prop.radius + Overlap::ItemPick)
            {
                findings.push_back({"item.hidden", inside ? "error" : "warning", where + " lies "
                        + (inside ? "inside the drawn outline of " : "against the collision cylinder of ") + prop.label
                        + ": " + roundedUnits(distance) + " from its middle",
                    "Move the item clear of the prop, where the party sees it and can step up to it."});
                judged = true;
                break;
            }
        }

        if (judged)
        {
            continue;
        }

        if (!ground)
        {
            findings.push_back({"item.hidden", "error", where + " has no floor under it (in the rock)",
                "Move the item onto the floor of its room."});
            continue;
        }

        const std::vector<ProfileRow> rows =
            wallProfile(walls, overlapCircle(item.x, item.y, Overlap::ItemPick, 8), item.x, item.y, {lying + 12.0}, 16.0);
        double depth = -1.0e18;

        for (const ProfileRow &row : rows)
        {
            depth = std::max(depth, row.extent - row.wall);
        }

        if (depth > Overlap::ItemWall)
        {
            findings.push_back({"item.hidden", "error", where + " lies " + roundedUnits(depth) + " into a wall",
                "Move the item out of the wall."});
        }
    }

    return findings;
}

// The map finishing checks (Audit.h auditFinishing; docs/modding/MAP_FINISHING.md).
namespace
{
namespace Finish
{
// A base this near the floor under it stands on it (the game's step).
constexpr double OnFloor = 24.0;
// A decoration's base deeper than this under its floor is sunk; the floor cuts off half its height and at least
// SunkCut: an error.
constexpr double Sunk = 16.0;
constexpr double SunkCut = 24.0;
// An item more than this under its floor is half hidden in it (the game only ever lowers a resting item).
constexpr double ItemSunk = 16.0;
// Trees, rocks and plants stand sunk by design (on slopes, roots in the ground): only deeper than this is sunk.
constexpr double NaturalSunk = 96.0;
// How far over a base the sunk checks look for the floor that buries it.
constexpr double SunkReach = 128.0;
constexpr double Floating = 24.0;
// A model's base: its vertices this near its lowest, judged against the land at them and every FootprintSpacing along
// the edges between them. Sunk past a foundation: the land more than FootprintSunk over the base (Map Studio's
// buildings go 128 into the ground, `foundation`, and a course more is buried wall); in the air: the base more than
// FootprintAir over the land's highest corner there.
constexpr double FootprintBase = 8.0;
constexpr double FootprintSpacing = 256.0;
constexpr double FootprintSunk = 192.0;
constexpr double FootprintAir = 32.0;
constexpr double MonsterAir = 64.0;
constexpr double MonsterWall = 16.0;
// A passage is open this far past the prop's radius both ways along it.
constexpr double PassageLength = 96.0;
// A hallway: a passage under this wide across the prop, at least twice as long as wide.
constexpr double Hallway = 400.0;
// A passage's walls run on at least this far ahead of and behind a prop in it.
constexpr double PassageRun = 128.0;
// A torch or a lantern whose collision circle comes this near a wall hangs on it.
constexpr double OnWall = 24.0;
// In front of a doorway's span (its foot between the opening's ends), at its level.
constexpr double DoorwayFront = 128.0;
constexpr double DoorwayLevel = 56.0;
// The body the in-geometry check gives a spawn point (its own radius is the area its monsters fill).
constexpr double SpawnBody = 32.0;
constexpr double OverlapDepth = 8.0;
// The rays across a passage run this high over the prop's base (the party's body).
constexpr double BodyProbe = 40.0;
// A passage's walls stand at least this high over its floor (a trench's or a hearth's low sides make none).
constexpr double WallProbe = 128.0;
constexpr int Directions = 16;
}

// A blocking decoration's collision cylinder: an obstacle of the finishing checks' level rays.
struct FinishCircle
{
    size_t entity = 0;
    double x = 0.0;
    double y = 0.0;
    double radius = 0.0;
    double low = 0.0;
    double high = 0.0;
};

// Along a level ray from (x, y) at height z: the distance to the first cylinder it meets (1e18 when none), the
// entity `skip` (the prop itself) left out.
double circleRay(const std::vector<const FinishCircle *> &circles, size_t skip, double x, double y, double z,
    double dx, double dy)
{
    double best = 1.0e18;

    for (const FinishCircle *pCircle : circles)
    {
        const FinishCircle &circle = *pCircle;

        if (circle.entity == skip || z < circle.low || z > circle.high)
        {
            continue;
        }

        const double ox = circle.x - x;
        const double oy = circle.y - y;
        const double ahead = ox * dx + oy * dy;
        const double across = ox * dy - oy * dx;

        if (ahead <= 0.0 || std::abs(across) >= circle.radius)
        {
            continue;
        }

        best = std::min(best, std::max(0.0, ahead - std::sqrt(circle.radius * circle.radius - across * across)));
    }

    return best;
}

// The walls of the finishing checks: indoors the upright faces that are no portal, no door leaf (doors count as
// open) and no unseen face the party walks through; outdoors the models' upright faces.
// The walls the finishing rules meet: the map's faces, and outdoors the placed collision meshes of decorations solid by
// one (decorationFaces).
OverlapWalls finishingWalls(const LoadedMap &map, const std::vector<Game::OutdoorFaceGeometryData> &decorationFaces)
{
    OverlapWalls walls;
    const auto add = [&walls](std::vector<std::array<double, 3>> points, const std::array<double, 3> &normal)
    {
        const double length = std::sqrt(normal[0] * normal[0] + normal[1] * normal[1] + normal[2] * normal[2]);

        if (points.size() < 3 || length <= 0.0 || std::abs(normal[2] / length) >= Overlap::WallNormalZ)
        {
            return;
        }

        OverlapWall wall;
        wall.points = std::move(points);
        wall.normal = {normal[0] / length, normal[1] / length, normal[2] / length};
        wall.distance = -(wall.normal[0] * wall.points[0][0] + wall.normal[1] * wall.points[0][1]
            + wall.normal[2] * wall.points[0][2]);
        wall.low = wall.points[0];
        wall.high = wall.points[0];

        for (const std::array<double, 3> &point : wall.points)
        {
            for (size_t axis = 0; axis < 3; ++axis)
            {
                wall.low[axis] = std::min(wall.low[axis], point[axis]);
                wall.high[axis] = std::max(wall.high[axis], point[axis]);
            }
        }

        const size_t index = walls.walls.size();
        walls.walls.push_back(std::move(wall));
        const OverlapWall &added = walls.walls.back();

        for (int64_t gx = OverlapWalls::cell(added.low[0]); gx <= OverlapWalls::cell(added.high[0]); ++gx)
        {
            for (int64_t gy = OverlapWalls::cell(added.low[1]); gy <= OverlapWalls::cell(added.high[1]); ++gy)
            {
                walls.grid[{gx, gy}].push_back(index);
            }
        }
    };

    if (map.indoor)
    {
        const Game::IndoorMapData &indoor = *map.indoor;
        std::set<size_t> doorFaces;

        if (map.state)
        {
            for (const Game::MapDeltaDoor &door : map.state->doors)
            {
                doorFaces.insert(door.faceIds.begin(), door.faceIds.end());
            }
        }

        for (size_t faceIndex = 0; faceIndex < indoor.faces.size(); ++faceIndex)
        {
            const Game::IndoorFace &face = indoor.faces[faceIndex];

            if (face.isPortal || Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::IsPortal)
                || doorFaces.contains(faceIndex)
                || (Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Invisible)
                    && Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Untouchable)))
            {
                continue;
            }

            std::vector<std::array<double, 3>> points;

            for (const uint16_t vertexIndex : face.vertexIndices)
            {
                if (vertexIndex < indoor.vertices.size())
                {
                    const Game::IndoorVertex &vertex = indoor.vertices[vertexIndex];
                    points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
                }
            }

            std::array<double, 3> normal = {0.0, 0.0, 0.0};

            if (face.planeNormal)
            {
                normal = {double((*face.planeNormal)[0]), double((*face.planeNormal)[1]),
                    double((*face.planeNormal)[2])};
            }
            else
            {
                for (size_t index = 0; index < points.size(); ++index)
                {
                    const std::array<double, 3> &a = points[index];
                    const std::array<double, 3> &b = points[(index + 1) % points.size()];
                    normal[0] += (a[1] - b[1]) * (a[2] + b[2]);
                    normal[1] += (a[2] - b[2]) * (a[0] + b[0]);
                    normal[2] += (a[0] - b[0]) * (a[1] + b[1]);
                }
            }

            add(std::move(points), normal);
        }
    }
    else if (map.outdoor)
    {
        for (const Game::OutdoorBModel &model : map.outdoor->bmodels)
        {
            for (const Game::OutdoorBModelFace &face : model.faces)
            {
                std::vector<std::array<double, 3>> points;

                for (const uint16_t vertexIndex : face.vertexIndices)
                {
                    if (vertexIndex < model.vertices.size())
                    {
                        const Game::OutdoorBModelVertex &vertex = model.vertices[vertexIndex];
                        points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
                    }
                }

                add(std::move(points),
                    {double(face.planeNormalX), double(face.planeNormalY), double(face.planeNormalZ)});
            }
        }

        for (const Game::OutdoorFaceGeometryData &face : decorationFaces)
        {
            std::vector<std::array<double, 3>> points;

            for (const bx::Vec3 &vertex : face.vertices)
            {
                points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
            }

            add(std::move(points), {double(face.normal.x), double(face.normal.y), double(face.normal.z)});
        }
    }

    return walls;
}

// Every floor or top at (x, y) as the support rules take them, and outdoors the ground.
std::vector<double> floorsAt(const SupportWorld &world, double x, double y)
{
    std::vector<double> heights;

    if (world.pOutdoor != nullptr)
    {
        heights.push_back(Game::outdoorNativeTerrainHeight(*world.pOutdoor,
            Game::outdoorWorldToGridXFloat(*world.pOutdoor, float(x)),
            Game::outdoorWorldToGridYFloat(*world.pOutdoor, float(y))));
    }

    const std::map<std::pair<int64_t, int64_t>, std::vector<size_t>>::const_iterator cell =
        world.grid.find({supportCell(x), supportCell(y)});

    if (cell == world.grid.end())
    {
        return heights;
    }

    for (const size_t index : cell->second)
    {
        const SupportFace &face = world.faces[index];

        if (!face.floor || x < face.low[0] - 0.5 || x > face.high[0] + 0.5 || y < face.low[1] - 0.5
            || y > face.high[1] + 0.5 || !insidePlan(face.points, x, y))
        {
            continue;
        }

        heights.push_back(-(face.normal[0] * x + face.normal[1] * y + face.distance) / face.normal[2]);
    }

    return heights;
}

// How far a base at z lies under the floor: the nearest floor over it within SunkReach, when that is nearer than any
// floor under it (else it floats over a lower floor, under an upper one). 0 when it is not sunk by more than
// `tolerance`.
double sunkDepth(const std::vector<double> &floors, double z, double tolerance)
{
    double over = 1.0e18;
    double under = 1.0e18;

    for (const double height : floors)
    {
        if (height >= z - Finish::OnFloor && height <= z + tolerance)
        {
            return 0.0;
        }

        if (height > z + tolerance && height <= z + Finish::SunkReach)
        {
            over = std::min(over, height - z);
        }
        else if (height < z)
        {
            under = std::min(under, z - height);
        }
    }

    return over < 1.0e17 && over < under ? over : 0.0;
}

// What a map's cell holds by world position (core/OutdoorGround's outdoorCellKinds, laid out as distanceToRoad reads
// them); 0 (land) off the map or without kinds.
uint8_t cellKindAt(const std::vector<uint8_t> &cellKinds, double x, double y)
{
    const int cells = static_cast<int>(std::lround(std::sqrt(static_cast<double>(cellKinds.size()))));
    const int half = cells / 2;
    const int cellX = static_cast<int>(std::floor(x / Game::OutdoorMapData::TerrainTileSize)) + half;
    const int cellY = half - static_cast<int>(std::ceil(y / Game::OutdoorMapData::TerrainTileSize));

    if (cells <= 0 || cellX < 0 || cellY < 0 || cellX >= cells || cellY >= cells)
    {
        return 0;
    }

    return cellKinds[size_t(cellY) * size_t(cells) + size_t(cellX)];
}

// A placed decoration as the finishing checks read it, indoors or outdoors.
struct FinishDecoration
{
    size_t entity = 0;
    std::string name;
    const DressingKind *pKind = nullptr;
    double x = 0.0;
    double y = 0.0;
    double z = 0.0;
    bool hangs = false;
    bool hasEvent = false;
    // Solid by its collision mesh (FinishingData::meshDecorations), not by its cylinder.
    bool meshCollision = false;
    // The floor under its middle (the support rules' supportUnder), when there is one.
    std::optional<double> under;
    std::string object;
    std::string label;
};
}

std::vector<AuditFinding> auditFinishing(const LoadedMap &map, const FinishingData &data)
{
    std::vector<AuditFinding> findings;

    if (!map.indoor && !map.outdoor)
    {
        return findings;
    }

    const bool outdoors = map.outdoor.has_value();
    const DressingKinds kinds = readDressingKinds(data.decorationTableText);
    const SupportWorld world = supportWorldOf(map);
    // Outdoors, the placed collision meshes of the decorations solid by one, as the game places them.
    std::vector<Game::OutdoorFaceGeometryData> decorationFaces;
    std::set<size_t> meshEntities;

    for (size_t entityIndex = 0; outdoors && !data.meshDecorations.empty()
         && entityIndex < map.outdoor->entities.size(); ++entityIndex)
    {
        const Game::OutdoorEntity &entity = map.outdoor->entities[entityIndex];
        const std::map<std::string, int>::const_iterator named = kinds.idByName.find(trimmedLower(entity.name));
        std::map<int, DressingKind>::const_iterator row =
            kinds.byId.find(named != kinds.idByName.end() ? named->second : entity.decorationListId);

        if (row == kinds.byId.end())
        {
            row = kinds.byId.find(entity.decorationListId);
        }

        const std::map<std::string, FinishingMeshDecoration>::const_iterator mesh = row == kinds.byId.end()
            ? data.meshDecorations.end() : data.meshDecorations.find(trimmedLower(row->second.name));

        if (mesh == data.meshDecorations.end())
        {
            continue;
        }

        const Game::DecorationCollisionMesh &collision = mesh->second.mesh;
        Game::appendOutdoorDecorationMeshFaces(collision,
            Game::decorationGroundPlacement(mesh->second.placement, collision.drawnHigh - collision.drawnLow, entity.x,
                entity.y, float(entity.z), entity.facing),
            entityIndex, row->second.name, decorationFaces);
        meshEntities.insert(entityIndex);
    }

    const OverlapWalls walls = finishingWalls(map, decorationFaces);
    const double partyWidth = 2.0 * double(WalkParty().radius);
    static const std::regex naturalWords("tree|\\brock|boulder|basalt|stalag|stlmite|crag|plant|bush|flower|fern"
        "|shrub|grass|reed|mushroom|mushrm|weed|cactus|vine|lily|stump|log\\b|crystal|geode");
    static const std::regex looseWords("heap|pile|bone|skull|skelet|dirt|straw|rubble|guano|muck|nest|ash\\b|corpse"
        "|carcass|trash|debris|chaff|spoil|sklpl");
    static const std::regex waterWords("lily|reed|seaweed|kelp|coral|buoy|boat|ship|swan|duck|fish|water");
    static const std::regex fireWords("brazi|brzier|flamb|campfire|camp fire|cmpfyr|ckfyr|fire(?!wood)|beacon|pyre"
        "|candelab|cndlab|candle stick|torch|lantern");
    static const std::regex mountedWords("torch|lantern");
    const auto at = [](double x, double y, double z)
    {
        return " at [" + roundedUnits(x) + ", " + roundedUnits(y) + ", " + roundedUnits(z) + "]";
    };
    const auto add = [&findings](const std::string &code, const std::string &severity, const std::string &object,
        const std::string &message, const std::string &hint)
    {
        AuditFinding finding{code, severity, message, hint};
        finding.object = object;
        findings.push_back(std::move(finding));
    };

    // The decorations.
    std::vector<FinishDecoration> decorations;
    const size_t entityCount = outdoors ? map.outdoor->entities.size() : map.indoor->entities.size();

    for (size_t entityIndex = 0; entityIndex < entityCount; ++entityIndex)
    {
        FinishDecoration decoration;
        decoration.entity = entityIndex;
        int listId = 0;

        if (outdoors)
        {
            const Game::OutdoorEntity &entity = map.outdoor->entities[entityIndex];
            decoration.name = entity.name;
            listId = entity.decorationListId;
            decoration.x = entity.x;
            decoration.y = entity.y;
            decoration.z = entity.z;
            decoration.hasEvent = entity.eventIdPrimary != 0 || entity.eventIdSecondary != 0;
        }
        else
        {
            const Game::IndoorEntity &entity = map.indoor->entities[entityIndex];
            decoration.name = entity.name;
            listId = entity.decorationListId;
            decoration.x = entity.x;
            decoration.y = entity.y;
            decoration.z = entity.z;
            decoration.hasEvent = entity.eventIdPrimary != 0 || entity.eventIdSecondary != 0;
        }

        // The row by its name, else by its number (as the game resolves a placed decoration).
        const std::map<std::string, int>::const_iterator named = kinds.idByName.find(trimmedLower(decoration.name));
        std::map<int, DressingKind>::const_iterator row =
            kinds.byId.find(named != kinds.idByName.end() ? named->second : listId);

        if (row == kinds.byId.end())
        {
            row = kinds.byId.find(listId);
        }

        if (row == kinds.byId.end() || !row->second.drawn || decoration.name.find("Party Start") == 0)
        {
            continue;
        }

        decoration.pKind = &row->second;
        decoration.meshCollision = meshEntities.contains(entityIndex);
        decoration.hangs = data.hanging.contains(static_cast<int>(entityIndex)) || decorationHangs(decoration.name)
            || decorationHangs(row->second.hint);
        decoration.under = supportUnder(world, decoration.x, decoration.y, decoration.z);
        const std::map<int, std::string>::const_iterator id = data.decorationIds.find(static_cast<int>(entityIndex));
        decoration.object = id != data.decorationIds.end() ? id->second : "decoration " + std::to_string(entityIndex);
        decoration.label = "decoration " + std::to_string(entityIndex)
            + (id != data.decorationIds.end() ? " " + id->second : std::string()) + " (" + decoration.name + ", "
            + row->second.hint + ", radius " + roundedUnits(row->second.radius) + ")"
            + at(decoration.x, decoration.y, decoration.z);
        decorations.push_back(std::move(decoration));
    }

    const auto words = [](const DressingKind &kind)
    {
        return trimmedLower(kind.name + " " + kind.hint);
    };
    const auto onFloor = [](const FinishDecoration &decoration)
    {
        return decoration.under && decoration.z - *decoration.under <= Finish::OnFloor;
    };

    // Outdoors the land is drawn smoothed (native only under the props the game reads as standing on it), anywhere
    // between the lowest and the highest corner of its native cell: a base in that band is on the drawn land.
    const auto landBand = [&](double x, double y) -> std::pair<double, double>
    {
        const float gridX = std::floor(Game::outdoorWorldToGridXFloat(*map.outdoor, float(x)));
        const float gridY = std::floor(Game::outdoorWorldToGridYFloat(*map.outdoor, float(y)));
        double low = 1.0e18;
        double high = -1.0e18;

        for (const std::pair<float, float> corner :
            {std::pair(gridX, gridY), std::pair(gridX + 1, gridY), std::pair(gridX, gridY + 1),
                std::pair(gridX + 1, gridY + 1)})
        {
            const double height = Game::outdoorNativeTerrainHeight(*map.outdoor, corner.first, corner.second);
            low = std::min(low, height);
            high = std::max(high, height);
        }

        return {low, high};
    };
    // How far a base at z lies under the floor or the land, with the land's band outdoors (0 when not sunk).
    const auto sunkAt = [&](double x, double y, double z, double tolerance)
    {
        const double depth = sunkDepth(floorsAt(world, x, y), z, tolerance);

        if (!outdoors || depth <= 0.0)
        {
            return depth;
        }

        const double underLand = landBand(x, y).first - z;
        return underLand > tolerance ? std::min(depth, underLand) : 0.0;
    };

    // 1. Sunk and floating decorations.
    for (const FinishDecoration &decoration : decorations)
    {
        const DressingKind &kind = *decoration.pKind;

        if (decoration.hangs)
        {
            continue;
        }

        const double height = std::max(kind.height, 32.0);
        const std::string kindWords = words(kind);
        const bool natural = std::regex_search(kindWords, naturalWords) || std::regex_search(kindWords, looseWords);
        const double depth =
            sunkAt(decoration.x, decoration.y, decoration.z, natural ? Finish::NaturalSunk : Finish::Sunk);

        if (depth > 0.0)
        {
            const bool cut = !natural && depth >= std::max(Finish::SunkCut, height * 0.5);
            add("finish.sunk", cut ? "error" : "warning", decoration.object, decoration.label + " stands "
                    + roundedUnits(depth) + " under the floor or ground at its middle"
                    + (cut ? ": the floor cuts off " + roundedUnits(std::min(depth, height)) + " of its "
                            + roundedUnits(height) + " height" : std::string()),
                "Raise it onto the floor (in a project: its room's floor, or `floor_height`), or move it off the "
                "slope or step that buries it.");
            continue;
        }

        // Outdoors: the decorations support.floating does not judge (unblocking, natural); indoors thing.floating.
        const double over = decoration.under
            ? std::min(decoration.z - *decoration.under,
                  outdoors ? decoration.z - landBand(decoration.x, decoration.y).second : 1.0e18)
            : 0.0;

        if (outdoors && over > Finish::Floating && (!kind.blocks || natural))
        {
            bool onDecoration = false;

            for (const FinishDecoration &other : decorations)
            {
                onDecoration = onDecoration
                    || (&other != &decoration && other.z < decoration.z
                        && std::hypot(other.x - decoration.x, other.y - decoration.y) <= other.pKind->radius);
            }

            if (!onDecoration)
            {
                add("finish.floating", "warning", decoration.object, decoration.label + " stands "
                        + roundedUnits(over) + " over the ground or the model under it",
                    "Lower it onto the ground or the model's top under it, or mark it as hanging.");
            }
        }
    }

    // 1b. Outdoors: each model's footprint against the land, not its middle alone (the modder's report after v3.27,
    // item 8): the points of its base (its lowest vertices, and the edges between them every 256) where the land
    // stands far over the base (sunk past a foundation: the foot of its walls buried) or under it (an edge in the
    // air: a gap under the wall). Water's models (falls, fountains) and points over water, under another model's top
    // or outside the square the party walks are left out.
    for (size_t modelIndex = 0; outdoors && modelIndex < map.outdoor->bmodels.size(); ++modelIndex)
    {
        const Game::OutdoorBModel &model = map.outdoor->bmodels[modelIndex];
        const bool liquid = std::any_of(model.faces.begin(), model.faces.end(), [](const Game::OutdoorBModelFace &face)
        {
            return Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Fluid)
                || Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Lava);
        });

        const bool unseen = std::all_of(model.faces.begin(), model.faces.end(), [](const Game::OutdoorBModelFace &face)
        {
            return Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::Invisible);
        });

        if (liquid || unseen || model.vertices.empty())
        {
            continue;
        }

        double foot = 1.0e18;

        for (const Game::OutdoorBModelVertex &vertex : model.vertices)
        {
            foot = std::min(foot, double(vertex.z));
        }

        const auto isBase = [&model, foot](uint16_t index)
        {
            return index < model.vertices.size() && model.vertices[index].z <= foot + Finish::FootprintBase;
        };
        std::vector<std::array<double, 2>> points;

        for (const Game::OutdoorBModelVertex &vertex : model.vertices)
        {
            if (vertex.z <= foot + Finish::FootprintBase)
            {
                points.push_back({double(vertex.x), double(vertex.y)});
            }
        }

        for (const Game::OutdoorBModelFace &face : model.faces)
        {
            for (size_t corner = 0; corner < face.vertexIndices.size(); ++corner)
            {
                const uint16_t from = face.vertexIndices[corner];
                const uint16_t to = face.vertexIndices[(corner + 1) % face.vertexIndices.size()];

                if (!isBase(from) || !isBase(to))
                {
                    continue;
                }

                const Game::OutdoorBModelVertex &a = model.vertices[from];
                const Game::OutdoorBModelVertex &b = model.vertices[to];
                const double length = std::hypot(double(b.x - a.x), double(b.y - a.y));
                const int pieces = static_cast<int>(std::ceil(length / Finish::FootprintSpacing));

                for (int piece = 1; piece < pieces; ++piece)
                {
                    const double share = double(piece) / pieces;
                    points.push_back({a.x + (b.x - a.x) * share, a.y + (b.y - a.y) * share});
                }
            }
        }

        if (points.size() < 2)
        {
            continue;
        }

        double sunk = 0.0;
        double air = 0.0;
        std::array<double, 2> sunkAtPoint = {0.0, 0.0};
        std::array<double, 2> airAtPoint = {0.0, 0.0};
        const double bounds = Game::OutdoorMapData::partyBoundsForSide(map.outdoor->terrainSide);

        for (const std::array<double, 2> &point : points)
        {
            const uint8_t cellKind = data.cellKinds.empty() ? 0 : cellKindAt(data.cellKinds, point[0], point[1]);

            if (std::abs(point[0]) > bounds || std::abs(point[1]) > bounds || cellKind == 2 || cellKind == 4)
            {
                continue;
            }

            const std::pair<double, double> band = landBand(point[0], point[1]);

            if (band.first - foot > sunk)
            {
                sunk = band.first - foot;
                sunkAtPoint = point;
            }

            // Under another model's top (a building on a platform) it stands on that.
            const std::optional<double> under =
                supportUnder(world, point[0], point[1], foot + 4.0, static_cast<int64_t>(modelIndex));

            if (foot - band.second > air && (!under || *under <= band.second + 4.0))
            {
                air = foot - band.second;
                airAtPoint = point;
            }
        }

        const std::string label = "model " + std::to_string(modelIndex) + " (" + model.name + ")";
        const auto where = [](const std::array<double, 2> &point)
        {
            return " at [" + roundedUnits(point[0]) + ", " + roundedUnits(point[1]) + "]";
        };

        if (sunk > Finish::FootprintSunk)
        {
            add("finish.footprint", "warning", label, label + ": its base lies " + roundedUnits(sunk)
                    + " under the ground" + where(sunkAtPoint) + ", deeper than a foundation of "
                    + roundedUnits(Finish::FootprintSunk) + " reaches: the foot of its walls is buried there",
                "Level the ground under it (a plot's own `floor`, or a flatter place), raise it, or turn it along "
                "the slope.");
        }

        if (air > Finish::FootprintAir)
        {
            add("finish.footprint", "warning", label, label + ": an edge of its base stands " + roundedUnits(air)
                    + " over the ground" + where(airAtPoint) + ": a gap shows under it",
                "Lower it into the ground (a `foundation` deep enough, `raise` lower), level the ground under it, or "
                "move it to flatter land.");
        }
    }

    // The props: blocking decorations on the floor, and the cylinders the rays meet.
    std::vector<const FinishDecoration *> props;
    std::vector<FinishCircle> circles;

    for (const FinishDecoration &decoration : decorations)
    {
        const DressingKind &kind = *decoration.pKind;

        // A decoration solid by its mesh is in the walls.
        if (!kind.blocks || decoration.hangs || kind.radius <= 0.0 || !onFloor(decoration) || decoration.meshCollision)
        {
            continue;
        }

        props.push_back(&decoration);
        circles.push_back({decoration.entity, decoration.x, decoration.y, kind.radius, decoration.z,
            decoration.z + std::max(kind.height, 32.0)});
    }

    // One prop's passage measure: per direction along the passage, the free room on its two sides across it (to the
    // walls and the other props) and the open length along it each way (walls only).
    struct Across
    {
        double sideA = 0.0;
        double sideB = 0.0;
        double alongA = 0.0;
        double alongB = 0.0;
    };

    const auto measure = [&](double x, double y, double z, double radius, size_t self)
    {
        const double reach = std::max(Finish::Hallway, radius + partyWidth + Finish::PassageLength) + 64.0;
        const std::vector<const OverlapWall *> near = walls.near(x, y, reach);
        std::vector<const FinishCircle *> nearCircles;

        for (const FinishCircle &circle : circles)
        {
            if (std::hypot(circle.x - x, circle.y - y) <= reach + circle.radius)
            {
                nearCircles.push_back(&circle);
            }
        }

        std::vector<Across> rows;

        for (int direction = 0; direction < Finish::Directions; ++direction)
        {
            const double angle = std::numbers::pi * direction / Finish::Directions;
            const double dx = std::cos(angle);
            const double dy = std::sin(angle);
            Across row;
            row.sideA = std::min(
                overlapRay(near, x, y, z, -dy, dx, reach), circleRay(nearCircles, self, x, y, z, -dy, dx));
            row.sideB = std::min(
                overlapRay(near, x, y, z, dy, -dx, reach), circleRay(nearCircles, self, x, y, z, dy, -dx));
            row.alongA = overlapRay(near, x, y, z, dx, dy, reach);
            row.alongB = overlapRay(near, x, y, z, -dx, -dy, reach);
            rows.push_back(row);
        }

        return rows;
    };

    // The width between the walls across a level line through (x, y), WallProbe over the floor at `base`, square to
    // (dx, dy), when it is a passage there: walls on both sides under Hallway apart (and the party's width or more),
    // there and PassageRun ahead or behind (a free-standing hearth, open both ways, is none; a passage's bend is one).
    const auto passageWidth = [&](double x, double y, double base, double dx, double dy) -> std::optional<double>
    {
        const double z = base + Finish::WallProbe;
        const double reach = Finish::Hallway + 64.0;
        const std::vector<const OverlapWall *> near = walls.near(x, y, reach + Finish::PassageRun);
        const auto across = [&](double step)
        {
            const double px = x + dx * step;
            const double py = y + dy * step;
            const double wide =
                overlapRay(near, px, py, z, -dy, dx, reach) + overlapRay(near, px, py, z, dy, -dx, reach);
            return wide < Finish::Hallway && wide >= partyWidth ? std::optional<double>(wide) : std::nullopt;
        };
        const std::optional<double> here = across(0.0);

        if (!here || (!across(Finish::PassageRun) && !across(-Finish::PassageRun)))
        {
            return std::nullopt;
        }

        return here;
    };

    // 2. Props closing a passage to the party: across the passage, from wall to wall, the props on that line (this one
    // and those beside it) leave no gap the party's width fits through.
    for (const FinishDecoration *pProp : props)
    {
        const FinishDecoration &prop = *pProp;
        const DressingKind &kind = *prop.pKind;
        const std::string kindWords = words(kind);

        if (outdoors && std::regex_search(kindWords, naturalWords))
        {
            continue;
        }

        const double radius = kind.radius;
        const double z = prop.z + Finish::BodyProbe;
        const double reach = std::max(Finish::Hallway, radius + partyWidth + Finish::PassageLength) + 64.0;
        const std::vector<const OverlapWall *> near = walls.near(prop.x, prop.y, reach);
        struct Closed
        {
            double wide = 0.0;
            double widest = 0.0;
        };
        std::optional<Closed> worst;

        for (int direction = 0; direction < Finish::Directions; ++direction)
        {
            const double angle = std::numbers::pi * direction / Finish::Directions;
            const double dx = std::cos(angle);
            const double dy = std::sin(angle);

            if (overlapRay(near, prop.x, prop.y, z, dx, dy, reach) - radius < Finish::PassageLength
                || overlapRay(near, prop.x, prop.y, z, -dx, -dy, reach) - radius < Finish::PassageLength)
            {
                continue;
            }

            // Across: +t toward (-dy, dx). The walls bound the passage; open on a side, it is no passage.
            const double wallA = overlapRay(near, prop.x, prop.y, z, -dy, dx, reach);
            const double wallB = overlapRay(near, prop.x, prop.y, z, dy, -dx, reach);

            if (wallA >= reach || wallB >= reach || !passageWidth(prop.x, prop.y, prop.z, dx, dy))
            {
                continue;
            }

            std::vector<std::pair<double, double>> taken = {{-radius, radius}};

            for (const FinishCircle &circle : circles)
            {
                const double ox = circle.x - prop.x;
                const double oy = circle.y - prop.y;
                const double along = ox * dx + oy * dy;
                const double across = -ox * dy + oy * dx;

                if (circle.entity == prop.entity || z < circle.low || z > circle.high
                    || std::abs(along) > radius + circle.radius || across + circle.radius < -wallB
                    || across - circle.radius > wallA)
                {
                    continue;
                }

                taken.emplace_back(across - circle.radius, across + circle.radius);
            }

            std::sort(taken.begin(), taken.end());
            double edge = -wallB;
            double widest = 0.0;

            for (const std::pair<double, double> &span : taken)
            {
                widest = std::max(widest, span.first - edge);
                edge = std::max(edge, span.second);
            }

            widest = std::max(widest, wallA - edge);

            if (widest < partyWidth && (!worst || widest < worst->widest))
            {
                worst = Closed{wallA + wallB, widest};
            }
        }

        if (worst)
        {
            add("finish.narrow", "warning", prop.object, prop.label + " closes a passage " + roundedUnits(worst->wide)
                    + " wide: the widest gap left past it is " + roundedUnits(worst->widest) + ", and the party needs "
                    + roundedUnits(partyWidth),
                "Move it (or the props beside it) against a wall so that " + roundedUnits(partyWidth)
                    + " or more stays open, or into a room.");
        }
    }

    // The openings a fire keeps out of: indoors a doorway (a portal a party may walk through) or a door; outdoors a
    // house door (a model face whose click enters a house).
    std::vector<UprightFace> ways;

    if (map.indoor)
    {
        std::set<size_t> doorFaces;

        if (map.state)
        {
            for (const Game::MapDeltaDoor &door : map.state->doors)
            {
                doorFaces.insert(door.faceIds.begin(), door.faceIds.end());
            }
        }

        for (size_t faceIndex = 0; faceIndex < map.indoor->faces.size(); ++faceIndex)
        {
            const Game::IndoorFace &face = map.indoor->faces[faceIndex];
            const bool portal = face.isPortal || Game::hasFaceAttribute(face.attributes, Game::FaceAttribute::IsPortal);

            if (!portal && !doorFaces.contains(faceIndex))
            {
                continue;
            }

            const std::optional<UprightFace> upright = uprightFace(*map.indoor, faceIndex);

            if (upright && upright->width() >= Dressing::DoorwayWay
                && upright->high - upright->low >= Dressing::DoorwayHigh)
            {
                ways.push_back(*upright);
            }
        }
    }
    else
    {
        const std::set<int> houseEvents = houseDoorEvents(map.scriptText);
        size_t faceNumber = 0;

        for (const Game::OutdoorBModel &model : map.outdoor->bmodels)
        {
            for (const Game::OutdoorBModelFace &face : model.faces)
            {
                ++faceNumber;

                if (face.cogTriggeredNumber == 0 || !houseEvents.contains(face.cogTriggeredNumber))
                {
                    continue;
                }

                std::vector<std::array<double, 3>> points;

                for (const uint16_t vertexIndex : face.vertexIndices)
                {
                    if (vertexIndex < model.vertices.size())
                    {
                        const Game::OutdoorBModelVertex &vertex = model.vertices[vertexIndex];
                        points.push_back({double(vertex.x), double(vertex.y), double(vertex.z)});
                    }
                }

                std::optional<UprightFace> upright = uprightPolygon(points);

                if (upright)
                {
                    upright->face = faceNumber - 1;
                    ways.push_back(*upright);
                }
            }
        }
    }

    // Standing fires and lights, by their rows' names (torches and lanterns on poles stand on the floor; those on walls
    // do not): in a hallway, or in front of an opening.
    for (const FinishDecoration &decoration : decorations)
    {
        const DressingKind &kind = *decoration.pKind;

        if (kind.radius <= 0.0 || data.hanging.contains(static_cast<int>(decoration.entity)) || !onFloor(decoration)
            || !std::regex_search(words(kind), fireWords) || words(kind).find("burned out") != std::string::npos)
        {
            continue;
        }

        const double radius = kind.radius;
        const std::vector<Across> rows =
            measure(decoration.x, decoration.y, decoration.z + Finish::BodyProbe, radius, decoration.entity);
        // (The rows' rays along them meet walls only, and both ways they cover every direction.)
        double nearestWall = 1.0e18;

        for (const Across &row : rows)
        {
            nearestWall = std::min({nearestWall, row.alongA, row.alongB});
        }

        // A torch or a lantern against a wall is mounted on it.
        if (std::regex_search(words(kind), mountedWords) && nearestWall <= radius + Finish::OnWall)
        {
            continue;
        }

        std::optional<double> hall;

        for (int direction = 0; direction < Finish::Directions; ++direction)
        {
            const Across &row = rows[size_t(direction)];
            const double angle = std::numbers::pi * direction / Finish::Directions;
            const std::optional<double> wide = row.alongA - radius >= Finish::PassageLength
                    && row.alongB - radius >= Finish::PassageLength
                ? passageWidth(decoration.x, decoration.y, decoration.z, std::cos(angle), std::sin(angle))
                : std::nullopt;

            if (wide && row.alongA + row.alongB >= 2.0 * *wide && (!hall || *wide < *hall))
            {
                hall = wide;
            }
        }

        if (hall)
        {
            add("finish.fire_in_way", "warning", decoration.object, decoration.label + " stands in a hallway "
                    + roundedUnits(*hall) + " wide: fires and lights on stands belong in rooms",
                "Move it into a room or a niche off the hallway; light a hallway from its walls (a sconce or a wall "
                "torch).");
            continue;
        }

        for (const UprightFace &way : ways)
        {
            double beyond = 0.0;
            const double distance = distanceToSegment({decoration.x, decoration.y}, way.from, way.to, &beyond);

            if (beyond <= 0.0 && distance < Finish::DoorwayFront + radius
                && std::abs(decoration.z - way.low) <= Finish::DoorwayLevel)
            {
                add("finish.fire_in_way", "warning", decoration.object, decoration.label + " stands "
                        + roundedUnits(distance) + " in front of the " + (outdoors ? "house door" : "doorway or door")
                        + " of face " + std::to_string(way.face) + ", within its width",
                    "Move it beside the opening (flanking it), clear of the way in and out.");
                break;
            }
        }
    }

    // 3. Outdoors: props into each other or into a model's wall.
    if (outdoors)
    {
        for (size_t first = 0; first < props.size(); ++first)
        {
            const FinishDecoration &a = *props[first];

            if (std::regex_search(words(*a.pKind), naturalWords))
            {
                continue;
            }

            for (size_t second = first + 1; second < props.size(); ++second)
            {
                const FinishDecoration &b = *props[second];
                const double distance = std::hypot(a.x - b.x, a.y - b.y);
                const double into = a.pKind->radius + b.pKind->radius - distance;

                if (distance < 2.0 || into <= Finish::OverlapDepth || std::regex_search(words(*b.pKind), naturalWords)
                    || b.z >= a.z + std::max(a.pKind->height, 32.0) || a.z >= b.z + std::max(b.pKind->height, 32.0))
                {
                    continue;
                }

                add("finish.overlap", "warning", a.object, a.label + " and " + b.label + ": their collision cylinders "
                        + "stand " + roundedUnits(into) + " into each other",
                    "Move one of them clear of the other (their radii apart).");
            }

            const double z = a.z + std::min(std::max(a.pKind->height, 32.0) * 0.5, Finish::BodyProbe);
            const std::vector<const OverlapWall *> near = walls.near(a.x, a.y, a.pKind->radius + 64.0);
            double nearest = 1.0e18;

            for (int direction = 0; direction < 2 * Finish::Directions; ++direction)
            {
                const double angle = std::numbers::pi * direction / Finish::Directions;
                nearest = std::min(nearest,
                    overlapRay(near, a.x, a.y, z, std::cos(angle), std::sin(angle), a.pKind->radius + 64.0));
            }

            if (a.pKind->radius - nearest > Finish::OverlapDepth)
            {
                add("finish.overlap", "warning", a.object, a.label + " stands "
                        + roundedUnits(a.pKind->radius - nearest) + " into a model's wall",
                    "Move it out from the wall by at least that much.");
            }
        }
    }

    // 4. Monsters: placed ones and the spawn points of monsters.
    struct Body
    {
        std::string object;
        std::string label;
        double x = 0.0;
        double y = 0.0;
        double z = 0.0;
        double radius = 0.0;
        double height = 0.0;
        bool placed = false;
        bool keepsHeight = false;
        std::optional<size_t> spawn;
    };

    std::vector<Body> bodies;

    if (map.state)
    {
        for (size_t index = 0; index < map.state->actors.size(); ++index)
        {
            const Game::MapDeltaActor &actor = map.state->actors[index];
            Body body;
            body.object = "actor " + std::to_string(index);
            body.label = "actor " + std::to_string(index) + (actor.name.empty() ? "" : " (" + actor.name + ")")
                + at(actor.x, actor.y, actor.z);
            body.x = actor.x;
            body.y = actor.y;
            body.z = actor.z;
            body.radius = actor.radius > 0 ? double(actor.radius) : Finish::SpawnBody;
            body.height = actor.height > 0 ? double(actor.height) : 128.0;
            body.placed = true;
            body.keepsHeight = actor.keepsHeight || actor.posed;
            bodies.push_back(std::move(body));
        }
    }

    const auto addSpawn = [&](size_t index, int x, int y, int z, uint16_t typeId)
    {
        // MM6-MM8 spawn types: 2 an item (treasure), 3 a monster.
        if (typeId != 3)
        {
            return;
        }

        Body body;
        body.object = "spawn " + std::to_string(index);
        body.label = "monster spawn " + std::to_string(index) + at(x, y, z);
        body.x = x;
        body.y = y;
        body.z = z;
        body.radius = Finish::SpawnBody;
        body.height = 128.0;
        body.spawn = index;
        bodies.push_back(std::move(body));
    };

    if (outdoors)
    {
        for (size_t index = 0; index < map.outdoor->spawns.size(); ++index)
        {
            const Game::OutdoorSpawn &spawn = map.outdoor->spawns[index];
            addSpawn(index, spawn.x, spawn.y, spawn.z, spawn.typeId);
        }
    }
    else
    {
        for (size_t index = 0; index < map.indoor->spawns.size(); ++index)
        {
            const Game::IndoorSpawn &spawn = map.indoor->spawns[index];
            addSpawn(index, spawn.x, spawn.y, spawn.z, spawn.typeId);
        }
    }

    // What the party does not reach: the sectors the walk (on foot, every door open) does not reach, and the solve
    // (levers, keys and teleports followed, though it may stop short at an event it cannot read) never does; with
    // only one of them, its own. Its spawn points the walk judges by its walk to each.
    const bool solved = data.pSolved != nullptr && data.pSolved->ran;
    const bool walked = data.pReach != nullptr && data.pReach->ran;
    const std::set<size_t> solveUnreached = solved
        ? std::set<size_t>(data.pSolved->neverReached.begin(), data.pSolved->neverReached.end())
        : std::set<size_t>();
    std::set<size_t> unreachedSectors;
    std::set<size_t> unreachedSpawns;

    if (walked)
    {
        for (const size_t sector : data.pReach->unreachableSectors)
        {
            if (!solved || solveUnreached.contains(sector))
            {
                unreachedSectors.insert(sector);
            }
        }

        unreachedSpawns.insert(data.pReach->unreachableSpawns.begin(), data.pReach->unreachableSpawns.end());
    }
    else
    {
        unreachedSectors = solveUnreached;
    }

    const std::string unreachedWhy = solved
        ? "neither the walk with every door open nor the map's solve (levers, keys and teleports) reaches"
        : "the party does not reach on foot from its start with every door open (`--solve` follows teleports)";
    // The sector a point lies in, as the game finds one (indoors; none outdoors or in the rock).
    std::optional<Game::IndoorFaceGeometryCache> geometryCache;

    if (map.indoor)
    {
        geometryCache.emplace(map.indoor->faces.size());
    }

    const auto sectorAt = [&](double x, double y, double z) -> std::optional<int16_t>
    {
        if (!map.indoor)
        {
            return std::nullopt;
        }

        return Game::findIndoorSectorForPoint(*map.indoor, map.indoor->vertices,
            {float(x), float(y), float(z + Finish::OnFloor)}, &*geometryCache, false);
    };
    // Why the party does not reach a thing at (x, y, z) (a spawn point by its number), or nothing.
    const auto unreached = [&](double x, double y, double z, std::optional<size_t> spawn) -> std::optional<std::string>
    {
        const std::optional<int16_t> sector = sectorAt(x, y, z);
        const bool inUnreached = sector && *sector > 0 && unreachedSectors.contains(size_t(*sector));

        if (walked && spawn && unreachedSpawns.contains(*spawn))
        {
            if (!solved || (sector && *sector > 0 && solveUnreached.contains(size_t(*sector))))
            {
                return std::string(" is not reached by the walk with every door open") + (solved
                    ? ", nor by the map's solve (levers, keys and teleports)"
                    : " (`--solve` follows teleports)");
            }

            return std::nullopt;
        }

        if (inUnreached)
        {
            return " stands in sector " + std::to_string(*sector) + ", which " + unreachedWhy;
        }

        return std::nullopt;
    };
    const auto inWater = [&](double x, double y, double z)
    {
        if (!outdoors || data.cellKinds.empty())
        {
            return false;
        }

        const uint8_t kind = cellKindAt(data.cellKinds, x, y);
        const std::optional<double> under = supportUnder(world, x, y, z);
        const double ground = Game::outdoorNativeTerrainHeight(*map.outdoor,
            Game::outdoorWorldToGridXFloat(*map.outdoor, float(x)),
            Game::outdoorWorldToGridYFloat(*map.outdoor, float(y)));
        // On a model's top (a bridge, a pier) over the water it stands dry.
        return (kind == 2 || kind == 4) && (!under || *under <= ground + 8.0);
    };

    for (const Body &body : bodies)
    {
        // (A monster a little under its floor is no fault: the game stands placed monsters and spawned ones on the
        // floor nearest them as the map fills.)
        const std::vector<double> floors = floorsAt(world, body.x, body.y);
        const std::optional<double> under = supportUnder(world, body.x, body.y, body.z);

        if (floors.empty())
        {
            add("finish.monster_in_geometry", "warning", body.object, body.label
                    + " has no floor under or over it (it stands in the rock)",
                "Move it onto the floor of its room.");
        }
        else
        {
            const double z = body.z + std::min(body.height * 0.5, 64.0);
            const double reach = body.radius + 16.0;
            const std::vector<const OverlapWall *> near = walls.near(body.x, body.y, reach);
            double nearest = 1.0e18;

            for (int direction = 0; direction < 2 * Finish::Directions; ++direction)
            {
                const double angle = std::numbers::pi * direction / Finish::Directions;
                nearest = std::min(
                    nearest, overlapRay(near, body.x, body.y, z, std::cos(angle), std::sin(angle), reach));
            }

            const double into = body.radius - nearest;

            if (into > std::max(Finish::MonsterWall, body.radius * 0.5))
            {
                add("finish.monster_in_geometry", "warning", body.object, body.label + " (radius "
                        + roundedUnits(body.radius) + ") reaches " + roundedUnits(into) + " into a wall",
                    "Move it out from the wall by at least its radius.");
            }
            else if (body.placed && !body.keepsHeight && under && body.z - *under > Finish::MonsterAir)
            {
                add("finish.monster_off_floor", "warning", body.object, body.label + " stands "
                        + roundedUnits(body.z - *under) + " over the floor under it: unless it flies, the game "
                        "stands it on that floor as the map starts",
                    "Stand it on the floor meant (a balcony's, a ledge's); keep the air for a flyer.");
            }
        }

        if (inWater(body.x, body.y, body.z))
        {
            add("finish.water", "warning", body.object, body.label + " stands in water",
                "Move it onto the land, unless it is a water creature.");
        }

        // (Under the solve the stranded monsters are its own warnings, `reach.stranded`.)
        if (const std::optional<std::string> why =
                solved ? std::nullopt : unreached(body.x, body.y, body.z, body.spawn))
        {
            add("finish.unreachable", "warning", body.object, body.label + *why,
                "Move it into a room the party reaches, or open a way there.");
        }
    }

    // 5. Items: the sprite objects that are no missiles, and the treasure spawns.
    struct Pickup
    {
        std::string object;
        std::string label;
        double x = 0.0;
        double y = 0.0;
        double z = 0.0;
        std::optional<size_t> spawn;
    };

    std::vector<Pickup> pickups;

    if (map.state)
    {
        for (size_t index = 0; index < map.state->spriteObjects.size(); ++index)
        {
            const Game::MapDeltaSpriteObject &object = map.state->spriteObjects[index];

            if (object.spellId != 0 || (object.attributes & 0x4) != 0)
            {
                continue;
            }

            pickups.push_back({"item " + std::to_string(index), "item " + std::to_string(index) + " (object "
                    + std::to_string(object.objectDescriptionId) + ")" + at(object.x, object.y, object.z),
                double(object.x), double(object.y), double(object.z), std::nullopt});
        }
    }

    const auto addTreasure = [&](size_t index, int x, int y, int z, uint16_t typeId)
    {
        if (typeId == 2)
        {
            pickups.push_back({"spawn " + std::to_string(index), "treasure spawn " + std::to_string(index)
                    + at(x, y, z), double(x), double(y), double(z), index});
        }
    };

    if (outdoors)
    {
        for (size_t index = 0; index < map.outdoor->spawns.size(); ++index)
        {
            const Game::OutdoorSpawn &spawn = map.outdoor->spawns[index];
            addTreasure(index, spawn.x, spawn.y, spawn.z, spawn.typeId);
        }
    }
    else
    {
        for (size_t index = 0; index < map.indoor->spawns.size(); ++index)
        {
            const Game::IndoorSpawn &spawn = map.indoor->spawns[index];
            addTreasure(index, spawn.x, spawn.y, spawn.z, spawn.typeId);
        }
    }

    for (const Pickup &pickup : pickups)
    {
        // (The game lays a treasure spawn's item on the floor under it.)
        const double depth =
            pickup.spawn ? 0.0 : sunkAt(pickup.x, pickup.y, pickup.z, Finish::ItemSunk);

        if (depth > 0.0)
        {
            add("finish.sunk", "warning", pickup.object, pickup.label + " lies " + roundedUnits(depth)
                    + " under the floor or ground at its middle: the party does not see it",
                "Put it on the floor (in a project: its room's floor, or `floor_height`).");
        }

        if (outdoors && Game::outdoorTerrainSlopeTooHigh(*map.outdoor, float(pickup.x), float(pickup.y)))
        {
            const std::optional<double> under = supportUnder(world, pickup.x, pickup.y, pickup.z + 8.0);
            const double ground = Game::outdoorNativeTerrainHeight(*map.outdoor,
                Game::outdoorWorldToGridXFloat(*map.outdoor, float(pickup.x)),
                Game::outdoorWorldToGridYFloat(*map.outdoor, float(pickup.y)));

            if (!under || *under <= ground + 8.0)
            {
                add("finish.slope", "warning", pickup.object, pickup.label
                        + " lies on ground too steep to walk: the party slides off before it gets there",
                    "Move it to level ground.");
            }
        }

        if (inWater(pickup.x, pickup.y, pickup.z + 8.0))
        {
            add("finish.water", "warning", pickup.object, pickup.label + " lies in water: the party cannot walk "
                    "there",
                "Move it onto the land or a model's top.");
        }

        if (const std::optional<std::string> why = unreached(pickup.x, pickup.y, pickup.z, pickup.spawn))
        {
            add("finish.unreachable", "warning", pickup.object, pickup.label + *why,
                "Move it into a room the party reaches, or open a way there.");
        }
    }

    // 6. Chests the party does not reach (indoors, by the sector of their faces).
    if (map.indoor && !unreachedSectors.empty())
    {
        for (const InteractiveThing &thing : listInteractiveThings(map, data.flowJson, CoplanarNames()))
        {
            if (thing.kind == "chest" && thing.sector > 0 && unreachedSectors.contains(size_t(thing.sector)))
            {
                add("finish.unreachable", "warning", "chest event " + std::to_string(thing.eventId), "chest \""
                        + thing.title + "\" (event " + std::to_string(thing.eventId) + ") stands in sector "
                        + std::to_string(thing.sector) + ", which " + unreachedWhy,
                    "Move it into a room the party reaches, or open a way there.");
            }
        }
    }

    // 7. Outdoors: props on steep ground or in water.
    if (outdoors)
    {
        for (const FinishDecoration *pProp : props)
        {
            const FinishDecoration &prop = *pProp;
            const std::string kindWords = words(*prop.pKind);
            const double ground = Game::outdoorNativeTerrainHeight(*map.outdoor,
                Game::outdoorWorldToGridXFloat(*map.outdoor, float(prop.x)),
                Game::outdoorWorldToGridYFloat(*map.outdoor, float(prop.y)));
            const bool onGround = prop.under && *prop.under <= ground + 8.0;

            if (!onGround || std::regex_search(kindWords, naturalWords))
            {
                continue;
            }

            if (Game::outdoorTerrainSlopeTooHigh(*map.outdoor, float(prop.x), float(prop.y)))
            {
                add("finish.slope", "warning", prop.object, prop.label
                        + " stands on ground too steep to walk (it stands tilted against the slope)",
                    "Move it to level ground.");
            }

            if (inWater(prop.x, prop.y, prop.z) && !std::regex_search(kindWords, waterWords))
            {
                add("finish.water", "warning", prop.object, prop.label + " stands in water",
                    "Move it onto the land, or use a water decoration.");
            }
        }
    }

    return findings;
}
}
