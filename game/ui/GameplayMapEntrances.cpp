#include "game/ui/GameplayMapEntrances.h"

#include "engine/Localization.h"
#include "game/party/CampaignState.h"
#include "game/party/MapTransitionNotes.h"
#include "game/tables/MapEntranceTable.h"
#include "game/ui/GameplayJournalMapUi.h"
#include "game/ui/GameplayOverlayTypes.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
bool gameplayOutdoorPointFullyRevealed(
    int revealSide,
    float revealHalfExtent,
    const std::vector<uint8_t> &fullyRevealedCells,
    float worldX,
    float worldY)
{
    if (revealSide <= 0 || revealHalfExtent <= 0.0f)
    {
        return false;
    }

    // The cell the party's reveal pass marks for this point (OutdoorWorldRuntime's updateOutdoorJournalRevealMask).
    const float u = std::clamp((worldX + revealHalfExtent) / (revealHalfExtent * 2.0f), 0.0f, 0.999999f);
    const float v = std::clamp((revealHalfExtent - worldY) / (revealHalfExtent * 2.0f), 0.0f, 0.999999f);
    const size_t cellX = size_t(std::floor(u * float(revealSide)));
    const size_t cellY = size_t(std::floor(v * float(revealSide)));
    const size_t index = cellY * size_t(revealSide) + cellX;
    const size_t byteIndex = index / 8;

    if (byteIndex >= fullyRevealedCells.size())
    {
        return false;
    }

    return (fullyRevealedCells[byteIndex] & uint8_t(1u << (7u - unsigned(index % 8)))) != 0;
}

std::vector<GameplayKnownMapEntrance> gameplayKnownMapEntrances(
    const MapEntranceTable &table,
    const std::string &mapFileName,
    const GameplayMinimapState &minimapState,
    const std::vector<uint8_t> *pFullyRevealedCells)
{
    std::vector<GameplayKnownMapEntrance> known;

    for (const size_t index : table.entranceIndicesOn(gameplayJournalNormalizeMapFileName(mapFileName)))
    {
        const MapEntrance &entrance = table.entries()[index];
        const bool revealed = minimapState.revealEntireMap
            || (pFullyRevealedCells != nullptr
                && gameplayOutdoorPointFullyRevealed(minimapState.revealSide, minimapState.revealHalfExtent,
                    *pFullyRevealedCells, entrance.x, entrance.y));

        if (revealed)
        {
            known.push_back({index, entrance.x, entrance.y, entrance.name});
        }
    }

    return known;
}

std::string gameplayJournalMapNoteDisplayText(const std::string &text)
{
    // A note is one text (a script's evt.SetMapNote, a teacher's name), looked up whole first. A trainer's note is
    // saved in English as "{skill} - {mastery}" (GameplayDialogController) and has no entry of its own: its parts
    // are shown in the language's words, as the trainer ledger and the shop ledger show them.
    const std::string whole = Engine::localizeKnown(text);
    const size_t separator = text.find(" - ");

    if (whole != text || separator == std::string::npos)
    {
        return whole;
    }

    return Engine::tr("{skill} - {mastery}",
        {{"skill", Engine::localize(text.substr(0, separator), "skill")},
            {"mastery", Engine::localize(text.substr(separator + 3), "mastery")}});
}

std::vector<GameplayJournalMapPin> gameplayJournalMapPins(
    const CampaignState *pCampaign,
    const std::string &normalizedMapFileName,
    const std::vector<GameplayKnownMapEntrance> &knownEntrances)
{
    std::vector<GameplayJournalMapPin> pins;

    if (pCampaign != nullptr)
    {
        for (const JournalMapNote &note : pCampaign->journalMapNotes())
        {
            if (!note.mapFileName.empty()
                && gameplayJournalNormalizeMapFileName(note.mapFileName) == normalizedMapFileName)
            {
                // Transition notes keep the destination file name. Resolve it in the active world's language on hover.
                const std::string label = note.personal || isTransitionJournalMapNote(note.id) ? note.text
                    : note.id >= HouseJournalMapNoteIdBase ? Engine::localize(note.text, "house")
                                                          : gameplayJournalMapNoteDisplayText(note.text);
                pins.push_back({note.id, note.x, note.y, label, note.personal, false});
            }
        }

        std::sort(pins.begin(), pins.end(),
            [](const GameplayJournalMapPin &left, const GameplayJournalMapPin &right) { return left.id < right.id; });
    }

    for (const GameplayKnownMapEntrance &entrance : knownEntrances)
    {
        // A world may already mark this doorway from its exploration mask. Keep just the interacted pin here.
        if (std::any_of(pins.begin(), pins.end(), [&entrance](const GameplayJournalMapPin &pin)
            {
                return isTransitionJournalMapNote(pin.id)
                    && std::hypot(entrance.x - pin.x, entrance.y - pin.y) < 128.0f;
            }))
        {
            continue;
        }
        pins.push_back({MapEntranceJournalPinIdBase + uint32_t(entrance.index), int32_t(std::lround(entrance.x)),
            int32_t(std::lround(entrance.y)), entrance.name, false, true});
    }

    return pins;
}

const GameplayJournalMapPin *findGameplayJournalMapPin(const std::vector<GameplayJournalMapPin> &pins, uint32_t id)
{
    if (id == 0)
    {
        return nullptr;
    }

    const auto found = std::find_if(pins.begin(), pins.end(),
        [id](const GameplayJournalMapPin &pin) { return pin.id == id; });
    return found != pins.end() ? &*found : nullptr;
}
}
