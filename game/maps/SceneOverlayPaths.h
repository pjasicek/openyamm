#pragma once

#include "engine/AssetFileSystem.h"

#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// Which files beside a map's scene file are its overlays (`<stem>_<name>.scene.yml`, `<stem>.scene.<name>.yml`) and
// the order they apply in. In their own file, out of MapAssetLoader.cpp, so that tools which read a map with its
// overlays (the map studio) use the game's rule without the game's map loader.
bool isSceneOverlayFileName(const std::string &entryName, const std::string &sceneFileName);

// The world's overlays in name order, then the active ruleset's (`rulesetRoot`, empty for Standard), then the active
// adventure scenario's (`scenarioRoot`, its layer package `engine/layers/<id>/`, empty for Original): each from its
// package's maps/ folder in name order.
std::vector<std::string> buildSceneOverlayPathCandidates(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &sceneFileName,
    const std::string &rulesetRoot,
    const std::string &scenarioRoot = {});

// A map's cinematics overlays: `<stem>_<name>.cinematics.yml` beside its `<stem>.cinematics.yml`, merged by cinematic
// id after the map's own file (devdocs/mm9_rework/MM9_CUTSCENES.md), in the scene overlays' order.
bool isCinematicsOverlayFileName(const std::string &entryName, const std::string &cinematicsFileName);

std::vector<std::string> buildCinematicsOverlayPathCandidates(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &cinematicsFileName,
    const std::string &rulesetRoot,
    const std::string &scenarioRoot = {});
}
