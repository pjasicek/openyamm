#pragma once

#include "game/indoor/IndoorMapData.h"
#include "game/maps/MapDeltaData.h"
#include "game/outdoor/OutdoorMapData.h"

#include <array>
#include <cstdint>
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Studio
{
// Two drawn faces of an indoor map in one plane, facing the same way, whose polygons overlap by more than a sliver:
// the renderer draws both and they flicker (z-fighting). Found by findCoplanarFaces.
struct CoplanarPair
{
    uint32_t firstFace = 0;
    uint32_t secondFace = 0;
    // The overlap's area in square units, and its middle.
    double area = 0.0;
    std::array<double, 3> at = {};
    // "start": as the map starts (the scene's door states); "moved": every moving part at the other end of its way;
    // "quarter", "half", "three_quarters": every moving part that far along its way from the start (a leaf passing a
    // face midway flickers too). Past the start only pairs with a face of a moving part that an earlier pose does
    // not have already; in the poses between the ends only a moving face against a face that does not move or that
    // moves with it (two parts that happen to move at once meet there by chance, not by design).
    std::string pose;
    // The common plane's normal (unit length).
    std::array<double, 3> normal = {};
    // The original has the same pair at the same place (markPairsAsOriginal).
    bool asOriginal = false;
};

// Two faces lie in one plane when their planes are within this many units and their normals agree to this cosine
// (about a twentieth of a degree).
constexpr double CoplanarPlaneDistance = 1.0;
constexpr double CoplanarNormalAgreement = 0.9999996;

// Every such pair of the map, in the start pose, the poses between and the moved pose. Faces that are portals or
// invisible are not drawn and not looked at. Two planes are one when their normals agree within about a twentieth of
// a degree and they lie within one unit of each other; an overlap counts when it is at least 8 square units and on
// average 1.5 units wide (twice its area over its perimeter), so faces that only touch along an edge do not.
std::vector<CoplanarPair> findCoplanarFaces(const Game::IndoorMapData &map, const Game::MapDeltaData *pState);

// The area two flat polygons share seen along `normal` (both projected onto the plane through the origin across
// it), in square units; for faces of nearly parallel planes.
double projectedOverlapArea(
    const std::vector<std::array<double, 3>> &first,
    const std::vector<std::array<double, 3>> &second,
    const std::array<double, 3> &normal);

// Whether a flat polygon is convex seen along `normal`, projected as projectedOverlapArea projects it (whose overlap
// holds when at least one of its two polygons is convex).
bool projectedPolygonConvex(const std::vector<std::array<double, 3>> &points, const std::array<double, 3> &normal);

// Where a pair of faces in one plane lies and of what it is, to be found again in another map: the two textures
// (lower case, in order), the plane's normal and the overlap's middle.
struct CoplanarPlace
{
    std::string firstTexture;
    std::string secondTexture;
    std::array<double, 3> normal = {};
    std::array<double, 3> at = {};
};

std::vector<CoplanarPlace> coplanarPlaces(const Game::IndoorMapData &map, const std::vector<CoplanarPair> &pairs);

// Marks each pair (of `map`) that the original has at the same place (`originalPlaces`, of the original map): the
// same two textures, the same plane (normals within about a degree, planes within 2 units) and the overlaps'
// middles within 128 units of each other (a rebuild cuts its faces otherwise than the original). Returns how many
// it marked.
size_t markPairsAsOriginal(
    const Game::IndoorMapData &map,
    std::vector<CoplanarPair> &pairs,
    const std::vector<CoplanarPlace> &originalPlaces);

// The door record (its door id) that moves each face, for messages.
std::map<uint32_t, uint32_t> doorOfFaces(const Game::MapDeltaData *pState);

// What a message calls sectors, door records and events by (a project's ids from ids.lock.yml); a number without a
// name is said as "sector 12", "door 3", "event 40".
struct CoplanarNames
{
    std::map<int, std::string> sectors;
    std::map<int, std::string> doors;
    std::map<int, std::string> events;
};

// One sentence naming both faces (texture, room, the moving part or the clicked thing they belong to), the overlap
// and where it is.
std::string describeCoplanarPair(
    const Game::IndoorMapData &map,
    const Game::MapDeltaData *pState,
    const CoplanarPair &pair,
    const CoplanarNames &names);

// Outdoors: two drawn faces of the map's models (any two, of one model or of two) in one plane facing the same way and
// overlapping, by the same rules as findCoplanarFaces (the models do not move). Faces are named by their model and
// their number in it.
struct OutdoorCoplanarPair
{
    size_t firstModel = 0;
    size_t firstFace = 0;
    size_t secondModel = 0;
    size_t secondFace = 0;
    double area = 0.0;
    std::array<double, 3> at = {};
    std::array<double, 3> normal = {};
    bool asOriginal = false;
    // The shipped models a structure copied have the same pair themselves (markOutdoorPairsAsShipped): "<model> of
    // <map>", as "Boat 201_S of out09.odm". Empty: not so.
    std::string asShipped;
};

std::vector<OutdoorCoplanarPair> findOutdoorCoplanarFaces(const std::vector<Game::OutdoorBModel> &models);

// Outdoors: two drawn faces in one plane facing opposite ways (back to back) whose polygons overlap, by the same rules
// (planes within a unit, at least 8 square units and 1.5 units wide). The game draws every face of an outdoor model
// from both sides (no culling), so such a pair is drawn at one depth from either side and flickers: a sheet laid both
// ways (P2 feedback F31, the studio's tent canvas). A pair shut inside solids on both sides (two solids touching) is
// hidden and left out: open space as tools/xeen/check_faces.py tells it (six rays from 2 units each side of the
// overlap's middle; one meeting a face's front first, or nothing, is open; four of six).
std::vector<OutdoorCoplanarPair> findOutdoorBackToBackFaces(const std::vector<Game::OutdoorBModel> &models);

std::vector<CoplanarPlace> outdoorCoplanarPlaces(
    const std::vector<Game::OutdoorBModel> &models,
    const std::vector<OutdoorCoplanarPair> &pairs);

// As markPairsAsOriginal, against the original's places (outdoorCoplanarPlaces of the original's models).
size_t markOutdoorPairsAsOriginal(
    const std::vector<Game::OutdoorBModel> &models,
    std::vector<OutdoorCoplanarPair> &pairs,
    const std::vector<CoplanarPlace> &originalPlaces);

// A model of a built map that a `kind: model` structure copied from a shipped map (sketch.yml `from: {map, models}`;
// core/OutdoorModelCopies.h reads them from a sketch and from an installed map's <stem>.studio.yml).
struct OutdoorModelCopy
{
    // The copy's model in the built map: the structure's id.
    std::string model;
    // The shipped map and its world.
    std::string world;
    std::string map;
    // `from.models` as written: a model's name there (every model of that name) or its number from 0.
    std::vector<std::string> sources;
};

// Marks each pair (of `models`, the built map's) that a copied shipped model brought with it, and returns how many:
// both faces lie in the copy's model (`copy.model`, the one model of that name), the model is still the shipped
// models face for face (the faces of `copy.sources` in `sourceModels`, the shipped map's models, in the order taken;
// each with the same corner count and texture and, within what a move and a `turn` round off, the same area), and
// `sourcePairs` (the same kind of pairs of the shipped map: findOutdoorCoplanarFaces or findOutdoorBackToBackFaces
// of `sourceModels`) has the pair between the same two shipped faces with the same overlap. So the shipped model's
// own overlaps are found again wherever the copy stands and however it is turned, and nothing else is: a face of
// another model, a second copy laid over the first, a copy whose faces were changed (`drop_overlaps`), a pair the
// shipped map does not show. Pairs marked as the original's are left alone.
size_t markOutdoorPairsAsShipped(
    const std::vector<Game::OutdoorBModel> &models,
    std::vector<OutdoorCoplanarPair> &pairs,
    const OutdoorModelCopy &copy,
    const std::vector<Game::OutdoorBModel> &sourceModels,
    const std::vector<OutdoorCoplanarPair> &sourcePairs);

// A shipped map's models and their own pairs, read for the copies taken from it (core/OutdoorModelCopies.h).
struct OutdoorShippedModels
{
    std::vector<Game::OutdoorBModel> models;
    std::vector<OutdoorCoplanarPair> coplanar;
    std::vector<OutdoorCoplanarPair> backToBack;
};

// What an outdoor build reads of the shipped original it is measured against (the places where the original's own
// faces lie in one plane), kept by a service per asset root, world and map so that a build does not open the asset
// root and read the original again (S5_BROWSER_EDITOR.md 2.4.3).
struct OutdoorOriginals
{
    // By "<asset root>|<world>|<map file>".
    std::map<std::string, std::vector<CoplanarPlace>> coplanarPlaces;
    // The shipped maps models were copied from, by the same key; nothing for a map that could not be read.
    std::map<std::string, std::optional<OutdoorShippedModels>> shippedModels;
};

// Per model, the part each face belongs to (empty: not known): "part:<id>" for a building's parts.
using OutdoorFaceParts = std::vector<std::vector<std::string>>;

// One sentence naming both faces (structure, part, texture), the overlap and where it is; `backToBack` for a pair of
// findOutdoorBackToBackFaces.
std::string describeOutdoorCoplanarPair(
    const std::vector<Game::OutdoorBModel> &models,
    const OutdoorCoplanarPair &pair,
    const OutdoorFaceParts &parts,
    bool backToBack = false);

// The pairs of one structure's two parts (or two structures' parts) said once: how many pairs, their area, and
// what it looks like: "identical" when every drawn face of each part has a partner in the other, else the parts
// "run through each other" along shared planes. One sentence per group, the groups in the order first met. With
// `backToBack` the pairs of findOutdoorBackToBackFaces, said as such.
std::vector<std::string> describeOutdoorCoplanarGroups(
    const std::vector<Game::OutdoorBModel> &models,
    const std::vector<OutdoorCoplanarPair> &pairs,
    const OutdoorFaceParts &parts,
    bool backToBack = false);
}
