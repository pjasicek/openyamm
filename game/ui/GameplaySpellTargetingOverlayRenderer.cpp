#include "game/ui/GameplaySpellTargetingOverlayRenderer.h"
#include "engine/Localization.h"

#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/GameplaySpellService.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/rules/ArcaneSpellRules.h"
#include "game/ui/GameplayHudCommon.h"

#include <SDL3/SDL_timer.h>

#include <algorithm>
#include <cmath>
#include <cstdio>

namespace OpenYAMM::Game
{
namespace
{
constexpr float HudReferenceWidth = 640.0f;
constexpr float HudReferenceHeight = 480.0f;
constexpr float MaxUiScale = 8.0f;
constexpr float SpellImpactAoePreviewRadius = 448.0f;
constexpr float MeteorShowerPreviewRadius = 768.0f;

uint32_t packHudColorAbgr(uint8_t red, uint8_t green, uint8_t blue)
{
    return 0xff000000u | (uint32_t(blue) << 16) | (uint32_t(green) << 8) | uint32_t(red);
}

uint32_t makeAbgr(uint8_t red, uint8_t green, uint8_t blue)
{
    return 0xff000000u | (uint32_t(blue) << 16) | (uint32_t(green) << 8) | uint32_t(red);
}

uint32_t withAlpha(uint32_t abgr, uint8_t alpha)
{
    return (abgr & 0x00ffffffu) | (uint32_t(alpha) << 24);
}

// The mastery the pending spell is cast at: a scroll's or a wand's, else the caster's in the spell's school.
SkillMastery pendingCastMastery(
    const GameplayScreenState::PendingSpellTargetState &pendingSpellCast,
    const Party *pParty)
{
    if (pendingSpellCast.skillLevelOverride > 0 && pendingSpellCast.skillMasteryOverride != SkillMastery::None)
    {
        return pendingSpellCast.skillMasteryOverride;
    }

    const Character *pCaster = pParty != nullptr ? pParty->member(pendingSpellCast.casterMemberIndex) : nullptr;
    const std::optional<std::string> school = resolveMagicSkillName(pendingSpellCast.spellId);
    const CharacterSkill *pSkill = pCaster != nullptr && school ? pCaster->findSkill(*school) : nullptr;
    return pSkill != nullptr ? pSkill->mastery : SkillMastery::Normal;
}
} // namespace

void GameplaySpellTargetingOverlayRenderer::renderPendingSpellTargetingOverlay(
    GameplayScreenRuntime &context,
    const GameplaySpellService &spellService,
    const GameplayScreenState::PendingSpellTargetState &pendingSpellCast,
    int width,
    int height,
    float cursorX,
    float cursorY)
{
    if (!pendingSpellCast.active || width <= 0 || height <= 0)
    {
        return;
    }

    context.gameplayUiRuntime().prepareHudView(width, height);

    const GameplayUiViewportRect uiViewport = GameplayHudCommon::computeUiViewportRect(width, height);
    const float baseScale = std::min(uiViewport.width / HudReferenceWidth, uiViewport.height / HudReferenceHeight);
    const float overlayScale = std::clamp(baseScale, 0.75f, MaxUiScale);
    const float armLength = std::round(10.0f * overlayScale);
    const float armGap = std::round(4.0f * overlayScale);
    const float stroke = std::max(1.0f, std::round(2.0f * overlayScale));
    const uint32_t crosshairColor = packHudColorAbgr(255, 255, 155);
    const uint32_t shadowColor = 0xc0000000u;

    const std::optional<GameplayScreenRuntime::HudTextureHandle> crosshairTexture =
        context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__spell_target_crosshair__", crosshairColor);
    const std::optional<GameplayScreenRuntime::HudTextureHandle> shadowTexture =
        context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__spell_target_shadow__", shadowColor);

    if (!crosshairTexture || !shadowTexture)
    {
        return;
    }

    const auto submitCrosshairLine =
        [&context, &crosshairTexture, &shadowTexture](float x, float y, float quadWidth, float quadHeight)
        {
            context.submitHudTexturedQuad(*shadowTexture, x + 1.0f, y + 1.0f, quadWidth, quadHeight);
            context.submitHudTexturedQuad(*crosshairTexture, x, y, quadWidth, quadHeight);
        };

    submitCrosshairLine(cursorX - armGap - armLength, cursorY - stroke * 0.5f, armLength, stroke);
    submitCrosshairLine(cursorX + armGap, cursorY - stroke * 0.5f, armLength, stroke);
    submitCrosshairLine(cursorX - stroke * 0.5f, cursorY - armGap - armLength, stroke, armLength);
    submitCrosshairLine(cursorX - stroke * 0.5f, cursorY + armGap, stroke, armLength);

    const std::string prompt = spellService.pendingTargetSelectionPromptText(true);
    GameplayScreenRuntime::HudLayoutElement promptLayout = {};
    promptLayout.fontName = "arrus";
    promptLayout.textColorAbgr = crosshairColor;
    promptLayout.textAlignX = UiLayoutManager::TextAlignX::Center;
    promptLayout.textAlignY = UiLayoutManager::TextAlignY::Top;
    GameplayScreenRuntime::ResolvedHudLayoutElement promptRect = {};
    promptRect.x = uiViewport.x;
    promptRect.y = uiViewport.y + std::round(18.0f * overlayScale);
    promptRect.width = uiViewport.width;
    promptRect.height = std::round(24.0f * overlayScale);
    promptRect.scale = overlayScale;

    // A long prompt shrinks to the line, where it would lose the words for cancelling. The hair of room left over keeps
    // the rounding from cutting the last letter.
    const float promptWidth = context.measureHudTextWidth(promptLayout.fontName, prompt) * overlayScale;

    if (promptWidth > promptRect.width)
    {
        promptLayout.textScale = 0.995f * promptRect.width / promptWidth;
    }

    context.renderLayoutLabel(promptLayout, promptRect, prompt);
    promptLayout.textScale = 1.0f;

    if (isSpellId(pendingSpellCast.spellId, SpellId::FingerOfDeath))
    {
        const IGameplayWorldRuntime *pWorld = context.worldRuntime();
        const Party *pParty = context.partyReadOnly();
        const std::optional<size_t> actor = pWorld ? pWorld->spellActionHoveredActorIndex() : std::nullopt;
        if (!pParty || !actor)
        {
            return;
        }
        const auto preview = PartySpellSystem::fingerOfDeathPreview(
            *pParty, pendingSpellCast.casterMemberIndex, *pWorld, *actor,
            spellService.makePendingTargetSelectionRequest());
        if (!preview)
        {
            return;
        }
        std::string label;
        if (preview->fatalChance() > 0)
        {
            char percent[16] = {};
            std::snprintf(percent, sizeof(percent), "%.3g", preview->fatalChance() * 100);
            label = Engine::tr("{chance}% fatal", {{"chance", percent}});
        }
        else
        {
            label = preview->woundsOnFailure ? Engine::tr("Wounds") : Engine::tr("Immune");
        }
        promptRect.width = std::min(uiViewport.width, 120.0f * overlayScale);
        promptRect.x = std::clamp(cursorX - promptRect.width * 0.5f, uiViewport.x,
            uiViewport.x + uiViewport.width - promptRect.width);
        promptRect.y = cursorY + 18.0f * overlayScale;
        if (promptRect.y + promptRect.height > uiViewport.y + uiViewport.height)
        {
            promptRect.y = cursorY - 18.0f * overlayScale - promptRect.height;
        }
        context.renderLayoutLabel(promptLayout, promptRect, label);
    }
}

std::optional<GameplaySpellTargetingOverlayRenderer::AreaMarkerVisualPolicy>
GameplaySpellTargetingOverlayRenderer::resolveAreaMarkerVisualPolicy(
    const GameplayScreenState &screen,
    const Party *pParty)
{
    const GameplayScreenState::PendingSpellTargetState &pendingSpellCast = screen.pendingSpellTarget();
    AreaMarkerVisualPolicy policy = {};
    if (!pendingSpellCast.active)
    {
        const auto &input = screen.worldInteractionInputState();
        if (!input.petMoveMarkerUntil || SDL_GetTicksNS() >= input.petMoveMarkerUntil)
        {
            return std::nullopt;
        }
        policy.petMovePoint = input.petMovePoint;
        policy.radius = 120.0f;
        policy.ringColorAbgr = withAlpha(makeAbgr(108, 255, 197), 235);
        policy.baseColorAbgr = makeAbgr(27, 180, 130);
        policy.accentColorAbgr = makeAbgr(211, 255, 222);
        policy.shaderSpeed = 3.2f;
        policy.shaderFrequency = 2.0f;
        policy.shaderPrimaryBandWidth = 0.1f;
        policy.shaderSecondaryBandWidth = 0.06f;
        return policy;
    }

    if (pendingSpellCast.targetKind != PartySpellCastTargetKind::GroundPoint)
    {
        return std::nullopt;
    }

    const SpellId spellId = spellIdFromValue(pendingSpellCast.spellId);
    policy.spellId = pendingSpellCast.spellId;
    if (spellId == SpellId::MeteorShower)
    {
        policy.radius = MeteorShowerPreviewRadius;
        policy.ringColorAbgr = withAlpha(makeAbgr(255, 176, 96), 220);
        policy.baseColorAbgr = makeAbgr(255, 132, 44);
        policy.accentColorAbgr = makeAbgr(255, 222, 148);
        policy.shaderSpeed = 5.2f;
        policy.shaderFrequency = 2.6f;
        policy.shaderPrimaryBandWidth = 0.11f;
        policy.shaderSecondaryBandWidth = 0.07f;
        return policy;
    }

    if (spellId == SpellId::Starburst)
    {
        policy.radius = SpellImpactAoePreviewRadius;
        policy.ringColorAbgr = withAlpha(makeAbgr(192, 224, 255), 220);
        policy.baseColorAbgr = makeAbgr(126, 186, 255);
        policy.accentColorAbgr = makeAbgr(232, 246, 255);
        policy.shaderSpeed = 4.3f;
        policy.shaderFrequency = 2.2f;
        policy.shaderPrimaryBandWidth = 0.09f;
        policy.shaderSecondaryBandWidth = 0.055f;
        return policy;
    }

    // Arcane Magic's points on the ground (ArcaneSpellRules.h): the cage's circle and the rune's blast, in the school's
    // violet; the rune's turns slower, as it lies in wait.
    if (spellId == SpellId::ArcaneCage || spellId == SpellId::ArcaneWardingRune)
    {
        const bool cage = spellId == SpellId::ArcaneCage;
        policy.radius = cage ? ArcaneSpell::cageRadius(pendingCastMastery(pendingSpellCast, pParty))
                             : ArcaneSpell::RuneBlastRadius;
        policy.ringColorAbgr = withAlpha(makeAbgr(206, 150, 255), 220);
        policy.baseColorAbgr = makeAbgr(150, 84, 255);
        policy.accentColorAbgr = makeAbgr(238, 214, 255);
        policy.shaderSpeed = cage ? 4.6f : 2.8f;
        policy.shaderFrequency = cage ? 2.4f : 1.6f;
        policy.shaderPrimaryBandWidth = cage ? 0.10f : 0.06f;
        policy.shaderSecondaryBandWidth = cage ? 0.065f : 0.04f;
        return policy;
    }

    return std::nullopt;
}
} // namespace OpenYAMM::Game
