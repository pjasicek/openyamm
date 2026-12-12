#include "game/ui/GameplayHudGeometry.h"
#include "engine/Localization.h"
#include "game/ui/GameplayUiSkin.h"
#include "game/ui/GameplayPortraitGems.h"
#include "game/ui/GameplayBuffHud.h"
#include "game/ui/GameplayPetHud.h"
#include "game/ui/GameplaySoloHud.h"
#include "game/ui/GameplayClock.h"
#include "game/ui/GameplayMapProgressBar.h"
#include "game/ui/GameplayMinimapTransform.h"
#include "game/ui/GameplayQuickItems.h"
#include "game/ui/GameplayUiRenderer.h"
#include "game/ui/GameplayFormationBuilder.h"
#include "game/ui/MinimapClusterLayout.h"

#include "game/gameplay/PartyHostileAlert.h"
#include "game/gameplay/ClassAbilityLooks.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayFxService.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/TurnBasedCombatRuntime.h"
#include "game/mm9/Mm9HirelingHud.h"
#include "game/gameplay/NpcFollowerRuntime.h"
#include "game/rules/ClassAbilities.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassRules.h"
#include "game/rules/GameRules.h"
#include "game/StringUtils.h"
#include "game/tables/MergedBaseTables.h"
#include "game/tables/NpcDialogTable.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <initializer_list>
#include <limits>
#include <string_view>
#include <utility>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
void renderBreathMeter(GameplayScreenRuntime &context, const GameplayResolvedHudLayoutElement &basebar, float breath,
    float uiScale)
{
    GameplayUiRuntime &runtime = context.gameplayUiRuntime();
    const auto solid = [&runtime](const char *pName, uint32_t abgr)
    {
        return runtime.ensureSolidHudTextureLoaded(pName, abgr);
    };
    const auto quad = [&context](const std::optional<GameplayHudTextureHandle> &texture, float x, float y, float w,
        float h)
    {
        if (texture && w > 0.0f && h > 0.0f)
        {
            context.submitHudTexturedQuad(*texture, std::round(x), std::round(y), std::round(w), std::round(h));
        }
    };
    // Sizes in the HUD's 480-high units.
    const float plateWidth = std::round(124.0f * uiScale);
    const float plateHeight = std::round(17.0f * uiScale);
    const float plateX = std::round(basebar.x + (basebar.width - plateWidth) * 0.5f);
    // Above the one-line status plate that stands on the basebar ("You are drowning!"), so the two never cover each
    // other.
    const float plateY = std::round(basebar.y - plateHeight - 26.0f * uiScale);
    // The carved frame's corners at about five units.
    GameplayUiSkin::renderPanel(context, {plateX, plateY, plateWidth, plateHeight, uiScale * 0.17f}, false, 1.0f, 240);

    const float inset = 5.0f * uiScale;
    float trackX = plateX + inset;
    constexpr char LabelFont[] = "Lucida";
    const float labelHeight = 6.5f * uiScale;
    const float labelScale = labelHeight / float(std::max(1, context.hudFontHeight(LabelFont)));
    const std::string label = Engine::tr("Breath");
    context.renderHudTextLine(LabelFont, 0xff93c7e4u, label, std::round(trackX),
        std::round(plateY + (plateHeight - labelHeight) * 0.5f - 0.5f * uiScale), labelScale);
    trackX += context.measureHudTextWidth(LabelFont, label) * labelScale + 4.0f * uiScale;

    const float trackWidth = plateX + plateWidth - inset - trackX;
    const float trackHeight = std::max(3.0f, std::round(4.0f * uiScale));
    const float trackY = std::round(plateY + (plateHeight - trackHeight) * 0.5f);
    const float rim = std::max(1.0f, std::round(0.5f * uiScale));
    quad(solid("__breath_rim__", 0xff5c91a8u), trackX - rim, trackY - rim, trackWidth + 2 * rim, trackHeight + 2 * rim);
    quad(solid("__breath_track__", 0xff121a19u), trackX, trackY, trackWidth, trackHeight);
    const bool out = breath <= 0.0f;
    const bool low = breath <= 1.0f / 3.0f;
    const float filled = std::round(trackWidth * breath);
    quad(low ? solid("__breath_low__", 0xff6cc3e6u) : solid("__breath_fill__", 0xffe8b048u), trackX, trackY, filled,
        trackHeight);
    // A lighter line along the fill's top, the HP meter's sheen.
    quad(low ? solid("__breath_low_sheen__", 0xffa8dcf2u) : solid("__breath_sheen__", 0xfff5d8a0u), trackX, trackY,
        filled, std::max(1.0f, std::round(trackHeight * 0.3f)));

    if (out)
    {
        quad(solid("__breath_out__", 0xc07582eeu), trackX, trackY, trackWidth, trackHeight);
    }
}
constexpr float Pi = 3.14159265358979323846f;
constexpr int EventNpcPortraitNativeWidth = 63;
constexpr int EventNpcPortraitNativeHeight = 73;
constexpr float EventNpcPortraitUvCropX = 2.0f;
constexpr float EventNpcPortraitUvCropY = 2.0f;
constexpr uint32_t TranslucentPortraitModulationAbgr = 0x80ffffffu;

enum class PortraitAggroIndicator
{
    Hidden,
    Black,
    Green,
    Yellow,
    Red,
};


struct PointerRenderInput
{
    float mouseX = 0.0f;
    float mouseY = 0.0f;
    bool isLeftMousePressed = false;
};

PointerRenderInput pointerRenderInput(const GameplayScreenRuntime &context)
{
    PointerRenderInput input = {};
    const GameplayInputFrame *pInputFrame = context.currentGameplayInputFrame();

    if (pInputFrame == nullptr)
    {
        return input;
    }

    input.mouseX = pInputFrame->pointerX;
    input.mouseY = pInputFrame->pointerY;
    input.isLeftMousePressed = pInputFrame->leftMouseButton.held;
    return input;
}

std::string npcPortraitTextureName(uint32_t pictureId)
{
    if (pictureId == 0)
    {
        return {};
    }

    char buffer[16] = {};
    std::snprintf(buffer, sizeof(buffer), "npc%04u", pictureId);
    return buffer;
}

std::optional<size_t> followerPortraitSlotIndex(const std::string &normalizedLayoutId)
{
    constexpr std::string_view prefix = "outdoorfollowerportrait_";

    if (normalizedLayoutId.rfind(prefix, 0) != 0 || normalizedLayoutId.size() != prefix.size() + 1)
    {
        return std::nullopt;
    }

    const char slot = normalizedLayoutId[prefix.size()];
    if (slot < '1' || slot > '3')
    {
        return std::nullopt;
    }

    return static_cast<size_t>(slot - '1');
}

bool isOverlayHudState(GameplayHudScreenState hudScreenState)
{
    return hudScreenState == GameplayHudScreenState::Dialogue
        || hudScreenState == GameplayHudScreenState::Character
        || hudScreenState == GameplayHudScreenState::Chest
        || hudScreenState == GameplayHudScreenState::Spellbook
        || hudScreenState == GameplayHudScreenState::Rest
        || hudScreenState == GameplayHudScreenState::Menu
        || hudScreenState == GameplayHudScreenState::Controls
        || hudScreenState == GameplayHudScreenState::Keyboard
        || hudScreenState == GameplayHudScreenState::VideoOptions
        || hudScreenState == GameplayHudScreenState::SaveGame
        || hudScreenState == GameplayHudScreenState::LoadGame
        || hudScreenState == GameplayHudScreenState::Journal
        || hudScreenState == GameplayHudScreenState::QuickReference;
}

// The tint multiplied onto the white MAPDIR arrow on an indoor minimap (GameSettings::indoorMinimapArrow).
uint32_t indoorMinimapArrowTintAbgr(const std::string &arrowColor)
{
    if (arrowColor == "green")
    {
        return 0xff40ff40u;
    }
    if (arrowColor == "cyan")
    {
        return 0xffffff40u;
    }
    return 0xffffffffu;
}

int outdoorMinimapArrowIndex(float yawRadians)
{
    float normalizedYaw = std::fmod(yawRadians, Pi * 2.0f);

    if (normalizedYaw < 0.0f)
    {
        normalizedYaw += Pi * 2.0f;
    }

    const int octant = static_cast<int>(std::floor((normalizedYaw + Pi * 0.125f) / (Pi * 0.25f))) % 8;
    return (octant + 7) % 8;
}

PortraitAggroIndicator classifyPortraitAggroIndicator(
    const Character &member,
    float nearestHostileDistance,
    float partyEngagementRange)
{
    if (!GameMechanics::canAct(member))
    {
        return PortraitAggroIndicator::Hidden;
    }

    if (member.recoverySecondsRemaining > 0.0f)
    {
        return PortraitAggroIndicator::Hidden;
    }

    if (nearestHostileDistance >= partyEngagementRange)
    {
        return PortraitAggroIndicator::Green;
    }

    if (nearestHostileDistance < PartyRedAlertDistance)
    {
        return PortraitAggroIndicator::Red;
    }

    if (nearestHostileDistance < PartyYellowAlertDistance)
    {
        return PortraitAggroIndicator::Yellow;
    }

    return PortraitAggroIndicator::Green;
}

std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolveLayout(
    GameplayScreenRuntime &context,
    const std::string &layoutId,
    float fallbackWidth,
    float fallbackHeight,
    int screenWidth,
    int screenHeight)
{
    return context.resolveHudLayoutElement(layoutId, screenWidth, screenHeight, fallbackWidth, fallbackHeight);
}

void submitQuad(
    std::vector<GameplayHudBatchQuad> &queuedHudQuads,
    const GameplayHudTextureHandle &texture,
    float x,
    float y,
    float quadWidth,
    float quadHeight)
{
    if (!bgfx::isValid(texture.textureHandle) || quadWidth <= 0.0f || quadHeight <= 0.0f)
    {
        return;
    }

    GameplayHudBatchQuad quad = {};
    quad.textureHandle = texture.textureHandle;
    quad.x = x;
    quad.y = y;
    quad.width = quadWidth;
    quad.height = quadHeight;
    queuedHudQuads.push_back(quad);
}

void submitQuadUv(
    std::vector<GameplayHudBatchQuad> &queuedHudQuads,
    const GameplayHudTextureHandle &texture,
    float x,
    float y,
    float quadWidth,
    float quadHeight,
    float u0,
    float v0,
    float u1,
    float v1)
{
    if (!bgfx::isValid(texture.textureHandle) || quadWidth <= 0.0f || quadHeight <= 0.0f)
    {
        return;
    }

    GameplayHudBatchQuad quad = {};
    quad.textureHandle = texture.textureHandle;
    quad.x = x;
    quad.y = y;
    quad.width = quadWidth;
    quad.height = quadHeight;
    quad.u0 = u0;
    quad.v0 = v0;
    quad.u1 = u1;
    quad.v1 = v1;
    queuedHudQuads.push_back(quad);
}

void submitQuadClipped(
    std::vector<GameplayHudBatchQuad> &queuedHudQuads,
    const GameplayHudTextureHandle &texture,
    float x,
    float y,
    float quadWidth,
    float quadHeight,
    uint16_t scissorX,
    uint16_t scissorY,
    uint16_t scissorWidth,
    uint16_t scissorHeight,
    uint32_t tintAbgr = 0xffffffffu)
{
    if (!bgfx::isValid(texture.textureHandle) || quadWidth <= 0.0f || quadHeight <= 0.0f)
    {
        return;
    }

    GameplayHudBatchQuad quad = {};
    quad.textureHandle = texture.textureHandle;
    quad.x = x;
    quad.y = y;
    quad.width = quadWidth;
    quad.height = quadHeight;
    quad.tintAbgr = tintAbgr;
    quad.clipped = true;
    quad.scissorX = scissorX;
    quad.scissorY = scissorY;
    quad.scissorWidth = scissorWidth;
    quad.scissorHeight = scissorHeight;
    queuedHudQuads.push_back(quad);
}

// A solid square in a palette colour (see GameplayUiRuntime::ensureHudPaletteColor), clipped like submitQuadClipped.
void submitPaletteQuadClipped(
    std::vector<GameplayHudBatchQuad> &queuedHudQuads,
    const GameplayHudPaletteColor &color,
    float x,
    float y,
    float size,
    uint16_t scissorX,
    uint16_t scissorY,
    uint16_t scissorWidth,
    uint16_t scissorHeight)
{
    if (!bgfx::isValid(color.textureHandle) || size <= 0.0f)
    {
        return;
    }

    GameplayHudBatchQuad quad = gameplayHudPaletteQuad(color, x, y, size, size);
    quad.clipped = true;
    quad.scissorX = scissorX;
    quad.scissorY = scissorY;
    quad.scissorWidth = scissorWidth;
    quad.scissorHeight = scissorHeight;
    queuedHudQuads.push_back(quad);
}

void submitLineClipped(
    std::vector<GameplayHudBatchQuad> &queuedHudQuads,
    const GameplayHudPaletteColor &color,
    float x0,
    float y0,
    float x1,
    float y1,
    float thickness,
    uint16_t scissorX,
    uint16_t scissorY,
    uint16_t scissorWidth,
    uint16_t scissorHeight)
{
    if (!bgfx::isValid(color.textureHandle) || thickness <= 0.0f)
    {
        return;
    }

    GameplayHudBatchQuad quad = {};
    quad.textureHandle = color.textureHandle;
    quad.u0 = color.u;
    quad.u1 = color.u;
    quad.v0 = color.v;
    quad.v1 = color.v;
    quad.x = x0;
    quad.y = y0;
    quad.x2 = x1;
    quad.y2 = y1;
    quad.width = thickness;
    quad.height = thickness;
    quad.line = true;
    quad.clipped = true;
    quad.scissorX = scissorX;
    quad.scissorY = scissorY;
    quad.scissorWidth = scissorWidth;
    quad.scissorHeight = scissorHeight;
    queuedHudQuads.push_back(quad);
}

// A portrait's aggro diamond (lower left) and, while the member recovers, its recovery ring; the party's and the MM9
// hirelings' alike.
void renderPortraitReadiness(
    GameplayScreenRuntime &context,
    const std::optional<GameplayResolvedHudLayoutElement> &readinessRect,
    const Character &member,
    float nearestHostile,
    float engagementRange,
    GameplayPortraitMeterState &meter)
{
    const PortraitAggroIndicator readiness = classifyPortraitAggroIndicator(member, nearestHostile, engagementRange);
    const char *pReadinessArt = readiness == PortraitAggroIndicator::Red ? "obsidian_aggro_combat"
        : readiness == PortraitAggroIndicator::Yellow ? "obsidian_aggro_nearby"
        : readiness == PortraitAggroIndicator::Green ? "obsidian_aggro_explore" : "obsidian_aggro_unlit";
    const std::optional<GameplayHudTextureHandle> readinessArt =
        context.gameplayUiRuntime().ensureHudTextureLoaded(pReadinessArt);
    if (readinessRect && readinessArt)
    {
        const float unit = readinessRect->width / 22.0f;
        context.submitHudTexturedQuad(*readinessArt, readinessRect->x - 8 * unit,
            readinessRect->y - 8 * unit, 38 * unit, 41 * unit);
    }
    if (member.recoverySecondsRemaining <= 0)
    {
        meter.recoveryMaximum = 0;
        return;
    }
    meter.recoveryMaximum = std::max(meter.recoveryMaximum, member.recoverySecondsRemaining);
    if (!readinessRect || !GameMechanics::canAct(member))
    {
        return;
    }
    const float fraction = 1 - member.recoverySecondsRemaining / meter.recoveryMaximum;
    const std::optional<GameplayHudTextureHandle> arc =
        context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__obsidian_recovery__", 0xffc7dce5u);
    if (!arc)
    {
        return;
    }
    const float cx = readinessRect->x + readinessRect->width * 0.5f;
    const float cy = readinessRect->y + readinessRect->height * 0.5f;
    const float radius = readinessRect->width * 0.65f;
    std::vector<GameplayHudBatchQuad> ring;
    for (int segment = 0; segment < 32 * fraction; ++segment)
    {
        const float angle = -Pi * 0.5f + segment * 2 * Pi / 32;
        const float next = -Pi * 0.5f + std::min(float(segment + 1) / 32, fraction) * 2 * Pi;
        GameplayHudBatchQuad line;
        line.textureHandle = arc->textureHandle;
        line.line = true;
        line.width = std::max(1.0f, readinessRect->scale * 1.3f);
        line.x = cx + std::cos(angle) * radius;
        line.y = cy + std::sin(angle) * radius;
        line.x2 = cx + std::cos(next) * radius;
        line.y2 = cy + std::sin(next) * radius;
        ring.push_back(line);
    }
    context.submitHudQuadBatch(ring);
}

// The alert (GameplaySoloHud::soloAlert) as a glow round the minimap circle: a solo run's member's (as round its
// portrait); off a solo run the active member's, or the first who can act (unlit while nobody can).
void renderMinimapAlertGlow(GameplayScreenRuntime &context, const Party &party, int width, int height,
    float nearestHostile, float engagementRange)
{
    const std::optional<GameplayResolvedHudLayoutElement> frame =
        context.resolveHudLayoutElement("OutdoorMinimapFrame", width, height, 0, 0);
    const Character *pMember = party.activeMember();
    if (!context.soloHud() && (pMember == nullptr || !GameMechanics::canAct(*pMember)))
    {
        for (const Character &member : party.members())
        {
            if (GameMechanics::canAct(member))
            {
                pMember = &member;
                break;
            }
        }
    }
    if (!frame || pMember == nullptr)
    {
        return;
    }
    // The minimap circle (OutdoorMinimap) is centred at (62.72, 56) in the frame with a radius of 56.
    constexpr float Radius = MinimapCluster::MapRadius;
    const GameplayResolvedHudLayoutElement circle{frame->x + (MinimapCluster::CenterX - Radius) * frame->scale,
        frame->y + (MinimapCluster::CenterY - Radius) * frame->scale, 2 * Radius * frame->scale,
        2 * Radius * frame->scale, frame->scale};
    GameplaySoloHud::renderAlertGlow(context, circle, 9.0f * frame->scale,
        GameplaySoloHud::soloAlert(context, *pMember, nearestHostile, engagementRange));
}

// An amount shortened for the plate, rounded down: 12.5k, 125k, 1.25M, 12.5M, 125M.
std::string compactLedgerAmount(int64_t amount)
{
    const bool millions = amount >= 1000000;
    const double value = double(amount) / (millions ? 1000000.0 : 1000.0);
    const int decimals = value >= 100 ? 0 : value >= 10 ? 1 : 2;
    const double factor = std::pow(10.0, decimals);
    char buffer[32] = {};
    std::snprintf(buffer, sizeof(buffer), "%.*f", decimals, std::floor(value * factor) / factor);
    return millions ? Engine::tr("{amount}M", {{"amount", std::string(buffer)}})
                    : Engine::tr("{amount}k", {{"amount", std::string(buffer)}});
}

// The status cluster round the minimap (MinimapClusterLayout.h), in every play mode: the gold · time · food plate over
// the map and the five command studs on its right rim. The time is the clock's label; the buff medallions (off a solo
// run) are GameplayBuffHud's.
void renderMinimapCluster(GameplayScreenRuntime &context, const Party &party, int width, int height,
    float pointerX, float pointerY)
{
    const std::optional<GameplayResolvedHudLayoutElement> frame =
        context.resolveHudLayoutElement("OutdoorMinimapFrame", width, height, 0, 0);
    if (!frame)
    {
        return;
    }
    const float scale = frame->scale;
    const auto place = [&](const MinimapCluster::Rect &rect)
    {
        return GameplayResolvedHudLayoutElement{frame->x + rect.x * scale, frame->y + rect.y * scale,
            rect.width * scale, rect.height * scale, scale};
    };
    // The plate (its art keeps a shadow in a margin round it) and a diamond either side of the time.
    const MinimapCluster::Rect plate = MinimapCluster::ledger();
    constexpr float Margin = MinimapCluster::LedgerArtMargin;
    GameplayUiSkin::renderTexture(context, "obsidian_hud_ledger_plate",
        place({plate.x - Margin, plate.y - Margin, plate.width + 2 * Margin, plate.height + 2 * Margin}));
    for (const float side : {-1.0f, 1.0f})
    {
        constexpr float Size = MinimapCluster::LedgerDividerSize;
        GameplayUiSkin::renderTexture(context, "obsidian_hud_selection_diamond",
            place({MinimapCluster::CenterX + side * MinimapCluster::LedgerDividerOffset - Size * 0.5f,
                plate.centerY() - Size * 0.5f, Size, Size}));
    }
    // Gold and food: the icon and the number centred together in their part of the plate.
    for (const bool gold : {true, false})
    {
        const UiLayoutManager::LayoutElement *pLabel =
            context.findHudLayoutElement(gold ? "OutdoorGoldLabel" : "OutdoorFoodLabel");
        if (pLabel == nullptr)
        {
            continue;
        }
        // A number too wide for its part shrinks to three quarters of its size, then shortens ("1.20M") to fit.
        const MinimapCluster::Rect segment = gold ? MinimapCluster::goldSegment() : MinimapCluster::foodSegment();
        const float available = segment.width - MinimapCluster::LedgerIconWidth - MinimapCluster::LedgerIconGap - 2;
        const int64_t amount = int64_t(gold ? party.gold() : party.food());
        UiLayoutManager::LayoutElement label = *pLabel;
        std::string text = std::to_string(amount);
        float textWidth = context.measureHudTextWidth(label.fontName, text) * label.textScale;
        if (textWidth * 0.75f > available)
        {
            text = compactLedgerAmount(amount);
            textWidth = context.measureHudTextWidth(label.fontName, text) * label.textScale;
        }
        if (textWidth > available)
        {
            label.textScale *= available / textWidth;
            textWidth = available;
        }
        const float left = segment.centerX()
            - (MinimapCluster::LedgerIconWidth + MinimapCluster::LedgerIconGap + textWidth) * 0.5f;
        GameplayUiSkin::renderTexture(context, gold ? "scorebg_gold" : "scorebg_food",
            place({left, plate.centerY() - MinimapCluster::LedgerIconHeight * 0.5f, MinimapCluster::LedgerIconWidth,
                MinimapCluster::LedgerIconHeight}));
        const float textLeft = left + MinimapCluster::LedgerIconWidth + MinimapCluster::LedgerIconGap;
        context.renderLayoutLabel(label, place({textLeft - 1, plate.y, textWidth + 2, plate.height}), text);
    }
    // The commands' studs (the buttons keep their ids, input and tooltips; the resolver puts them on the rim).
    static constexpr std::array<std::pair<const char *, const char *>, MinimapCluster::CommandCount> Commands = {{
        {"OutdoorButtonBooks", "ObsidianCommandIconBooks"},
        {"OutdoorButtonQuickReference", "ObsidianCommandIconQuickReference"},
        {"OutdoorButtonStatistics", "ObsidianCommandIconStatistics"},
        {"OutdoorButtonRest", "ObsidianCommandIconRest"},
        {"OutdoorButtonOptions", "ObsidianCommandIconOptions"}}};
    for (const auto &[pButton, pIcon] : Commands)
    {
        if (!MinimapCluster::CommandStudsShown)
        {
            break;
        }

        const std::optional<GameplayResolvedHudLayoutElement> stud =
            context.resolveHudLayoutElement(pButton, width, height, 0, 0);
        const std::optional<GameplayResolvedHudLayoutElement> icon =
            context.resolveHudLayoutElement(pIcon, width, height, 0, 0);
        const UiLayoutManager::LayoutElement *pIconLayout = context.findHudLayoutElement(pIcon);
        if (!stud || !icon || pIconLayout == nullptr)
        {
            continue;
        }
        const bool hovered = context.isPointerInsideResolvedElement(*stud, pointerX, pointerY);
        const float side = stud->width * MinimapCluster::StudArtCanvas;
        GameplayUiSkin::renderTexture(context, hovered ? "obsidian_hud_stud_hover" : "obsidian_hud_stud",
            {stud->x - (side - stud->width) * 0.5f, stud->y - (side - stud->height) * 0.5f, side, side, scale});
        GameplayUiSkin::renderTexture(context, pIconLayout->primaryAsset, *icon);
    }
}

// The HP arc's short damage trail: where the arc stood before the latest loss, fading over 96 ticks.
float updatePortraitHealthTrail(GameplayPortraitMeterState &meter, float health, uint32_t nowTicks)
{
    if (meter.health >= 0 && health < meter.health)
    {
        meter.damageFrom = meter.health;
        meter.damagedTicks = nowTicks;
    }
    meter.health = health;
    return health + std::max(0.0f, meter.damageFrom - health)
        * std::max(0.0f, 1.0f - (nowTicks - meter.damagedTicks) / 96.0f);
}

// The MM9 hirelings at the right screen edge (devdocs/mm9/MM9_HIRELINGS_PLAN.md phase 6; the study
// level_generation/ui/mm9_hirelings_20261106, revision 2): the basebar's panel around one slot per hireling, each the
// animated face in the party's ellipse and rim, the party's HP arc on the left (no mana), the aggro diamond with its
// recovery ring and the personal-buff medallion; greyed while it cannot act (a dead hireling keeps its face), the
// party's selection rim and diamond while it is the active combatant.
void renderMm9HirelingRail(
    GameplayScreenRuntime &context,
    int width,
    int height,
    size_t selectedCombatant,
    bool showSelection,
    float nearestHostile,
    float engagementRange)
{
    const Party &party = *context.partyReadOnly();
    const std::vector<Mm9PartyHireling> &hirelings = party.hirelings();
    const size_t count = std::min(hirelings.size(), Party::MaxMm9Hirelings);
    const std::optional<GameplayResolvedHudLayoutElement> rail =
        context.resolveHudLayoutElement("Mm9HirelingRail", width, height, 0, 0);
    const std::optional<GameplayResolvedHudLayoutElement> firstSlot = context.resolveHirelingSlotRect(width, height, 0);
    const std::optional<GameplayResolvedHudLayoutElement> lastSlot =
        count > 0 ? context.resolveHirelingSlotRect(width, height, count - 1) : std::nullopt;
    if (!rail || !firstSlot || !lastSlot)
    {
        return;
    }
    const Mm9HirelingRailRect panel = mm9HirelingRailPanel({rail->x, rail->y, rail->width, rail->height},
        {firstSlot->x, firstSlot->y, firstSlot->width, firstSlot->height},
        {lastSlot->x, lastSlot->y, lastSlot->width, lastSlot->height});
    // Half a unit past the right edge, so no frame seam shows at the screen's edge.
    GameplayUiSkin::renderPanel(context,
        {panel.x, panel.y, panel.width + 0.5f * rail->scale, panel.height, rail->scale}, false, 0.75f);

    // The party's rim strokes at the hireling face's size (34 of a party face's 47.52 units).
    constexpr float PortraitScale = 34.0f / 47.52f;
    GameplayUiRuntime &uiRuntime = context.gameplayUiRuntime();
    for (size_t i = 0; i < count; ++i)
    {
        const size_t combatantIndex = party.members().size() + i;
        const Character &hireling = hirelings[i].character;
        const std::string id = "Mm9Hireling" + std::to_string(i + 1);
        const std::optional<GameplayResolvedHudLayoutElement> face =
            context.resolveHudLayoutElement(id + "Face", width, height, 0, 0);
        // A dead or eradicated hireling stays on the rail with its own face, greyed (the user, 2026-11-06), not the
        // members' tombstone and ashes.
        const bool down = hireling.portraitState == PortraitId::Dead
            || hireling.portraitState == PortraitId::Eradicated;
        const std::optional<GameplayHudTextureHandle> portrait = uiRuntime.ensureHudTextureLoaded(
            down ? hireling.portraitTextureName : context.resolvePortraitTextureName(hireling));
        if (portrait && face)
        {
            bgfx::TextureHandle texture = portrait->textureHandle;
            if (party.hasCharacterBuff(combatantIndex, CharacterBuffId::Mistform)
                || party.hasPartyBuff(PartyBuffId::Invisibility))
            {
                texture = uiRuntime.ensureHudTextureColorModulated(*portrait, TranslucentPortraitModulationAbgr);
            }
            if (!GameMechanics::canAct(hireling))
            {
                texture = uiRuntime.ensureHudTextureColorModulated(*portrait, 0xff888888u);
            }
            uiRuntime.submitHudTexturedEllipse(texture, face->x, face->y, face->width, face->height);
            context.renderPortraitFx(combatantIndex, face->x, face->y, face->width, face->height);
        }

        const bool selected = showSelection && combatantIndex == selectedCombatant;
        const UiLayoutManager::LayoutElement *pRimLayout = context.findHudLayoutElement(id + "Rim");
        const std::optional<GameplayResolvedHudLayoutElement> rim =
            context.resolveHudLayoutElement(id + "Rim", width, height, 0, 0);
        if (pRimLayout != nullptr && pRimLayout->meterArc && rim)
        {
            const UiLayoutManager::MeterArc &arc = *pRimLayout->meterArc;
            GameplayUiSkin::renderArc(context, *rim, 2.8f * PortraitScale, arc.startDegrees, arc.sweepDegrees,
                GameplayUiSkin::ArcMaterial::Track);
            GameplayUiSkin::renderArc(context, *rim, selected ? 1.5f * PortraitScale : arc.strokeWidth,
                arc.startDegrees, arc.sweepDegrees,
                selected ? GameplayUiSkin::ArcMaterial::SelectedRim : GameplayUiSkin::ArcMaterial::NormalRim);
        }
        if (selected)
        {
            const std::optional<GameplayResolvedHudLayoutElement> diamond =
                context.resolveHudLayoutElement(id + "Selection", width, height, 0, 0);
            const UiLayoutManager::LayoutElement *pDiamondLayout = context.findHudLayoutElement(id + "Selection");
            const std::optional<GameplayHudTextureHandle> diamondArt = pDiamondLayout != nullptr
                ? uiRuntime.ensureHudTextureLoaded(pDiamondLayout->primaryAsset) : std::nullopt;
            if (diamond && diamondArt)
            {
                context.submitHudTexturedQuad(*diamondArt, diamond->x, diamond->y, diamond->width, diamond->height);
            }
        }

        GameplayPortraitMeterState &meter = uiRuntime.portraitPresentationState().meters[combatantIndex];
        renderPortraitReadiness(context, context.resolveHudLayoutElement(id + "Readiness", width, height, 0, 0),
            hireling, nearestHostile, engagementRange, meter);

        bool buffed = false;
        for (size_t b = 0; b < CharacterBuffCount; ++b)
        {
            buffed = buffed || party.hasCharacterBuff(combatantIndex, static_cast<CharacterBuffId>(b));
        }
        const UiLayoutManager::LayoutElement *pBuffLayout = context.findHudLayoutElement(id + "PersonalBuffs");
        const std::optional<GameplayResolvedHudLayoutElement> buffRect =
            context.resolveHudLayoutElement(id + "PersonalBuffs", width, height, 0, 0);
        const std::optional<GameplayHudTextureHandle> buffArt = buffed && pBuffLayout != nullptr
            ? uiRuntime.ensureHudTextureLoaded(pBuffLayout->primaryAsset) : std::nullopt;
        if (buffRect && buffArt)
        {
            context.submitHudTexturedQuad(*buffArt, buffRect->x, buffRect->y, buffRect->width, buffRect->height);
        }

        const UiLayoutManager::LayoutElement *pHealthLayout = context.findHudLayoutElement(id + "Health");
        const std::optional<GameplayResolvedHudLayoutElement> healthRect =
            context.resolveHudLayoutElement(id + "Health", width, height, 0, 0);
        if (pHealthLayout == nullptr || !pHealthLayout->meterArc || !healthRect)
        {
            continue;
        }
        const int maximumHealth = GameMechanics::calculateEffectiveCharacterMaxHealth(hireling);
        const float health = std::clamp(float(hireling.health) / std::max(1, maximumHealth), 0.0f, 1.0f);
        const float trail = updatePortraitHealthTrail(meter, health, context.animationTicks());
        const UiLayoutManager::MeterArc &arc = *pHealthLayout->meterArc;
        using GameplayUiSkin::ArcMaterial;
        GameplayUiSkin::renderArc(context, *healthRect, arc.strokeWidth + 1.7f * PortraitScale,
            arc.startDegrees, arc.sweepDegrees, ArcMaterial::TrackEdge);
        GameplayUiSkin::renderArc(context, *healthRect, arc.strokeWidth + 0.5f * PortraitScale,
            arc.startDegrees, arc.sweepDegrees, ArcMaterial::Track);
        if (trail > health)
        {
            GameplayUiSkin::renderArc(context, *healthRect, arc.strokeWidth,
                arc.startDegrees, arc.sweepDegrees, ArcMaterial::Damage, health, trail);
        }
        const GameplayUiSkin::HealthBand band = GameplayUiSkin::healthBand(health);
        if (health > 0)
        {
            GameplayUiSkin::renderArc(context, *healthRect, arc.strokeWidth, arc.startDegrees, arc.sweepDegrees,
                band == GameplayUiSkin::HealthBand::High ? ArcMaterial::HealthHigh
                    : band == GameplayUiSkin::HealthBand::Middle ? ArcMaterial::HealthMiddle
                    : ArcMaterial::HealthLow, 0, health);
        }
    }
}

// The other players of a co-op session at the right screen edge, under the minimap: the hirelings' rail and its
// slots, one a player after the hirelings' own, each the player's face in the party's rim with its health arc on
// the left and its name beside the rail. Greyed while the player is down or its game is loading the map. No room
// is left when the party has three hirelings.
void renderCoopPlayersRail(GameplayScreenRuntime &context, int width, int height)
{
    const std::vector<CoopHudPlayer> &players = context.coopHudPlayers();
    const Party *pParty = context.partyReadOnly();

    if (players.empty() || pParty == nullptr)
    {
        return;
    }

    const size_t firstSlot = std::min(pParty->hirelings().size(), Party::MaxMm9Hirelings);
    const size_t count = std::min(players.size(), Party::MaxMm9Hirelings - firstSlot);
    const auto slotId = [firstSlot](size_t index) { return "Mm9Hireling" + std::to_string(firstSlot + index + 1); };
    const std::optional<GameplayResolvedHudLayoutElement> rail =
        context.resolveHudLayoutElement("Mm9HirelingRail", width, height, 0, 0);
    const std::optional<GameplayResolvedHudLayoutElement> first =
        count > 0 ? context.resolveHudLayoutElement(slotId(0), width, height, 0, 0) : std::nullopt;
    const std::optional<GameplayResolvedHudLayoutElement> last =
        count > 0 ? context.resolveHudLayoutElement(slotId(count - 1), width, height, 0, 0) : std::nullopt;

    if (!rail || !first || !last)
    {
        return;
    }

    // The players' own panel: from above their first slot to under their last.
    const float band = 8.0f * rail->scale;
    GameplayUiSkin::renderPanel(context,
        {rail->x, first->y - band, rail->width + 0.5f * rail->scale, last->y + last->height - first->y + 2.0f * band,
            rail->scale},
        false, 0.75f);

    constexpr float PortraitScale = 34.0f / 47.52f;
    constexpr const char *NameFont = GameplayUiSkin::CombatFontName;
    constexpr uint32_t NameColor = 0xffc8f0ffu;
    constexpr uint32_t DownColor = 0xff6060e0u;
    GameplayUiRuntime &uiRuntime = context.gameplayUiRuntime();
    using GameplayUiSkin::ArcMaterial;

    for (size_t i = 0; i < count; ++i)
    {
        const CoopHudPlayer &player = players[i];
        const std::string id = slotId(i);
        const std::optional<GameplayResolvedHudLayoutElement> face =
            context.resolveHudLayoutElement(id + "Face", width, height, 0, 0);
        const std::optional<GameplayHudTextureHandle> portrait = uiRuntime.ensureHudTextureLoaded(
            player.portraitTextureName);

        if (portrait && face)
        {
            const bgfx::TextureHandle texture = player.down || player.loadingMap
                ? uiRuntime.ensureHudTextureColorModulated(*portrait, 0xff888888u)
                : portrait->textureHandle;
            uiRuntime.submitHudTexturedEllipse(texture, face->x, face->y, face->width, face->height);
        }

        const UiLayoutManager::LayoutElement *pRimLayout = context.findHudLayoutElement(id + "Rim");
        const std::optional<GameplayResolvedHudLayoutElement> rim =
            context.resolveHudLayoutElement(id + "Rim", width, height, 0, 0);

        if (pRimLayout != nullptr && pRimLayout->meterArc && rim)
        {
            const UiLayoutManager::MeterArc &arc = *pRimLayout->meterArc;
            GameplayUiSkin::renderArc(context, *rim, 2.8f * PortraitScale, arc.startDegrees, arc.sweepDegrees,
                ArcMaterial::Track);
            GameplayUiSkin::renderArc(context, *rim, arc.strokeWidth, arc.startDegrees, arc.sweepDegrees,
                ArcMaterial::NormalRim);
        }

        const UiLayoutManager::LayoutElement *pHealthLayout = context.findHudLayoutElement(id + "Health");
        const std::optional<GameplayResolvedHudLayoutElement> healthRect =
            context.resolveHudLayoutElement(id + "Health", width, height, 0, 0);

        if (pHealthLayout != nullptr && pHealthLayout->meterArc && healthRect)
        {
            const UiLayoutManager::MeterArc &arc = *pHealthLayout->meterArc;
            GameplayUiSkin::renderArc(context, *healthRect, arc.strokeWidth + 1.7f * PortraitScale,
                arc.startDegrees, arc.sweepDegrees, ArcMaterial::TrackEdge);
            GameplayUiSkin::renderArc(context, *healthRect, arc.strokeWidth + 0.5f * PortraitScale,
                arc.startDegrees, arc.sweepDegrees, ArcMaterial::Track);

            if (player.healthShare > 0.0f)
            {
                const GameplayUiSkin::HealthBand healthBand = GameplayUiSkin::healthBand(player.healthShare);
                GameplayUiSkin::renderArc(context, *healthRect, arc.strokeWidth, arc.startDegrees, arc.sweepDegrees,
                    healthBand == GameplayUiSkin::HealthBand::High ? ArcMaterial::HealthHigh
                        : healthBand == GameplayUiSkin::HealthBand::Middle ? ArcMaterial::HealthMiddle
                        : ArcMaterial::HealthLow, 0, player.healthShare);
            }
        }

        // Its spell points on the other side of the face, the health arc mirrored, as on the party's portraits.
        if (pHealthLayout != nullptr && pHealthLayout->meterArc && healthRect && player.spellPointShare)
        {
            const UiLayoutManager::MeterArc &arc = *pHealthLayout->meterArc;
            const float start = 180.0f - arc.startDegrees;
            const float sweep = -arc.sweepDegrees;
            GameplayUiSkin::renderArc(context, *healthRect, arc.strokeWidth + 1.7f * PortraitScale, start, sweep,
                ArcMaterial::TrackEdge);
            GameplayUiSkin::renderArc(context, *healthRect, arc.strokeWidth + 0.5f * PortraitScale, start, sweep,
                ArcMaterial::Track);

            if (player.classBarColors)
            {
                // A class bar in its colours, glowing while full.
                if (*player.spellPointShare >= 1.0f)
                {
                    GameplayUiSkin::renderArcGlow(context, *healthRect, arc.strokeWidth, start, sweep,
                        (*player.classBarColors)[0]);
                }
                if (*player.spellPointShare > 0.0f)
                {
                    GameplayUiSkin::renderColoredArc(context, *healthRect, arc.strokeWidth, start, sweep,
                        *player.classBarColors, 0, *player.spellPointShare);
                }
            }
            else if (*player.spellPointShare > 0.0f)
            {
                GameplayUiSkin::renderArc(context, *healthRect, arc.strokeWidth, start, sweep, ArcMaterial::Mana, 0,
                    *player.spellPointShare);
            }
        }

        const std::optional<GameplayResolvedHudLayoutElement> slot =
            context.resolveHudLayoutElement(id, width, height, 0, 0);
        // A player with a party: its other members as small faces in a row to the left of the rail, the nearest to
        // the first member first, each the slot's own face and health arc at MateScale. The name stands left of them.
        constexpr float MateScale = 0.66f;
        constexpr float MateStep = 40.0f;
        float namesRight = rail->x - 4.0f * rail->scale;
        // Over a full screen (a conversation, the travel vote) only the rail itself is drawn: what stands left of
        // it would lie on the screen's frame.
        const bool plainGameplay = context.currentHudScreenState() == GameplayHudScreenState::Gameplay;

        if (plainGameplay && slot && face && healthRect && pHealthLayout != nullptr && pHealthLayout->meterArc)
        {
            const UiLayoutManager::MeterArc &arc = *pHealthLayout->meterArc;
            const float step = MateStep * MateScale * slot->scale;
            const float top = slot->y + slot->height * (1.0f - MateScale) * 0.5f;

            for (size_t mateIndex = 0; mateIndex < player.mates.size(); ++mateIndex)
            {
                const CoopHudPlayer::Mate &mate = player.mates[mateIndex];
                const float left = rail->x - 2.0f * rail->scale - step * float(mateIndex + 1);
                // An element of the slot, as it lies in the small copy of the slot at (left, top).
                const auto small = [&](const GameplayResolvedHudLayoutElement &element)
                {
                    GameplayResolvedHudLayoutElement copy = element;
                    copy.x = left + (element.x - healthRect->x) * MateScale;
                    copy.y = top + (element.y - slot->y) * MateScale;
                    copy.width = element.width * MateScale;
                    copy.height = element.height * MateScale;
                    copy.scale = element.scale * MateScale;
                    return copy;
                };
                const GameplayResolvedHudLayoutElement mateFace = small(*face);
                const GameplayResolvedHudLayoutElement mateHealth = small(*healthRect);
                const std::optional<GameplayHudTextureHandle> matePortrait =
                    uiRuntime.ensureHudTextureLoaded(mate.portraitTextureName);

                if (matePortrait)
                {
                    const bgfx::TextureHandle texture = mate.down || player.loadingMap
                        ? uiRuntime.ensureHudTextureColorModulated(*matePortrait, 0xff888888u)
                        : matePortrait->textureHandle;
                    uiRuntime.submitHudTexturedEllipse(texture, mateFace.x, mateFace.y, mateFace.width,
                        mateFace.height);
                }

                GameplayUiSkin::renderArc(context, mateHealth, arc.strokeWidth + 0.5f * PortraitScale,
                    arc.startDegrees, arc.sweepDegrees, ArcMaterial::Track);

                if (mate.healthShare > 0.0f)
                {
                    const GameplayUiSkin::HealthBand mateBand = GameplayUiSkin::healthBand(mate.healthShare);
                    GameplayUiSkin::renderArc(context, mateHealth, arc.strokeWidth, arc.startDegrees,
                        arc.sweepDegrees,
                        mateBand == GameplayUiSkin::HealthBand::High ? ArcMaterial::HealthHigh
                            : mateBand == GameplayUiSkin::HealthBand::Middle ? ArcMaterial::HealthMiddle
                            : ArcMaterial::HealthLow, 0, mate.healthShare);
                }

                namesRight = std::min(namesRight, left - 2.0f * rail->scale);
            }
        }

        // The name to the left of the rail (and of the party's small faces), level with the face; under it what
        // ails the character.
        if (plainGameplay && slot && !player.name.empty())
        {
            const float scale = 0.5f * rail->scale;
            const float nameWidth = context.measureHudTextWidth(NameFont, player.name) * scale;
            const float lineHeight = float(context.hudFontHeight(NameFont)) * scale;
            const float nameY = slot->y + (slot->height - lineHeight) * 0.5f
                - (player.condition.empty() ? 0.0f : lineHeight * 0.45f);
            context.renderHudTextLine(NameFont, player.down ? DownColor : NameColor, player.name,
                namesRight - nameWidth, nameY, scale);

            if (!player.condition.empty())
            {
                const float conditionScale = scale * 0.85f;
                const float conditionWidth = context.measureHudTextWidth(NameFont, player.condition) * conditionScale;
                context.renderHudTextLine(NameFont, DownColor, player.condition,
                    namesRight - conditionWidth, nameY + lineHeight * 0.95f, conditionScale);
            }
        }
    }
}

} // namespace

void GameplayUiRenderer::renderGameplayHudArt(GameplayScreenRuntime &context, int width, int height)
{
    Party *pParty = context.party();
    if (pParty == nullptr || !context.hasHudRenderResources() || width <= 0 || height <= 0)
    {
        return;
    }
    context.prepareHudView(width, height);
    const GameplayHudScreenState hudScreenState = context.currentHudScreenState();
    const bool isLimitedOverlayHud = isOverlayHudState(hudScreenState)
        && !activeEventDialogPreservesGameplayHud(context.activeEventDialog());
    const GameplayHudLayoutMode gameplayHudLayout = isLimitedOverlayHud
        ? GameplayHudLayoutMode::Overlay : GameplayHudLayoutMode::Widescreen;
    const Party &party = *pParty;
    const std::vector<Character> &members = party.members();
    context.fxService().consumePendingEventFxRequests(context);
    const float uiScale = static_cast<float>(height) / 480.0f;
    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float characterMouseX = pointerInput.mouseX;
    const float characterMouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;
    // A world without the MM6-MM8 followers (MM9) shows neither their button nor their panel.
    const bool followersShown = party.npcFollowersActive();
    const bool followerPanelOpen = followersShown && context.interactionState().followerPanelOpen;
    std::vector<HiredNpcFollowerView> followerViews;
    if (!isLimitedOverlayHud && followerPanelOpen && context.worldRuntime() != nullptr
        && context.worldRuntime()->eventRuntimeState() != nullptr && context.npcDialogTable() != nullptr
        && context.mergedNpcProfessionTable() != nullptr)
    {
        followerViews = buildHiredNpcFollowerViews(*context.worldRuntime()->eventRuntimeState(), &party,
            *context.npcDialogTable(), *context.mergedNpcProfessionTable());
        const size_t maximumOffset = followerViews.size() > 3 ? followerViews.size() - 3 : 0;
        context.interactionState().followerPanelScrollOffset =
            std::min(context.interactionState().followerPanelScrollOffset, maximumOffset);
    }
    thread_local std::vector<GameplayHudBatchQuad> queuedHudQuads;
    queuedHudQuads.clear();
    const auto flushQueuedHudQuads = [&context, width, height]()
    {
        context.submitHudQuadBatch(queuedHudQuads);
        queuedHudQuads.clear();
    };
    const auto draw = [&](const std::string &id, const std::string &asset = std::string{})
    {
        const UiLayoutManager::LayoutElement *pLayout = context.findHudLayoutElement(id);
        const std::optional<GameplayResolvedHudLayoutElement> rect =
            context.resolveHudLayoutElement(id, width, height, 0.0f, 0.0f);
        if (pLayout == nullptr || !rect)
        {
            return;
        }
        const std::optional<GameplayHudTextureHandle> texture = context.gameplayUiRuntime().ensureHudTextureLoaded(
            asset.empty() ? pLayout->primaryAsset : asset);
        if (texture)
        {
            context.submitHudTexturedQuad(*texture, rect->x, rect->y, rect->width, rect->height);
        }
    };
    const auto label = [&](const std::string &id, const std::string &text)
    {
        const UiLayoutManager::LayoutElement *pLayout = context.findHudLayoutElement(id);
        const std::optional<GameplayResolvedHudLayoutElement> rect =
            context.resolveHudLayoutElement(id, width, height, 0.0f, 0.0f);
        if (pLayout != nullptr && rect)
        {
            context.renderLayoutLabel(*pLayout, *rect, text);
        }
    };
    const bool partyFrameHidden = activeEventDialogHidesPartyFrame(context.activeEventDialog());
    if (isLimitedOverlayHud)
    {
        draw("OutdoorBasebar");
    }
    else if (!partyFrameHidden && !context.soloHud()
        && (context.settingsSnapshot().partyFrame || hudScreenState != GameplayHudScreenState::Gameplay))
    {
        // The frame setting applies to plain gameplay only; dialogues and other screens over the HUD keep it. A solo
        // HUD has no frame at the bottom: its bar is a column on the left (GameplaySoloHud).
        const std::optional<GameplayResolvedHudLayoutElement> basebar =
            context.resolveHudLayoutElement("OutdoorGameplayBasebar", width, height, 0, 0);
        if (basebar)
        {
            GameplayUiSkin::renderPartyBasebar(context, *basebar);
        }
    }
    // The breath meter (scene water volumes; MM9's hud\breathmeter) while the party's eye is under water, draining
    // over its 15 seconds of breath: a small Carved Obsidian plate centred above the party basebar, "Breath" and a
    // brass-rimmed track whose fill turns from water blue to amber at a third and coral when it is out.
    if (!isLimitedOverlayHud && hudScreenState == GameplayHudScreenState::Gameplay && context.worldRuntime() != nullptr)
    {
        const std::optional<float> breath = context.worldRuntime()->partyBreathFraction();
        const std::optional<GameplayResolvedHudLayoutElement> basebar = breath
            ? context.resolveHudLayoutElement("OutdoorGameplayBasebar", width, height, 0, 0)
            : std::nullopt;
        if (basebar)
        {
            renderBreathMeter(context, *basebar, std::clamp(*breath, 0.0f, 1.0f), basebar->scale);
        }
    }
    // An acting MM9 hireling has the selection on the plain HUD; the screens over it keep the last active member.
    size_t selected = isLimitedOverlayHud ? party.activeMemberIndex() : party.activeCombatantIndex();
    const GameplayUiController::CharacterScreenState &characterScreen = context.characterScreenReadOnly();
    if (characterScreen.open && characterScreen.source == GameplayUiController::CharacterScreenSource::Party)
    {
        selected = characterScreen.sourceIndex;
    }
    bool hasReadyMember = false;
    for (size_t combatant = 0; combatant < party.actingCombatantCount() && !hasReadyMember; ++combatant)
    {
        const Character &member = *party.combatant(combatant);
        hasReadyMember = GameMechanics::canAct(member) && member.recoverySecondsRemaining <= 0;
    }
    const bool showSelection = isLimitedOverlayHud || hasReadyMember;
    const float nearestHostile = context.worldRuntime() != nullptr
        ? nearestHostileDistanceToParty(*context.worldRuntime())
        : std::numeric_limits<float>::max();
    const float engagementRange = context.worldRuntime() != nullptr ? context.worldRuntime()->partyEngagementRange()
        : 10240.0f;
    // A solo run draws its unit frame and action bar (GameplaySoloHud) in place of the portraits on plain play.
    const bool soloHud = !isLimitedOverlayHud && context.soloHud();
    const size_t portraitCount = partyFrameHidden || soloHud ? 0 : std::min(size_t{5}, members.size());
    for (size_t i = 0; i < portraitCount; ++i)
    {
        const Character &member = members[i];
        const std::string id = std::string(isLimitedOverlayHud ? "ObsidianOverlayPc" : "ObsidianPc")
            + std::to_string(i + 1);
        const std::optional<GameplayResolvedHudLayoutElement> face = context.resolvePartyPortraitRect(width, height, i);
        const std::optional<GameplayHudTextureHandle> portrait =
            context.gameplayUiRuntime().ensureHudTextureLoaded(context.resolvePortraitTextureName(member));
        // Without the frame, each portrait keeps a dark obsidian backing the size of its rim, so portraits with a
        // transparent background (the God Lich's) and the arcs do not stand on the scene (user, 2026-11-02).
        if (face && !isLimitedOverlayHud && hudScreenState == GameplayHudScreenState::Gameplay
            && !context.settingsSnapshot().partyFrame)
        {
            const std::optional<GameplayResolvedHudLayoutElement> backing =
                context.resolveHudLayoutElement(id + "Rim", width, height, 0, 0);
            const std::optional<GameplayHudTextureHandle> fill =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__portrait_backing__", 0xe8141a19u);
            if (backing && fill)
            {
                context.gameplayUiRuntime().submitHudTexturedEllipse(fill->textureHandle, backing->x, backing->y,
                    backing->width, backing->height);
            }
        }
        if (portrait && face)
        {
            bgfx::TextureHandle texture = portrait->textureHandle;
            // Mistform and party invisibility both show the portrait at half opacity.
            if (party.hasCharacterBuff(i, CharacterBuffId::Mistform) || party.hasPartyBuff(PartyBuffId::Invisibility))
            {
                texture = context.gameplayUiRuntime().ensureHudTextureColorModulated(
                    *portrait, TranslucentPortraitModulationAbgr);
            }
            if (!GameMechanics::canAct(member))
            {
                texture = context.gameplayUiRuntime().ensureHudTextureColorModulated(*portrait, 0xff888888u);
            }
            context.gameplayUiRuntime().submitHudTexturedEllipse(texture, face->x, face->y, face->width, face->height);
            context.renderPortraitFx(i, face->x, face->y, face->width, face->height);
        }
        const UiLayoutManager::LayoutElement *pRimLayout = context.findHudLayoutElement(id + "Rim");
        const std::optional<GameplayResolvedHudLayoutElement> rim =
            context.resolveHudLayoutElement(id + "Rim", width, height, 0, 0);
        if (pRimLayout != nullptr && pRimLayout->meterArc && rim)
        {
            const UiLayoutManager::MeterArc &arc = *pRimLayout->meterArc;
            GameplayUiSkin::renderArc(context, *rim, 2.8f, arc.startDegrees, arc.sweepDegrees,
                GameplayUiSkin::ArcMaterial::Track);
            const bool selectedRim = showSelection && i == selected;
            GameplayUiSkin::renderArc(context, *rim, selectedRim ? 1.5f : arc.strokeWidth,
                arc.startDegrees, arc.sweepDegrees, selectedRim ? GameplayUiSkin::ArcMaterial::SelectedRim
                    : GameplayUiSkin::ArcMaterial::NormalRim);
        }
        else
        {
            draw(id + "Rim", std::string(isLimitedOverlayHud ? "obsidian_hud_fullscreen_rim_"
                : "obsidian_hud_portrait_rim_") + (showSelection && i == selected ? "selected" : "normal"));
        }
        if (showSelection && i == selected)
        {
            draw(id + "Selection");
        }
        GameplayPortraitMeterState &meter = context.gameplayUiRuntime().portraitPresentationState().meters[i];
        renderPortraitReadiness(context, context.resolveHudLayoutElement(id + "Readiness", width, height, 0, 0),
            member, nearestHostile, engagementRange, meter);
        bool hasPersonalBuff = false;
        for (size_t b = 0; b < CharacterBuffCount; ++b)
        {
            hasPersonalBuff |= party.hasCharacterBuff(i, static_cast<CharacterBuffId>(b));
        }
        // Potions a ruleset times on the member show as personal buffs too.
        hasPersonalBuff = hasPersonalBuff || !gameplayPotionEffectLines(member, nullptr).empty()
            || !gameplayUnslottedAuraLines(party, member, nullptr).empty();

        if (hasPersonalBuff)
        {
            draw(id + "PersonalBuffs");
        }

        // The class counter's gems beside the HP arc (MAW's combo points and Elementalist stacks).
        if (const PortraitCounter counter = party.rules().classes.portraitCounter(member);
            counter.kind != PortraitCounterKind::None)
        {
            const UiLayoutManager::LayoutElement *pHealthLayout = context.findHudLayoutElement(id + "Health");
            const std::optional<GameplayResolvedHudLayoutElement> healthArc =
                context.resolveHudLayoutElement(id + "Health", width, height, 0, 0);
            if (pHealthLayout != nullptr && pHealthLayout->meterArc && healthArc)
            {
                renderPortraitCounterGems(context, counter, *healthArc, pHealthLayout->meterArc->strokeWidth,
                    id + "Counter");
            }
        }
        const int maximumHealth = GameMechanics::calculateEffectiveCharacterMaxHealth(member);
        const int maximumMana = GameMechanics::calculateEffectiveCharacterMaxSpellPoints(member);
        // A class whose bar replaces spell points (ClassResources.h) has its bar in the SP gauge's place and shape,
        // in the bar's colours, glowing while full.
        const ClassResourceDefinition *pClassBar = classResourceOf(member);
        // Frenzy (ClassAbilityLooks.h): both gauges glow blood red round the portrait while it rages.
        const bool frenzy = pClassBar != nullptr && ClassAbilities::frenzyRunning(member);
        const float health = std::clamp(float(member.health) / std::max(1, maximumHealth), 0.0f, 1.0f);
        const float mana = pClassBar != nullptr ? ClassResources::share(member)
            : std::clamp(float(member.spellPoints) / std::max(1, maximumMana), 0.0f, 1.0f);
        const float trail = updatePortraitHealthTrail(meter, health, context.animationTicks());
        for (bool isHealth : {true, false})
        {
            if (!isHealth && maximumMana <= 0 && pClassBar == nullptr)
            {
                continue;
            }
            const std::string meterId = id + (isHealth ? "Health" : "Mana");
            const float amount = isHealth ? health : mana;
            const std::optional<GameplayResolvedHudLayoutElement> rect =
                context.resolveHudLayoutElement(meterId, width, height, 0, 0);
            if (!rect)
            {
                continue;
            }
            const UiLayoutManager::LayoutElement *pMeterLayout = context.findHudLayoutElement(meterId);
            if (pMeterLayout != nullptr && pMeterLayout->meterArc)
            {
                const UiLayoutManager::MeterArc &arc = *pMeterLayout->meterArc;
                using GameplayUiSkin::ArcMaterial;
                GameplayUiSkin::renderArc(context, *rect, arc.strokeWidth + 1.7f,
                    arc.startDegrees, arc.sweepDegrees, ArcMaterial::TrackEdge);
                GameplayUiSkin::renderArc(context, *rect, arc.strokeWidth + 0.5f,
                    arc.startDegrees, arc.sweepDegrees, ArcMaterial::Track);
                if (frenzy)
                {
                    GameplayUiSkin::renderArcGlow(context, *rect, arc.strokeWidth, arc.startDegrees,
                        arc.sweepDegrees, ClassAbilityLooks::FrenzyGlowColor);
                }
                // The end of the gauge the member's auras hold, which the pool cannot fill.
                const int reservedPoints = isHealth ? party.rules().spells.reservedHitPoints(party, i)
                    : pClassBar != nullptr ? 0 : party.rules().spells.reservedSpellPoints(party, i);
                const float reserved = std::clamp(
                    float(reservedPoints) / std::max(1, isHealth ? maximumHealth : maximumMana), 0.0f, 1.0f);
                if (reserved > 0)
                {
                    GameplayUiSkin::renderReservedArc(context, *rect, arc.strokeWidth,
                        arc.startDegrees, arc.sweepDegrees, 1 - reserved, isHealth);
                }
                if (isHealth && trail > health)
                {
                    GameplayUiSkin::renderArc(context, *rect, arc.strokeWidth,
                        arc.startDegrees, arc.sweepDegrees, ArcMaterial::Damage, health, trail);
                }
                const GameplayUiSkin::HealthBand band = GameplayUiSkin::healthBand(health);
                const ArcMaterial material = !isHealth ? ArcMaterial::Mana
                    : band == GameplayUiSkin::HealthBand::High ? ArcMaterial::HealthHigh
                    : band == GameplayUiSkin::HealthBand::Middle ? ArcMaterial::HealthMiddle
                    : ArcMaterial::HealthLow;
                if (!isHealth && pClassBar != nullptr)
                {
                    if (ClassResources::full(member))
                    {
                        GameplayUiSkin::renderArcGlow(context, *rect, arc.strokeWidth,
                            arc.startDegrees, arc.sweepDegrees, pClassBar->colors[0]);
                    }
                    if (amount > 0)
                    {
                        GameplayUiSkin::renderColoredArc(context, *rect, arc.strokeWidth,
                            arc.startDegrees, arc.sweepDegrees, pClassBar->colors, 0, amount);
                    }
                }
                else if (amount > 0)
                {
                    GameplayUiSkin::renderArc(context, *rect, arc.strokeWidth,
                        arc.startDegrees, arc.sweepDegrees, material, 0, amount);
                }
                if (reserved > 0)
                {
                    GameplayUiSkin::renderReservedMark(context, *rect, arc.strokeWidth,
                        arc.startDegrees, arc.sweepDegrees, 1 - reserved);
                }
                if (isHealth && member.personalShieldCapacity > 0)
                {
                    // The personal energy shield: a thin cyan rim just outside the HP arc; it flashes white as it
                    // breaks and stays dark while down (COMBAT.md, Party shields).
                    const float offset = (arc.strokeWidth * 0.5f + 1.5f) * rect->scale;
                    const GameplayResolvedHudLayoutElement rim = {rect->x - offset, rect->y - offset,
                        rect->width + 2.0f * offset, rect->height + 2.0f * offset, rect->scale};
                    const float shield = std::clamp(
                        member.personalShield / float(member.personalShieldCapacity), 0.0f, 1.0f);
                    const bool breaking = member.personalShieldSecondsSinceBreak >= 0.0f
                        && member.personalShieldSecondsSinceBreak < 0.4f && shield <= 0.0f;
                    GameplayUiSkin::renderArc(context, rim, 1.3f, arc.startDegrees, arc.sweepDegrees,
                        ArcMaterial::ShieldDown);
                    if (breaking)
                    {
                        GameplayUiSkin::renderArc(context, rim, 1.8f, arc.startDegrees, arc.sweepDegrees,
                            ArcMaterial::ShieldFlash);
                    }
                    else if (shield > 0.0f)
                    {
                        GameplayUiSkin::renderArc(context, rim, 1.3f, arc.startDegrees, arc.sweepDegrees,
                            ArcMaterial::Shield, 0, shield);
                    }
                }
                continue;
            }
            const bool vertical = rect->height > rect->width;
            if (vertical)
            {
                GameplayUiSkin::renderTexture(context, "obsidian_party_meter_track",
                    {rect->x - rect->scale, rect->y - rect->scale,
                        rect->width + 2 * rect->scale, rect->height + 2 * rect->scale, rect->scale});
            }
            else
            {
                draw(meterId, "obsidian_hud_meter_track");
            }
            const std::optional<GameplayHudTextureHandle> texture =
                isHealth ? GameplayUiSkin::healthMeterTexture(context, health, vertical)
                    : pClassBar != nullptr ? GameplayUiSkin::coloredMeterTexture(context, pClassBar->colors, vertical)
                    : context.gameplayUiRuntime().ensureHudTextureLoaded(
                        vertical ? "obsidian_party_meter_sp" : "obsidian_hud_meter_sp");
            if (frenzy)
            {
                GameplayUiSkin::renderMeterGlow(context, *rect, ClassAbilityLooks::FrenzyGlowColor);
            }
            else if (!isHealth && pClassBar != nullptr && ClassResources::full(member))
            {
                GameplayUiSkin::renderMeterGlow(context, *rect, pClassBar->colors[0]);
            }
            if (isHealth && trail > health)
            {
                const std::optional<GameplayHudTextureHandle> damage =
                    context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__obsidian_damage_trail__", 0xff93c7e4u);
                if (damage)
                {
                    const GameplayResolvedHudLayoutElement segment =
                        GameplayUiSkin::meterSegment(*rect, health, trail, vertical);
                    context.submitHudTexturedQuad(*damage, segment.x, segment.y, segment.width, segment.height);
                }
            }
            if (texture && amount > 0)
            {
                const GameplayResolvedHudLayoutElement segment =
                    GameplayUiSkin::meterSegment(*rect, 0, amount, vertical);
                context.gameplayUiRuntime().submitHudTexturedQuad(texture->textureHandle,
                    segment.x, segment.y, segment.width, segment.height,
                    0, vertical ? 1 - amount : 0, vertical ? 1 : amount, 1);
            }
        }
    }
    if (soloHud && !partyFrameHidden)
    {
        flushQueuedHudQuads();
        const Character *pSoloMember = party.activeMember();
        GameplaySoloHud::renderHud(context, width, height, pSoloMember != nullptr
            ? GameplaySoloHud::soloAlert(context, *pSoloMember, nearestHostile, engagementRange)
            : GameplaySoloHud::SoloAlert::Unlit);
    }
    // The Summoner's pets (GameplayPetHud): the basebar's orders compartment and the portraits' badges, or the solo
    // frames under the unit frame; the touch screens' Pet button.
    if (!isLimitedOverlayHud && !partyFrameHidden)
    {
        flushQueuedHudQuads();
        if (soloHud)
        {
            GameplayPetHud::renderSoloPets(context, width, height);
        }
        else
        {
            GameplayPetHud::renderCompartment(context, width, height);
            GameplayPetHud::renderBadges(context, width, height);
        }
        GameplayPetHud::renderTouchPetButton(context, width, height);
    }
    if (isLimitedOverlayHud)
    {
        for (size_t i = members.size(); i < 5; ++i)
        {
            draw("CharShield_" + std::to_string(i + 1));
        }
    }
    else if (!party.hirelings().empty() && !partyFrameHidden)
    {
        renderMm9HirelingRail(context, width, height, selected, showSelection, nearestHostile, engagementRange);
    }

    if (!partyFrameHidden)
    {
        renderCoopPlayersRail(context, width, height);
    }

    GameplayMinimapState minimapState = {};
    bool hasMinimapState = false;
    GameplayResolvedHudLayoutElement minimapOverlay = {};
    // The alert's glow round the minimap: over the map and its rim, under the zoom buttons (drawn as the layout pass
    // reaches them) and the cluster's studs and medallions; once a frame, on plain play.
    bool alertGlowDrawn = isLimitedOverlayHud || context.worldRuntime() == nullptr;
    const auto drawAlertGlow = [&]()
    {
        if (!alertGlowDrawn)
        {
            alertGlowDrawn = true;
            flushQueuedHudQuads();
            renderMinimapAlertGlow(context, party, width, height, nearestHostile, engagementRange);
        }
    };

    for (const GameplayHudLayoutEntry &entry : context.gameplayUiRuntime().gameplayHudLayoutEntries())
    {
        const UiLayoutManager::LayoutElement *pLayout = entry.pLayout;
        const std::string &layoutId = pLayout->id;
        const std::string &normalizedLayoutId = pLayout->normalizedId;
        const std::string &normalizedRoleId = entry.normalizedRoleId;
        if (!pLayout->visible || !entry.visibleIn(gameplayHudLayout, followerPanelOpen))
        {
            continue;
        }
        if (normalizedRoleId.starts_with("outdoorminimapzoom") || normalizedRoleId.starts_with("obsidianmapzoom"))
        {
            drawAlertGlow();
        }
        // The top bar is the minimap cluster's (renderMinimapCluster).
        if (entry.topBar)
        {
            continue;
        }

        // The Pet button is the pet HUD's (GameplayPetHud::renderTouchPetButton: shown only with a pet).
        if (normalizedRoleId == "outdoormobilebuttonpet")
        {
            continue;
        }

        if (normalizedRoleId.starts_with("outdoormobilebutton"))
        {
            const bool flight = normalizedRoleId == "outdoormobilebuttonflyup"
                || normalizedRoleId == "outdoormobilebuttonflydown";
            if (flight && !context.mobileFlightControlsAvailable())
            {
                continue;
            }
            const std::optional<GameplayResolvedHudLayoutElement> rect =
                resolveLayout(context, layoutId, pLayout->width, pLayout->height, width, height);
            if (rect)
            {
                const GameplayInputFrame *pInput = context.currentGameplayInputFrame();
                const bool hovered = context.isPointerInsideResolvedElement(*rect, characterMouseX, characterMouseY);
                const bool held = flight && pInput != nullptr && pInput->action(
                    normalizedRoleId == "outdoormobilebuttonflyup" ? KeyboardAction::FlyUp : KeyboardAction::FlyDown).held;
                const bool resume = normalizedRoleId == "outdoormobilebuttonpause"
                    && context.turnBasedCombatRuntime().active();
                flushQueuedHudQuads();
                GameplayUiSkin::renderIconButton(context, *rect,
                    resume ? "obsidian_action_resume" : pLayout->primaryAsset,
                    hovered, held || (hovered && isLeftMousePressed), resume);
            }
            continue;
        }

        if (!followersShown
            && (normalizedRoleId == "outdoorfollowertoggle" || pLayout->parentId == "OutdoorFollowerToggle"))
        {
            continue;
        }
        if (normalizedRoleId == "outdoorfollowertoggle")
        {
            flushQueuedHudQuads();
            GameplayUiSkin::renderButton(context, layoutId, width, height,
                context.interactionState().followerPanelOpen);
            continue;
        }
        if (pLayout->parentId == "OutdoorFollowerToggle")
        {
            continue; // The button renderer owns its head illustration.
        }
        if (normalizedRoleId == "outdoorfollowerpanel")
        {
            const std::optional<GameplayResolvedHudLayoutElement> rect =
                resolveLayout(context, layoutId, pLayout->width, pLayout->height, width, height);
            if (rect)
            {
                flushQueuedHudQuads();
                GameplayUiSkin::renderPanel(context, *rect);
            }
            continue;
        }
        if (normalizedRoleId == "outdoorfollowerscrollup" || normalizedRoleId == "outdoorfollowerscrolldown")
        {
            const size_t offset = context.interactionState().followerPanelScrollOffset;
            const bool enabled = normalizedRoleId == "outdoorfollowerscrollup"
                ? offset > 0 : offset + 3 < followerViews.size();
            flushQueuedHudQuads();
            GameplayUiSkin::renderButton(context, layoutId, width, height, false, enabled);
            continue;
        }

        if (normalizedRoleId == "outdoorminimap")
        {
            if (!context.tryGetGameplayMinimapState(minimapState) || pLayout->width <= 0.0f || pLayout->height <= 0.0f)
            {
                continue;
            }

            const std::optional<GameplayResolvedHudLayoutElement> resolved =
                resolveLayout(context, layoutId, pLayout->width, pLayout->height, width, height);

            if (!resolved)
            {
                continue;
            }

            const float minimapZoomWidth = minimapState.zoomWidth > 0.0f
                ? minimapState.zoomWidth
                : minimapState.zoom;
            const float minimapZoomHeight = minimapState.zoomHeight > 0.0f
                ? minimapState.zoomHeight
                : minimapState.zoom;
            // The view stays centred on the party, as in MM6-MM8, also where it reaches past the map image (a
            // party near the border of a map whose image has no margin); the map surface colour fills that part.
            minimapState.uSpan = pLayout->width / std::max(1.0f, minimapZoomWidth);
            minimapState.vSpan = pLayout->height / std::max(1.0f, minimapZoomHeight);
            minimapState.u0 = minimapState.partyU - minimapState.uSpan * 0.5f;
            minimapState.v0 = minimapState.partyV - minimapState.vSpan * 0.5f;

            const std::optional<GameplayHudTextureHandle> backgroundTexture =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded(
                    "__obsidian_indoor_minimap_background__", GameplayUiSkin::MapSurface);
            const std::optional<GameplayHudTextureHandle> minimapTexture = minimapState.vectorBackground
                ? std::nullopt
                : context.gameplayUiRuntime().ensureHudTextureLoaded(minimapState.textureName);
            flushQueuedHudQuads();
            if (backgroundTexture)
            {
                context.gameplayUiRuntime().submitHudTexturedEllipse(backgroundTexture->textureHandle,
                    resolved->x, resolved->y, resolved->width, resolved->height);
            }
            if (minimapTexture)
            {
                context.gameplayUiRuntime().submitHudTexturedEllipse(minimapTexture->textureHandle,
                    resolved->x, resolved->y, resolved->width, resolved->height,
                    minimapState.u0, minimapState.v0, minimapState.u0 + minimapState.uSpan,
                    minimapState.v0 + minimapState.vSpan);
            }
            minimapOverlay = *resolved;
            hasMinimapState = true;
            continue;
        }

        const std::optional<size_t> followerSlotIndex = followerPortraitSlotIndex(normalizedRoleId);
        if (followerSlotIndex)
        {
            const size_t followerIndex = context.interactionState().followerPanelScrollOffset + *followerSlotIndex;
            if (followerIndex < followerViews.size())
            {
                const std::string textureName =
                    npcPortraitTextureName(followerViews[followerIndex].portraitPictureId);
                const std::optional<GameplayHudTextureHandle> texture =
                    !textureName.empty()
                        ? context.gameplayUiRuntime().ensureHudTextureLoaded(textureName)
                        : std::nullopt;
                const std::optional<GameplayResolvedHudLayoutElement> resolved =
                    resolveLayout(context, layoutId, pLayout->width, pLayout->height, width, height);

                if (texture && resolved)
                {
                    if (texture->width == EventNpcPortraitNativeWidth
                        && texture->height == EventNpcPortraitNativeHeight)
                    {
                        submitQuadUv(
                            queuedHudQuads,
                            *texture,
                            resolved->x,
                            resolved->y,
                            resolved->width,
                            resolved->height,
                            EventNpcPortraitUvCropX / static_cast<float>(EventNpcPortraitNativeWidth),
                            EventNpcPortraitUvCropY / static_cast<float>(EventNpcPortraitNativeHeight),
                            (static_cast<float>(EventNpcPortraitNativeWidth) - EventNpcPortraitUvCropX)
                                / static_cast<float>(EventNpcPortraitNativeWidth),
                            (static_cast<float>(EventNpcPortraitNativeHeight) - EventNpcPortraitUvCropY)
                                / static_cast<float>(EventNpcPortraitNativeHeight));
                    }
                    else
                    {
                        submitQuad(
                            queuedHudQuads,
                            *texture,
                            resolved->x,
                            resolved->y,
                            resolved->width,
                            resolved->height);
                    }
                }
            }

            continue;
        }

        if (!pLayout->labelText.empty() && pLayout->labelText.find('{') == std::string::npos)
        {
            flushQueuedHudQuads();
            label(layoutId, pLayout->labelText);
        }
        std::string primaryAsset = pLayout->primaryAsset;

        const bool flyBuffIcon = normalizedRoleId == "outdoorflybufficon";
        const bool levitateBuffIcon = normalizedRoleId == "outdoorlevitatebufficon";
        const bool waterWalkBuffIcon = normalizedRoleId == "outdoorwaterwalkbufficon";
        const bool fleetFootBuffIcon = normalizedRoleId == "outdoorfleetfootbufficon";
        const bool lavaWalkBuffIcon = normalizedRoleId == "outdoorlavawalkbufficon";
        const bool movementIcon =
            flyBuffIcon || levitateBuffIcon || waterWalkBuffIcon || fleetFootBuffIcon || lavaWalkBuffIcon;
        if (movementIcon)
        {
            const std::vector<GameplayMovementIndicator> indicators = gameplayMovementIndicators(party);
            const bool shown = std::any_of(indicators.begin(), indicators.end(),
                [&pLayout](const GameplayMovementIndicator &indicator) { return pLayout->id == indicator.pLayoutId; });

            if (!shown)
            {
                continue;
            }

            // Fly blinks in its last minutes (gameplayBuffIndicatorLit, OY-508).
            if (flyBuffIcon && !gameplayBuffIndicatorLit(party, PartyBuffId::Fly))
            {
                continue;
            }

            // Fly animates while flying, Water Walk while on water, Levitate (MM8's sp109), Fleet Foot (MM9's
            // winged boot) and Lava Walk (Hesper's burning feet) while they last.
            const IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
            const bool moving = levitateBuffIcon || fleetFootBuffIcon || lavaWalkBuffIcon
                || (pWorldRuntime != nullptr
                    && (flyBuffIcon ? pWorldRuntime->partyIsActivelyFlyingForHud()
                                    : pWorldRuntime->partyIsWalkingOnWaterForHud()));
            const char *pAnimationName = levitateBuffIcon ? "sp109"
                : fleetFootBuffIcon                       ? "fleetfoot"
                : lavaWalkBuffIcon                        ? "lavawalk"
                : flyBuffIcon                             ? "spell21"
                                                          : "spell27";
            const std::optional<std::string> animationFrame =
                context.gameplayUiRuntime().movementIconAnimationFrameTextureName(pAnimationName, moving);

            if (animationFrame)
            {
                primaryAsset = *animationFrame;
            }
        }

        if (primaryAsset.empty() && pLayout->hoverAsset.empty() && pLayout->pressedAsset.empty())
        {
            continue;
        }

        const std::optional<GameplayResolvedHudLayoutElement> interactiveResolved =
            resolveLayout(context, layoutId, pLayout->width, pLayout->height, width, height);
        const std::string *pAssetName = interactiveResolved && !movementIcon
            ? context.resolveInteractiveAssetName(*pLayout, *interactiveResolved,
                characterMouseX, characterMouseY, isLeftMousePressed) : &primaryAsset;
        std::optional<GameplayHudTextureHandle> texture;
        if (pAssetName != nullptr && !pAssetName->empty())
        {
            texture = context.gameplayUiRuntime().ensureHudTextureLoaded(*pAssetName);
        }

        if (!texture && !primaryAsset.empty())
        {
            texture = context.gameplayUiRuntime().ensureHudTextureLoaded(primaryAsset);
        }

        if (!texture)
        {
            continue;
        }

        const std::optional<GameplayResolvedHudLayoutElement> resolved = resolveLayout(
            context,
            layoutId,
            pLayout->width > 0.0f ? pLayout->width : static_cast<float>(texture->width),
            pLayout->height > 0.0f ? pLayout->height : static_cast<float>(texture->height),
            width,
            height);

        if (!resolved)
        {
            continue;
        }

        submitQuad(queuedHudQuads, *texture, resolved->x, resolved->y, resolved->width, resolved->height);
    }

    if (hudScreenState == GameplayHudScreenState::Gameplay && hasMinimapState)
    {
        const float minimapCenterX =
            minimapOverlay.x + ((minimapState.partyU - minimapState.u0) / minimapState.uSpan) * minimapOverlay.width;
        const float minimapCenterY =
            minimapOverlay.y + ((minimapState.partyV - minimapState.v0) / minimapState.vSpan) * minimapOverlay.height;
        const float markerSize = std::max(1.5f, 2.0f * minimapOverlay.scale);
        const float worldItemMarkerSize = std::max(1.5f, 2.0f * minimapOverlay.scale);
        const float projectileMarkerSize = std::max(1.0f, 1.0f * minimapOverlay.scale);
        const float decorationMarkerSize = std::max(1.5f, 2.0f * minimapOverlay.scale);
        const float markerHalfSize = markerSize * 0.5f;
        const float worldItemMarkerHalfSize = worldItemMarkerSize * 0.5f;
        const float projectileMarkerHalfSize = projectileMarkerSize * 0.5f;
        const float decorationMarkerHalfSize = decorationMarkerSize * 0.5f;
        const float markerMargin = std::max(2.0f, 2.0f * minimapOverlay.scale);
        const float markerMinX = minimapOverlay.x + markerMargin + markerHalfSize;
        const float markerMaxX = minimapOverlay.x + minimapOverlay.width - markerMargin - markerHalfSize;
        const float markerMinY = minimapOverlay.y + markerMargin + markerHalfSize;
        const float markerMaxY = minimapOverlay.y + minimapOverlay.height - markerMargin - markerHalfSize;
        const uint16_t minimapScissorX =
            static_cast<uint16_t>(std::max(0.0f, std::floor(minimapOverlay.x + markerMargin)));
        const uint16_t minimapScissorY =
            static_cast<uint16_t>(std::max(0.0f, std::floor(minimapOverlay.y + markerMargin)));
        const uint16_t minimapScissorWidth =
            static_cast<uint16_t>(std::max(1.0f, std::ceil(minimapOverlay.width - markerMargin * 2.0f)));
        const uint16_t minimapScissorHeight =
            static_cast<uint16_t>(std::max(1.0f, std::ceil(minimapOverlay.height - markerMargin * 2.0f)));
        std::vector<GameplayMinimapLineState> minimapLines;
        context.collectGameplayMinimapLines(minimapLines);

        for (const GameplayMinimapLineState &line : minimapLines)
        {
            float lineX0 =
                minimapOverlay.x + ((line.u0 - minimapState.u0) / minimapState.uSpan) * minimapOverlay.width;
            float lineY0 =
                minimapOverlay.y + ((line.v0 - minimapState.v0) / minimapState.vSpan) * minimapOverlay.height;
            float lineX1 =
                minimapOverlay.x + ((line.u1 - minimapState.u0) / minimapState.uSpan) * minimapOverlay.width;
            float lineY1 =
                minimapOverlay.y + ((line.v1 - minimapState.v0) / minimapState.vSpan) * minimapOverlay.height;

            if (!clipHudLineToCircle(minimapOverlay.x + minimapOverlay.width * 0.5f,
                minimapOverlay.y + minimapOverlay.height * 0.5f, minimapOverlay.width * 0.5f - markerMargin,
                lineX0, lineY0, lineX1, lineY1))
            {
                continue;
            }

            const std::optional<GameplayHudPaletteColor> lineColor =
                context.gameplayUiRuntime().ensureHudPaletteColor(line.colorAbgr);

            if (!lineColor)
            {
                continue;
            }

            submitLineClipped(
                queuedHudQuads,
                *lineColor,
                lineX0,
                lineY0,
                lineX1,
                lineY1,
                std::max(1.0f, minimapOverlay.scale),
                minimapScissorX,
                minimapScissorY,
                minimapScissorWidth,
                minimapScissorHeight);
        }

        GameplayUiRuntime &uiRuntime = context.gameplayUiRuntime();
        const std::optional<GameplayHudPaletteColor> friendlyMarkerTexture =
            minimapState.wizardEyeActive ? uiRuntime.ensureHudPaletteColor(0xff00ff00u) : std::nullopt;
        const std::optional<GameplayHudPaletteColor> hostileMarkerTexture =
            minimapState.wizardEyeActive ? uiRuntime.ensureHudPaletteColor(0xff0000ffu) : std::nullopt;
        const std::optional<GameplayHudPaletteColor> corpseMarkerTexture =
            minimapState.wizardEyeActive ? uiRuntime.ensureHudPaletteColor(0xff00ffffu) : std::nullopt;
        // Summoners' pets in orange (ABGR), with or without Wizard Eye, a little larger than the other actors.
        const std::optional<GameplayHudPaletteColor> petMarkerTexture = uiRuntime.ensureHudPaletteColor(0xff1a8cffu);
        const float petMarkerSize = std::max(2.0f, 3.0f * minimapOverlay.scale);
        const std::optional<GameplayHudPaletteColor> worldItemMarkerTexture =
            minimapState.wizardEyeShowsExpertObjects ? uiRuntime.ensureHudPaletteColor(0xffff0000u) : std::nullopt;
        // Spotted ground items in teal-blue (ABGR) beside the others' blue.
        const std::optional<GameplayHudPaletteColor> spottedWorldItemMarkerTexture =
            minimapState.wizardEyeShowsExpertObjects ? uiRuntime.ensureHudPaletteColor(0xffdcbe00u) : std::nullopt;
        const std::optional<GameplayHudPaletteColor> projectileMarkerTexture =
            minimapState.wizardEyeShowsExpertObjects ? uiRuntime.ensureHudPaletteColor(0xff0000ffu) : std::nullopt;
        const std::optional<GameplayHudPaletteColor> decorationMarkerTexture =
            minimapState.wizardEyeShowsDecorations ? uiRuntime.ensureHudPaletteColor(0xffffffffu) : std::nullopt;
        std::vector<GameplayMinimapMarkerState> markers;
        context.collectGameplayMinimapMarkers(markers);

        for (const GameplayMinimapMarkerState &marker : markers)
        {
            const GameplayHudPaletteColor *pTexture = nullptr;
            float markerHalfExtent = markerHalfSize;
            float markerDrawSize = markerSize;

            switch (marker.type)
            {
            case GameplayMinimapMarkerType::FriendlyActor:
                pTexture = friendlyMarkerTexture ? &*friendlyMarkerTexture : nullptr;
                break;
            case GameplayMinimapMarkerType::HostileActor:
                pTexture = hostileMarkerTexture ? &*hostileMarkerTexture : nullptr;
                break;
            case GameplayMinimapMarkerType::PetActor:
                pTexture = petMarkerTexture ? &*petMarkerTexture : nullptr;
                markerHalfExtent = petMarkerSize * 0.5f;
                markerDrawSize = petMarkerSize;
                break;
            case GameplayMinimapMarkerType::CorpseActor:
                pTexture = corpseMarkerTexture ? &*corpseMarkerTexture : nullptr;
                break;
            case GameplayMinimapMarkerType::WorldItem:
                pTexture = worldItemMarkerTexture ? &*worldItemMarkerTexture : nullptr;
                markerHalfExtent = worldItemMarkerHalfSize;
                markerDrawSize = worldItemMarkerSize;
                break;
            case GameplayMinimapMarkerType::SpottedWorldItem:
                pTexture = spottedWorldItemMarkerTexture ? &*spottedWorldItemMarkerTexture : nullptr;
                markerHalfExtent = worldItemMarkerHalfSize;
                markerDrawSize = worldItemMarkerSize;
                break;
            case GameplayMinimapMarkerType::Projectile:
                pTexture = projectileMarkerTexture ? &*projectileMarkerTexture : nullptr;
                markerHalfExtent = projectileMarkerHalfSize;
                markerDrawSize = projectileMarkerSize;
                break;
            case GameplayMinimapMarkerType::Decoration:
                pTexture = decorationMarkerTexture ? &*decorationMarkerTexture : nullptr;
                markerHalfExtent = decorationMarkerHalfSize;
                markerDrawSize = decorationMarkerSize;
                break;
            }

            if (pTexture == nullptr)
            {
                continue;
            }

            const float markerCenterX =
                minimapOverlay.x + ((marker.u - minimapState.u0) / minimapState.uSpan) * minimapOverlay.width;
            const float markerCenterY =
                minimapOverlay.y + ((marker.v - minimapState.v0) / minimapState.vSpan) * minimapOverlay.height;

            const float centerDx = markerCenterX - minimapOverlay.x - minimapOverlay.width * 0.5f;
            const float centerDy = markerCenterY - minimapOverlay.y - minimapOverlay.height * 0.5f;
            const float radius = minimapOverlay.width * 0.5f - markerMargin - markerHalfExtent;
            if (centerDx * centerDx + centerDy * centerDy > radius * radius)
            {
                continue;
            }

            submitPaletteQuadClipped(
                queuedHudQuads,
                *pTexture,
                markerCenterX - markerHalfExtent,
                markerCenterY - markerHalfExtent,
                markerDrawSize,
                minimapScissorX,
                minimapScissorY,
                minimapScissorWidth,
                minimapScissorHeight);
        }

        // A co-op session's other players (always shown, not only to Wizard Eye) and the places pointed at, which
        // blink until they fade.
        const auto submitCoopMark = [&](float worldX, float worldY, uint32_t colorAbgr, float size)
        {
            const std::optional<GameplayHudPaletteColor> color =
                context.gameplayUiRuntime().ensureHudPaletteColor(colorAbgr);
            const GameplayMinimapPoint mark = gameplayMinimapWorldToUv(minimapState, worldX, worldY);
            const float centerX =
                minimapOverlay.x + ((mark.x - minimapState.u0) / minimapState.uSpan) * minimapOverlay.width;
            const float centerY =
                minimapOverlay.y + ((mark.y - minimapState.v0) / minimapState.vSpan) * minimapOverlay.height;
            const float centerDx = centerX - minimapOverlay.x - minimapOverlay.width * 0.5f;
            const float centerDy = centerY - minimapOverlay.y - minimapOverlay.height * 0.5f;
            const float radius = minimapOverlay.width * 0.5f - markerMargin - size * 0.5f;

            if (!color || centerDx * centerDx + centerDy * centerDy > radius * radius)
            {
                return;
            }

            submitPaletteQuadClipped(queuedHudQuads, *color, centerX - size * 0.5f, centerY - size * 0.5f, size,
                minimapScissorX, minimapScissorY, minimapScissorWidth, minimapScissorHeight);
        };

        for (const CoopHudPlayer &player : context.coopHudPlayers())
        {
            if (!player.loadingMap)
            {
                submitCoopMark(player.x, player.y, player.down ? 0xff6060e0u : 0xffffe060u, markerSize * 1.5f);
            }
        }

        for (const CoopHudPing &ping : context.coopHudPings())
        {
            // Twice a second on, twice off.
            if (std::fmod(ping.ageSeconds, 0.5f) < 0.3f)
            {
                submitCoopMark(ping.x, ping.y, 0xff60e0ffu, markerSize * 2.0f);
            }
        }

        // The dungeon doors the party has found (the world's map_entrances), with or without Wizard Eye, under the
        // party's arrow.
        const std::vector<GameplayKnownMapEntrance> entrances = context.knownMapEntrances();
        const std::optional<GameplayHudTextureHandle> entranceTexture = entrances.empty()
            ? std::nullopt
            : context.gameplayUiRuntime().ensureHudTextureLoaded(MapEntranceMarkerTextureName);
        const float entranceSize = MinimapEntranceMarkerLogicalSize * minimapOverlay.scale;

        for (size_t index = 0; entranceTexture && index < entrances.size(); ++index)
        {
            const GameplayMinimapPoint mark =
                gameplayMinimapWorldToUv(minimapState, entrances[index].x, entrances[index].y);
            const float centerX =
                minimapOverlay.x + ((mark.x - minimapState.u0) / minimapState.uSpan) * minimapOverlay.width;
            const float centerY =
                minimapOverlay.y + ((mark.y - minimapState.v0) / minimapState.vSpan) * minimapOverlay.height;
            const float centerDx = centerX - minimapOverlay.x - minimapOverlay.width * 0.5f;
            const float centerDy = centerY - minimapOverlay.y - minimapOverlay.height * 0.5f;
            const float radius = minimapOverlay.width * 0.5f - markerMargin - entranceSize * 0.5f;

            if (centerDx * centerDx + centerDy * centerDy > radius * radius)
            {
                continue;
            }

            submitQuadClipped(queuedHudQuads, *entranceTexture, std::round(centerX - entranceSize * 0.5f),
                std::round(centerY - entranceSize * 0.5f), entranceSize, entranceSize, minimapScissorX,
                minimapScissorY, minimapScissorWidth, minimapScissorHeight);
        }

        const int arrowIndex = outdoorMinimapArrowIndex(
            gameplayMinimapDisplayYaw(minimapState, context.gameplayCameraYawRadians()));
        const std::optional<GameplayHudTextureHandle> arrowTexture =
            context.gameplayUiRuntime().ensureHudTextureLoaded("MAPDIR" + std::to_string(arrowIndex + 1));

        if (arrowTexture)
        {
            const IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
            const uint32_t arrowTintAbgr = pWorldRuntime != nullptr && pWorldRuntime->isIndoorMap()
                ? indoorMinimapArrowTintAbgr(context.settingsSnapshot().indoorMinimapArrow)
                : 0xffffffffu;
            const float arrowWidth = static_cast<float>(arrowTexture->width) * minimapOverlay.scale;
            const float arrowHeight = static_cast<float>(arrowTexture->height) * minimapOverlay.scale;
            submitQuadClipped(
                queuedHudQuads,
                *arrowTexture,
                minimapCenterX - arrowWidth * 0.5f,
                minimapCenterY - arrowHeight * 0.5f,
                arrowWidth,
                arrowHeight,
                minimapScissorX,
                minimapScissorY,
                minimapScissorWidth,
                minimapScissorHeight,
                arrowTintAbgr);
        }
    }

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    if (hudScreenState == GameplayHudScreenState::Gameplay)
    {
        const GameplayInputFrame *pInputFrame = context.currentGameplayInputFrame();

        if (pInputFrame != nullptr && pInputFrame->mobileJoystickActive)
        {
            const std::optional<GameplayHudTextureHandle> joystickBase =
                context.gameplayUiRuntime().ensureHudTextureLoaded("obsidian_joystick_base");
            const std::optional<GameplayHudTextureHandle> joystickKnob =
                context.gameplayUiRuntime().ensureHudTextureLoaded("obsidian_joystick_knob");

            if (joystickBase && joystickKnob)
            {
                const float baseSize = 128.0f * uiScale;
                const float knobSize = 48.0f * uiScale;
                submitQuad(
                    queuedHudQuads,
                    *joystickBase,
                    pInputFrame->mobileJoystickBaseX - baseSize * 0.5f,
                    pInputFrame->mobileJoystickBaseY - baseSize * 0.5f,
                    baseSize,
                    baseSize);
                submitQuad(
                    queuedHudQuads,
                    *joystickKnob,
                    pInputFrame->mobileJoystickKnobX - knobSize * 0.5f,
                    pInputFrame->mobileJoystickKnobY - knobSize * 0.5f,
                    knobSize,
                    knobSize);
            }
        }
    }
#endif

    if (hudScreenState == GameplayHudScreenState::Gameplay && context.turnBasedCombatRuntime().active())
    {
        flushQueuedHudQuads();
        draw("ObsidianTurnPlate");
        const TurnBasedCombatRuntime &turn = context.turnBasedCombatRuntime();
        label("ObsidianTurnPhase", Engine::tr(turn.stage() == TurnBasedCombatStage::Movement ? "Movement"
            : turn.stage() == TurnBasedCombatStage::Attack ? "Attack" : "Waiting"));
        label("ObsidianTurnDetail", turn.stage() == TurnBasedCombatStage::Movement
            ? Engine::tr("{points} AP", {{"points", int64_t(turn.movementActionPoints())}})
            : Engine::tr("Turn based"));
    }

    flushQueuedHudQuads();
    if (!isLimitedOverlayHud)
    {
        // The status cluster round the minimap (over the alert's glow); off a solo run its medallions next.
        drawAlertGlow();
        renderMinimapCluster(context, party, width, height, characterMouseX, characterMouseY);
        renderGameplayBuffHud(context, width, height);
        if (context.worldRuntime() != nullptr)
        {
            label("ObsidianMinimapClock", formatGameplayClock(context.worldRuntime()->gameMinutes()));

            // The map progress bar in the party frame's top band, while the rules give a progress (MAW).
            if (hudScreenState == GameplayHudScreenState::Gameplay)
            {
                GameplayMapProgressBar::renderHud(context, width, height);
            }

            // The MM9 world's formation button under the minimap, on the plain gameplay HUD.
            if (hudScreenState == GameplayHudScreenState::Gameplay)
            {
                flushQueuedHudQuads();
                GameplayFormationBuilder::renderButton(context, width, height);
            }

            // The combat log's button and docked panel, while it is shown or is the players' chat
            // (GameplayScreenRuntime::combatLogPanelShown).
            if (context.combatLogPanelShown())
            {
                // The followers' tab frame with a sword (CombatLogToggleIcon).
                flushQueuedHudQuads();
                GameplayUiSkin::renderButton(
                    context, "CombatLogToggle", width, height, context.combatLogPanel().open());

                flushQueuedHudQuads();
                context.combatLogPanel().render(context, width, height);
            }

            if (const std::optional<int> seconds =
                    party.rules().experience.deathPendingSeconds(context.worldRuntime()->gameMinutes()))
            {
                // Red while a death is pending (an R5G6B5 colour code, as the clearing share's).
                draw("ObsidianDeathTimerPlate");
                label("ObsidianDeathTimer", "\f63488" + std::to_string(*seconds));
            }
        }
    }

    // The quick item buttons at the portraits and the open ring (the potion radial), over the gameplay HUD.
    if (!isLimitedOverlayHud && hudScreenState == GameplayHudScreenState::Gameplay)
    {
        GameplayQuickItems::renderHud(context, width, height);
    }
}

void GameplayUiRenderer::renderMobileInspectButton(GameplayScreenRuntime &context, int width, int height)
{
    if (!context.hasHudRenderResources() || width <= 0 || height <= 0)
    {
        return;
    }

    if (!context.mobileInspectControlAvailable())
    {
        return;
    }

    const UiLayoutManager::LayoutElement *pLayout =
        context.findHudLayoutElement(context.mobileInspectLayoutId());

    if (pLayout == nullptr || pLayout->primaryAsset.empty())
    {
        return;
    }

    const GameplayInputFrame *pInput = context.currentGameplayInputFrame();
    const bool inspectHeld = pInput != nullptr && pInput->rightMouseButton.held;
    const std::optional<GameplayResolvedHudLayoutElement> resolved = resolveLayout(
        context,
        pLayout->id,
        pLayout->width,
        pLayout->height,
        width,
        height);

    if (!resolved)
    {
        return;
    }

    context.prepareHudView(width, height);
    GameplayUiSkin::renderIconButton(context, *resolved, pLayout->primaryAsset, false, inspectHeld, inspectHeld);
}
} // namespace OpenYAMM::Game
