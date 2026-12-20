#pragma once

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class CampaignState;
class MapEntranceTable;
struct GameplayMinimapState;

// The door glyph of a known entrance (engine/icons_x2): on the minimap at MinimapEntranceMarkerLogicalSize, on the
// journal map at its own size, lit while hovered or selected.
inline constexpr const char *MapEntranceMarkerTextureName = "map-entrance";
inline constexpr const char *MapEntranceMarkerHoverTextureName = "map-entrance-hover";
inline constexpr float MinimapEntranceMarkerLogicalSize = 10.0f;

// A map entrance (MapEntranceTable) the party knows: one on the current outdoor map whose spot the journal's reveal
// mask has fully explored (the inner circle the party uncovers as it walks), or any of them on a map that shows itself
// whole. Known stays known: the mask is the map's saved exploration.
struct GameplayKnownMapEntrance
{
    // Index into MapEntranceTable::entries().
    size_t index = 0;
    float x = 0.0f;
    float y = 0.0f;
    // English (MapEntrance::name); localized where drawn.
    std::string name;
    // MapEntrance::targetMapFileName (lowercase).
    std::string targetMapFileName;
};

// True when the outdoor reveal mask (side cells a side over the terrain frame's +/-halfExtent) has fully explored the
// cell under the world point.
bool gameplayOutdoorPointFullyRevealed(
    int revealSide,
    float revealHalfExtent,
    const std::vector<uint8_t> &fullyRevealedCells,
    float worldX,
    float worldY);

// The known entrances of the outdoor map mapFileName, from the minimap state's reveal frame and the map's fully
// revealed cells (none known without them, unless the map reveals itself whole).
std::vector<GameplayKnownMapEntrance> gameplayKnownMapEntrances(
    const MapEntranceTable &table,
    const std::string &mapFileName,
    const GameplayMinimapState &minimapState,
    const std::vector<uint8_t> *pFullyRevealedCells);

// A pin of the current map's journal map: a note of the campaign's (JournalMapNote) or a known map entrance, which is
// drawn as a door and never saved. The hover, the selection and the note line under the map treat both alike.
struct GameplayJournalMapPin
{
    uint32_t id = 0;
    int32_t x = 0;
    int32_t y = 0;
    // A note's own text; an entrance's English name.
    std::string text;
    bool personal = false;
    bool entrance = false;
};

// Entrance pins take ids from here up (the base plus the entrance's table index), clear of the campaign's notes
// (event and quest pins, and personal ones from PersonalJournalMapNoteIdBase).
constexpr uint32_t MapEntranceJournalPinIdBase = 0x80000000u;

// A journal map note the game wrote (not one the player typed), in the language's words.
std::string gameplayJournalMapNoteDisplayText(const std::string &text);

// The campaign's notes on the map (lowercase file name) in id order, then the known entrances. A note the game wrote
// is in the language's words; one the player typed is as typed; a used doorway's (isTransitionJournalMapNote) is its
// target map's file name, named where drawn. A used doorway that a known entrance already marks is left out.
std::vector<GameplayJournalMapPin> gameplayJournalMapPins(
    const CampaignState *pCampaign,
    const std::string &normalizedMapFileName,
    const std::vector<GameplayKnownMapEntrance> &knownEntrances,
    bool showEntranceMarkers = true);

const GameplayJournalMapPin *findGameplayJournalMapPin(const std::vector<GameplayJournalMapPin> &pins, uint32_t id);
}
