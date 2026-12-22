#pragma once

#include "game/tables/MapStats.h"
#include "game/ui/GameplayUiController.h"

#include <array>
#include <filesystem>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
constexpr size_t GameplaySaveLoadVisibleSlotCount = 10;
constexpr std::array<int, 5> GameplayJournalMapZoomLevels = {384, 768, 1536, 3072, 6144};
constexpr int GameplayJournalMapStandardMaxZoomStep = 2;
constexpr float GameplayJournalMapWorldHalfExtent = 32768.0f;

// Resolve the requested file against the menu's folder without substituting a namesake from another folder.
std::filesystem::path loadMenuSavePath(const std::filesystem::path &requested, const std::filesystem::path &folder);
bool upgradeReturnsToPause(bool playing, bool reloadingDefeat);
void clampJournalMapState(GameplayUiController::JournalScreenState &journalScreen);
std::string resolveSaveLocationName(const std::vector<MapStatsEntry> &mapEntries, const std::string &mapFileName);
void refreshSaveGameSlots(
    GameplayUiController::SaveGameScreenState &saveGameScreen,
    const std::vector<MapStatsEntry> &mapEntries);
void refreshLoadGameSlots(
    GameplayUiController::LoadGameScreenState &loadGameScreen,
    const std::vector<MapStatsEntry> &mapEntries);
bool saveGameNameConflictsWithExistingSlot(
    const GameplayUiController::SaveGameScreenState &saveGameScreen,
    const std::string &saveName,
    size_t targetSlotIndex);
} // namespace OpenYAMM::Game
