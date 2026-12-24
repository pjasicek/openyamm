#pragma once

#include "game/party/Party.h"

namespace OpenYAMM::Game
{
// The emblems of the two ways to play one fixed hero (level_generation/ui/maw_one_hero_choice_20261224): on party
// creation, the solo HUD, the Load screen and the certificates.
namespace AloneEmblems
{
inline constexpr char SoloRun[] = "hud_x2/menus/omenu_emblem_solo_run.png";
inline constexpr char LoneHero[] = "hud_x2/menus/omenu_emblem_lone_hero.png";

// Nothing for a party.
inline const char *forGame(bool soloRun, bool loneHero)
{
    return soloRun ? SoloRun : loneHero ? LoneHero : nullptr;
}

// The same two as the corner of the solo HUD's unit frame (SoloUnitFrameLayout::crest), drawn over the frame's own.
inline constexpr char SoloRunCrest[] = "obsidian_crest_solo_run";
inline constexpr char LoneHeroCrest[] = "obsidian_crest_lone_hero";

inline const char *forParty(const Party &party)
{
    return forGame(party.soloRun(), party.loneHero());
}
}
}
