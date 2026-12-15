#include "game/ui/GameplayPartyOverlayRenderer.h"
#include "game/ui/GameplayBattleOrders.h"
#include "game/ui/GameplayClassInfoView.h"
#include "engine/Localization.h"
#include "engine/Utf8Text.h"
#include "game/ui/CalendarText.h"
#include "game/items/InventoryBags.h"
#include "game/ui/GameplayStatisticsScreen.h"
#include "game/ui/InventoryBagOverview.h"
#include "game/ui/GameplayHudOverlaySupport.h"
#include "game/ui/GameplayClock.h"
#include "game/ui/RestHourglassAnimation.h"
#include "engine/SpriteAtlas.h"
#include "game/ui/GameplayUiSkin.h"
#include "game/ui/SpellbookKnowledgeMarkers.h"

#include "engine/ImageAssetLoader.h"

#include "game/gameplay/MercenaryRecruitmentRuntime.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/AwardRuntime.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/HouseInteraction.h"
#include "game/gameplay/JournalArcomageRuntime.h"
#include "game/gameplay/JournalQuestRuntime.h"
#include "game/events/EvtEnums.h"
#include "game/gameplay/StoryTextFormatter.h"
#include "game/gameplay/ReputationRuntime.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/items/ItemRuntime.h"
#include "game/items/PriceCalculator.h"
#include "game/party/CampaignState.h"
#include "game/party/LloydsBeaconRuntime.h"
#include "game/party/MapTransitionNotes.h"
#include "game/rules/ClassResources.h"
#include "game/rules/GameRules.h"
#include "game/tables/MergedBaseTables.h"
#include "game/tables/MonsterTable.h"
#include "game/tables/RosterTable.h"
#include "game/tables/SpellTable.h"
#include "game/ui/GameplayHudCommon.h"
#include "game/ui/GameplayJournalMapUi.h"
#include "game/ui/GameplayMapEntrances.h"
#include "game/ui/GameplayMapProgressBar.h"
#include "game/render/QuestMarkerGeometry.h"
#include "game/tables/JournalQuestTable.h"
#include "game/ui/GameplayJournalAuras.h"
#include "game/ui/GameplayObsidianPainter.h"
#include "game/ui/GameplayJournalProgress.h"
#include "game/ui/GameplayJournalTrainers.h"
#include "game/ui/GameplayWebOfWorlds.h"
#include "game/party/SkillData.h"
#include "game/party/SpellCooldowns.h"
#include "game/party/WorldSpells.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/ui/SpellbookUiLayout.h"
#include "game/StringUtils.h"
#include "game/ui/KeyboardScreenLayout.h"
#include "game/gameplay/ActorNameText.h"

#include <SDL3/SDL.h>
#include <bx/math.h>

#include <algorithm>
#include <array>
#include <cstdio>
#include <cctype>
#include <cmath>
#include <cstring>
#include <cstdint>
#include <cstdlib>
#include <functional>
#include <limits>
#include <optional>
#include <string>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
constexpr uint16_t HudViewId = 2;
constexpr float HudReferenceWidth = 640.0f;
constexpr float HudReferenceHeight = 480.0f;
constexpr float MaxUiScale = 8.0f;
constexpr float HudFontIntegerSnapThreshold = 0.1f;
constexpr uint32_t BrokenItemTintColorAbgr = 0x800000ffu;
constexpr uint32_t UnidentifiedItemTintColorAbgr = 0x80ff0000u;
constexpr int RestSkyFrameCount = 244;
constexpr int RestDaysPerMonth = 28;
constexpr int RestMonthsPerYear = 12;
constexpr int RestStartingYear = 1168;
constexpr float JournalMainIconAnimationFps = 10.0f;
constexpr char JournalMapTextureCacheName[] = "__journal_map_composited__";
constexpr float ActorInspectMonsterHpBarMaxWidth = 200.0f;
constexpr float ActorInspectMonsterHpBarMinWidth = 25.0f;
constexpr float ActorInspectMonsterHpBarHeight = 10.0f;
constexpr float ActorInspectMonsterHpFillHeight = 6.0f;
constexpr float ActorInspectMonsterHpCapWidth = 5.0f;
constexpr float ActorInspectMonsterHpTopOffsetY = 32.0f;
constexpr float ActorInspectMonsterHpFillOffsetY = 34.0f;
// An energy shield's meter takes the health bar's place and pushes it down.
constexpr float ActorInspectMonsterShieldBarHeight = 6.0f;
constexpr float Pi = 3.14159265358979323846f;

struct PointerRenderInput
{
    float mouseX = 0.0f;
    float mouseY = 0.0f;
    bool isLeftMousePressed = false;
};

constexpr std::array<uint32_t, 6> CharacterAwardColorsAbgr = {{
    0xffa06cf8u, // Magenta, #F86CA0
    0xfff8dc70u, // Malibu, #70DCF8
    0xfff0c0c0u, // MoonRaker, #C0C0F0
    0xff60f440u, // ScreaminGreen, #40F460
    0xff60f4e8u, // Canary, #E8F460
    0xffc0fcf0u, // Mimosa, #F0FCC0
}};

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

uint32_t currentAnimationTicks()
{
    return static_cast<uint32_t>((static_cast<uint64_t>(SDL_GetTicks()) * 128ULL) / 1000ULL);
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

enum class ItemTintContext
{
    None,
    CharacterScreen,
    // The character screen while the Show Unidentified Items key is held: unidentified items blue as well.
    CharacterScreenStates,
    Held,
    Equipped,
    ShopIdentify,
    ShopRepair,
};

void renderViewportParchmentSidePanels(GameplayScreenRuntime &view, int width, int height)
{
    view.renderViewportSidePanels(width, height, "obsidian_reading_surface");
}


float snappedHudFontScale(float scale)
{
    const float roundedScale = std::round(scale);

    if (std::abs(scale - roundedScale) <= HudFontIntegerSnapThreshold)
    {
        return std::max(1.0f, roundedScale);
    }

    return std::max(1.0f, scale);
}

uint32_t itemTintColorAbgr(
    const InventoryItem *pItemState,
    const ItemDefinition *pItemDefinition,
    ItemTintContext context)
{
    if (pItemState == nullptr || pItemDefinition == nullptr)
    {
        return 0xffffffffu;
    }

    const bool isBroken = pItemState->broken;
    const bool isUnidentified = !pItemState->identified && ItemRuntime::requiresIdentification(*pItemDefinition);

    switch (context)
    {
        case ItemTintContext::CharacterScreen:
            if (isBroken)
            {
                return BrokenItemTintColorAbgr;
            }

            break;

        case ItemTintContext::CharacterScreenStates:
        case ItemTintContext::Held:
        case ItemTintContext::Equipped:
            if (isBroken)
            {
                return BrokenItemTintColorAbgr;
            }

            if (isUnidentified)
            {
                return UnidentifiedItemTintColorAbgr;
            }

            break;

        case ItemTintContext::ShopIdentify:
            if (isUnidentified)
            {
                return UnidentifiedItemTintColorAbgr;
            }

            break;

        case ItemTintContext::ShopRepair:
            if (isBroken)
            {
                return BrokenItemTintColorAbgr;
            }

            break;

        case ItemTintContext::None:
            break;
    }

    return 0xffffffffu;
}

// The character screen's item tint: broken items red, and unidentified ones blue while the Show Unidentified Items key
// (Shift) is held.
ItemTintContext characterScreenTintContext(const GameplayScreenRuntime &context)
{
    const GameplayInputFrame *pInput = context.currentGameplayInputFrame();
    return pInput != nullptr && pInput->action(KeyboardAction::ShowItemStates).held
        ? ItemTintContext::CharacterScreenStates
        : ItemTintContext::CharacterScreen;
}

void submitItemTintOverlay(
    GameplayScreenRuntime &context,
    const GameplayScreenRuntime::HudTextureHandle &texture,
    float x,
    float y,
    float width,
    float height,
    bool rotatedCounterClockwise,
    uint32_t colorAbgr,
    const GameplayResolvedHudLayoutElement *pClip = nullptr)
{
    if (colorAbgr == 0xffffffffu)
    {
        return;
    }

    const bgfx::TextureHandle tintedTextureHandle =
        context.gameplayUiRuntime().ensureHudTextureColor(texture, colorAbgr);

    if (!bgfx::isValid(tintedTextureHandle) || tintedTextureHandle.idx == texture.textureHandle.idx)
    {
        return;
    }

    if (pClip != nullptr)
    {
        GameplayHudBatchQuad quad;
        quad.textureHandle = tintedTextureHandle;
        quad.x = x;
        quad.y = y;
        quad.width = width;
        quad.height = height;
        GameplayHudOverlaySupport::clipHudQuad(quad, pClip);
        context.gameplayUiRuntime().submitHudQuadBatch(std::span<const GameplayHudBatchQuad>(&quad, 1));
        return;
    }

    GameplayScreenRuntime::HudTextureHandle tintedTexture = texture;
    tintedTexture.textureHandle = tintedTextureHandle;

    if (rotatedCounterClockwise)
    {
        context.submitHudTexturedQuadRotatedCounterClockwise(tintedTexture, x, y, width, height);
        return;
    }

    context.submitHudTexturedQuad(tintedTexture, x, y, width, height);
}

uint32_t makeAbgrColor(uint8_t red, uint8_t green, uint8_t blue, uint8_t alpha = 255)
{
    return static_cast<uint32_t>(alpha) << 24
        | static_cast<uint32_t>(blue) << 16
        | static_cast<uint32_t>(green) << 8
        | static_cast<uint32_t>(red);
}

uint32_t packHudColorAbgr(uint8_t red, uint8_t green, uint8_t blue)
{
    return static_cast<uint32_t>(red)
        | (static_cast<uint32_t>(green) << 8)
        | (static_cast<uint32_t>(blue) << 16)
        | 0xff000000u;
}

struct NativeBgraLayer
{
    int width = 0;
    int height = 0;
    std::vector<uint8_t> pixels;
    Engine::AssetScaleTier assetScaleTier = Engine::AssetScaleTier::X1;
};

struct NativePaperdollComposite
{
    int physicalWidth = 0;
    int physicalHeight = 0;
    int logicalWidth = 0;
    int logicalHeight = 0;
    std::vector<uint8_t> pixels;
};

std::optional<NativeBgraLayer> loadHudNativeBgraLayer(
    GameplayScreenRuntime &context,
    const std::string &textureName,
    bool itemIconTransparency)
{
    if (textureName.empty() || textureName == "none" || textureName == "null")
    {
        return std::nullopt;
    }

    int width = 0;
    int height = 0;
    Engine::AssetScaleTier loadedTier = Engine::AssetScaleTier::X1;
    const std::optional<std::vector<uint8_t>> pixels = itemIconTransparency
        ? context.gameplayUiRuntime().loadItemIconBitmapPixelsBgraCached(textureName, width, height, &loadedTier)
        : context.gameplayUiRuntime().loadHudBitmapPixelsBgraCached(textureName, width, height, &loadedTier);

    if (!pixels.has_value() || width <= 0 || height <= 0 || pixels->empty())
    {
        return std::nullopt;
    }

    return NativeBgraLayer{width, height, *pixels, loadedTier};
}

void blendNativeBgraPixel(
    std::vector<uint8_t> &destinationPixels,
    size_t destinationOffset,
    const std::vector<uint8_t> &sourcePixels,
    size_t sourceOffset,
    uint32_t tintColorAbgr = 0xffffffffu)
{
    uint32_t sourceAlpha = sourcePixels[sourceOffset + 3];

    if (sourceAlpha == 0)
    {
        return;
    }

    uint8_t sourceBlue = sourcePixels[sourceOffset + 0];
    uint8_t sourceGreen = sourcePixels[sourceOffset + 1];
    uint8_t sourceRed = sourcePixels[sourceOffset + 2];

    if (tintColorAbgr != 0xffffffffu)
    {
        sourceRed = static_cast<uint8_t>(tintColorAbgr & 0xffu);
        sourceGreen = static_cast<uint8_t>((tintColorAbgr >> 8) & 0xffu);
        sourceBlue = static_cast<uint8_t>((tintColorAbgr >> 16) & 0xffu);
        sourceAlpha = sourceAlpha * static_cast<uint8_t>((tintColorAbgr >> 24) & 0xffu) / 255u;

        if (sourceAlpha == 0)
        {
            return;
        }
    }

    if (sourceAlpha == 255)
    {
        destinationPixels[destinationOffset + 0] = sourceBlue;
        destinationPixels[destinationOffset + 1] = sourceGreen;
        destinationPixels[destinationOffset + 2] = sourceRed;
        destinationPixels[destinationOffset + 3] = 255;
        return;
    }

    const uint32_t inverseAlpha = 255u - sourceAlpha;
    destinationPixels[destinationOffset + 0] = static_cast<uint8_t>(
        (sourceBlue * sourceAlpha + destinationPixels[destinationOffset + 0] * inverseAlpha) / 255u);
    destinationPixels[destinationOffset + 1] = static_cast<uint8_t>(
        (sourceGreen * sourceAlpha + destinationPixels[destinationOffset + 1] * inverseAlpha) / 255u);
    destinationPixels[destinationOffset + 2] = static_cast<uint8_t>(
        (sourceRed * sourceAlpha + destinationPixels[destinationOffset + 2] * inverseAlpha) / 255u);
    destinationPixels[destinationOffset + 3] = static_cast<uint8_t>(
        std::min<uint32_t>(
            255u,
            sourceAlpha + destinationPixels[destinationOffset + 3] * inverseAlpha / 255u));
}

void compositeNativeBgraLayer(
    NativePaperdollComposite &composite,
    const NativeBgraLayer &layer,
    int targetX,
    int targetY,
    bool rotatedCounterClockwise = false,
    uint32_t tintColorAbgr = 0xffffffffu)
{
    if (composite.physicalWidth <= 0
        || composite.physicalHeight <= 0
        || composite.pixels.empty()
        || layer.width <= 0
        || layer.height <= 0
        || layer.pixels.empty())
    {
        return;
    }

    const int sourceScale = Engine::assetScaleTierFactor(layer.assetScaleTier);
    const int scaledWidth = std::max(1, layer.width * composite.physicalWidth
        / (sourceScale * std::max(1, composite.logicalWidth)));
    const int scaledHeight = std::max(1, layer.height * composite.physicalHeight
        / (sourceScale * std::max(1, composite.logicalHeight)));
    for (int y = 0; y < scaledHeight; ++y)
    {
        const int sourceY = y * layer.height / scaledHeight;
        for (int x = 0; x < scaledWidth; ++x)
        {
            const int sourceX = x * layer.width / scaledWidth;
            const int destinationX = rotatedCounterClockwise ? targetX + y : targetX + x;
            const int destinationY = rotatedCounterClockwise ? targetY + scaledWidth - 1 - x : targetY + y;

            if (destinationX < 0
                || destinationY < 0
                || destinationX >= composite.physicalWidth
                || destinationY >= composite.physicalHeight)
            {
                continue;
            }

            const size_t sourceOffset =
                (static_cast<size_t>(sourceY) * static_cast<size_t>(layer.width) + static_cast<size_t>(sourceX)) * 4;
            const size_t destinationOffset =
                (static_cast<size_t>(destinationY) * static_cast<size_t>(composite.physicalWidth)
                 + static_cast<size_t>(destinationX)) * 4;
            blendNativeBgraPixel(composite.pixels, destinationOffset, layer.pixels, sourceOffset, tintColorAbgr);
        }
    }
}

std::string replaceAllText(std::string text, const std::string &from, const std::string &to)
{
    size_t position = 0;

    while ((position = text.find(from, position)) != std::string::npos)
    {
        text.replace(position, from.size(), to);
        position += to.size();
    }

    return text;
}

std::string formatRestSkyTextureName(float gameMinutes)
{
    const float positiveMinutes = std::max(0.0f, gameMinutes);
    const float minutesOfDay = std::fmod(positiveMinutes, 1440.0f);
    int frameIndex = static_cast<int>((minutesOfDay / 1440.0f) * static_cast<float>(RestSkyFrameCount));
    frameIndex = std::clamp(frameIndex, 0, RestSkyFrameCount - 1);

    char textureName[16] = {};
    std::snprintf(textureName, sizeof(textureName), "terra%04d", frameIndex);
    return textureName;
}



bool packedRevealBit(const std::vector<uint8_t> &bytes, size_t index)
{
    const size_t byteIndex = index / 8;

    if (byteIndex >= bytes.size())
    {
        return false;
    }

    const uint8_t mask = static_cast<uint8_t>(1u << (7u - static_cast<unsigned>(index % 8)));
    return (bytes[byteIndex] & mask) != 0;
}

void submitJournalTextureClipped(
    GameplayScreenRuntime &context,
    const GameplayScreenRuntime::HudTextureHandle &texture,
    float x,
    float y,
    float quadWidth,
    float quadHeight,
    const GameplayScreenRuntime::ResolvedHudLayoutElement &clip)
{
    const float quadRight = x + quadWidth;
    const float quadBottom = y + quadHeight;
    const float clipRight = clip.x + clip.width;
    const float clipBottom = clip.y + clip.height;
    const float clippedLeft = std::max(x, clip.x);
    const float clippedTop = std::max(y, clip.y);
    const float clippedRight = std::min(quadRight, clipRight);
    const float clippedBottom = std::min(quadBottom, clipBottom);

    if (clippedLeft >= clippedRight || clippedTop >= clippedBottom || quadWidth <= 0.0f || quadHeight <= 0.0f)
    {
        return;
    }

    const float u0 = (clippedLeft - x) / quadWidth;
    const float v0 = (clippedTop - y) / quadHeight;
    const float u1 = (clippedRight - x) / quadWidth;
    const float v1 = (clippedBottom - y) / quadHeight;
    context.submitWorldTextureQuad(
        texture.textureHandle,
        clippedLeft,
        clippedTop,
        clippedRight - clippedLeft,
        clippedBottom - clippedTop,
        u0,
        v0,
        u1,
        v1);
}

// The pin the note line under the map describes: the hovered one, else the selected one.
const GameplayJournalMapPin *activeJournalMapPin(
    const std::vector<GameplayJournalMapPin> &pins,
    const GameplayUiController::JournalScreenState &journalScreen)
{
    const GameplayJournalMapPin *pHoveredPin = findGameplayJournalMapPin(pins, journalScreen.hoveredMapNoteId);
    return pHoveredPin != nullptr ? pHoveredPin : findGameplayJournalMapPin(pins, journalScreen.selectedMapNoteId);
}

// A search field (the journal's notes, the inventory's items): a dark well, its border lit while typing goes to it, the
// text with a caret, or the placeholder while it is empty.
void renderSearchField(
    GameplayScreenRuntime &context,
    const GameplayScreenRuntime::HudLayoutElement &style,
    const GameplayScreenRuntime::ResolvedHudLayoutElement &area,
    const std::string &text,
    bool active,
    const std::string &placeholder)
{
    constexpr uint32_t SearchFillColor = 0x60000000u;
    constexpr uint32_t SearchHoverColor = 0x18ffffffu;
    constexpr uint32_t SearchBorderColor = 0xff3a5a6bu;
    constexpr uint32_t SearchActiveBorderColor = 0xff5aa3c9u;
    constexpr uint32_t SearchPlaceholderColor = 0xff70818au;
    const auto fill =
        [&context](float x, float y, float rectWidth, float rectHeight, uint32_t colorAbgr)
        {
            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded(
                    "__search_field_" + std::to_string(colorAbgr) + "__",
                    colorAbgr);

            if (texture && rectWidth > 0.0f && rectHeight > 0.0f)
            {
                context.submitHudTexturedQuad(*texture, x, y, rectWidth, rectHeight);
            }
        };
    const GameplayInputFrame *pInput = context.currentGameplayInputFrame();
    const bool hovered = pInput != nullptr
        && GameplayHudCommon::isPointerInsideResolvedElement(area, pInput->pointerX, pInput->pointerY);
    const uint32_t borderColor = active ? SearchActiveBorderColor : SearchBorderColor;
    const float line = std::max(1.0f, std::round(area.scale * 0.75f));

    fill(area.x, area.y, area.width, area.height, SearchFillColor);

    if (hovered && !active)
    {
        fill(area.x, area.y, area.width, area.height, SearchHoverColor);
    }

    fill(area.x, area.y, area.width, line, borderColor);
    fill(area.x, area.y + area.height - line, area.width, line, borderColor);
    fill(area.x, area.y + line, line, area.height - 2.0f * line, borderColor);
    fill(area.x + area.width - line, area.y + line, line, area.height - 2.0f * line, borderColor);

    GameplayScreenRuntime::HudLayoutElement textStyle = style;

    if (text.empty() && !active)
    {
        textStyle.textColorAbgr = SearchPlaceholderColor;
        context.renderLayoutLabel(textStyle, area, placeholder, false);
    }
    else
    {
        // A steady caret, as in the alchemy bench search.
        context.renderLayoutLabel(textStyle, area, text + (active ? "_" : ""), false);
    }
}

std::optional<GameplayHudTextureHandle> coloredJournalPin(
    GameplayScreenRuntime &context, const GameplayJournalMapPin &pin)
{
    if (pin.personal || pin.entrance || pin.id < TransitionJournalMapNoteIdBase)
    {
        return std::nullopt;
    }

    const bool transition = isTransitionJournalMapNote(pin.id);
    HouseServiceType service = HouseServiceType::None;
    const char *pName = "__map_pin_transition__";
    if (!transition)
    {
        const HouseTable *pHouses = context.houseTable();
        const HouseEntry *pHouse = pHouses ? pHouses->get(pin.id - HouseJournalMapNoteIdBase) : nullptr;
        if (!pHouse)
        {
            return std::nullopt;
        }
        service = resolveHouseServiceType(*pHouse);
        switch (service)
        {
            case HouseServiceType::TrainingHall: pName = "__map_pin_training__"; break;
            case HouseServiceType::Shop: pName = "__map_pin_shop__"; break;
            case HouseServiceType::Transport: pName = "__map_pin_travel__"; break;
            default: return std::nullopt;
        }
    }

    GameplayUiRuntime &ui = context.gameplayUiRuntime();
    const std::optional<GameplayHudTextureHandle> source = ui.ensureHudTextureLoaded("map-pin");
    if (!source)
    {
        return std::nullopt;
    }

    std::optional<GameplayHudTextureHandle> pinTexture = ui.findCachedDynamicHudTexture(pName, source->textureName);
    if (!pinTexture)
    {
        int width = 0;
        int height = 0;
        const std::vector<uint8_t> *pPixels = ui.hudTexturePixels(source->textureName, width, height);
        if (!pPixels || pPixels->empty())
        {
            return std::nullopt;
        }

        // Remap the red pin's BGRA channels once per color, retaining its dark rim, highlights and alpha.
        std::vector<uint8_t> pixels = *pPixels;
        for (size_t i = 0; i + 3 < pixels.size(); i += 4)
        {
            const uint8_t red = pixels[i + 2];
            const uint8_t green = pixels[i + 1];
            if (transition)
            {
                pixels[i + 1] = (red + green) / 2;
            }
            else if (service == HouseServiceType::TrainingHall)
            {
                pixels[i] = red;
                pixels[i + 1] = (red + green) / 2;
                pixels[i + 2] = green;
            }
            else
            {
                pixels[i + 1] = red;
                pixels[i + 2] = service == HouseServiceType::Transport ? red : green;
            }
        }
        pinTexture = ui.ensureDynamicHudTexture(pName, width, height, pixels);
        if (!pinTexture)
        {
            return std::nullopt;
        }
        ui.setDynamicHudTextureContentSignature(pName, source->textureName);
    }
    pinTexture->width = source->width;
    pinTexture->height = source->height;
    return pinTexture;
}

void renderRuntimeMapNotes(
    GameplayScreenRuntime &context,
    const GameplayScreenRuntime::ResolvedHudLayoutElement &mapResolved,
    const GameplayUiController::JournalScreenState &journalScreen,
    const std::vector<GameplayJournalMapPin> &pins,
    const GameplayMinimapState *pMinimapState = nullptr)
{
    const uint32_t highlightedNoteId =
        journalScreen.hoveredMapNoteId != 0 ? journalScreen.hoveredMapNoteId : journalScreen.selectedMapNoteId;

    const auto renderNote =
        [&context, &mapResolved, &journalScreen, pMinimapState](
            const GameplayJournalMapPin &pin,
            bool highlighted)
        {
            // The player's own notes are gold; a known map entrance is a door, lit while hovered or selected.
            const char *pTextureName = pin.entrance
                ? (highlighted ? MapEntranceMarkerHoverTextureName : MapEntranceMarkerTextureName)
                : highlighted ? "map-pin2" : pin.personal ? "map-pin-personal" : "map-pin";
            std::optional<GameplayHudTextureHandle> pinTexture = coloredJournalPin(context, pin);
            // Enlarge the highlighted pin so its category stays visible while reading the label.
            const float scale = pinTexture && highlighted ? mapResolved.scale * 1.3f : mapResolved.scale;
            if (!pinTexture)
            {
                pinTexture = context.gameplayUiRuntime().ensureHudTextureLoaded(pTextureName);
            }

            if (!pinTexture)
            {
                return;
            }

            const GameplayJournalMapPoint screenPoint = gameplayJournalWorldToScreen(
                static_cast<float>(pin.x),
                static_cast<float>(pin.y),
                mapResolved.x,
                mapResolved.y,
                mapResolved.width,
                mapResolved.height,
                journalScreen,
                pMinimapState);
            const float pinWidth = float(pinTexture->width) * scale;
            const float pinHeight = float(pinTexture->height) * scale;

            submitJournalTextureClipped(
                context,
                *pinTexture,
                screenPoint.x - pinWidth * 0.5f,
                screenPoint.y - pinHeight * 0.5f,
                pinWidth,
                pinHeight,
                mapResolved);
        };

    // Doors under the notes, the highlighted pin on top.
    for (const bool entrances : {true, false})
    {
        for (const GameplayJournalMapPin &pin : pins)
        {
            if (pin.entrance == entrances && pin.id != highlightedNoteId)
            {
                renderNote(pin, false);
            }
        }
    }

    if (const GameplayJournalMapPin *pHighlighted = findGameplayJournalMapPin(pins, highlightedNoteId))
    {
        renderNote(*pHighlighted, true);
    }
}

// The map's last living counted monsters as red dots with a dark rim, over the notes and under the party's arrow, once
// few are left (GameplayMapProgressBar::showsRemainingMonsters): a Discord request, to find the last ones a map's
// completion needs. Only where the rules give a map progress (MAW); the ones the map hides stay unmarked.
void renderJournalRemainingMonsters(
    GameplayScreenRuntime &context,
    const GameplayScreenRuntime::ResolvedHudLayoutElement &mapResolved,
    const GameplayUiController::JournalScreenState &journalScreen,
    const GameplayMinimapState *pMinimapState)
{
    constexpr uint32_t DotColor = 0xff1c1ce6u;
    constexpr uint32_t RimColor = 0xff000000u;
    constexpr float DotLogicalSize = 4.0f;
    const Party *pParty = context.partyReadOnly();
    const IGameplayWorldRuntime *pWorld = context.worldRuntime();

    if (pParty == nullptr || pWorld == nullptr)
    {
        return;
    }

    // Both walks run at most once a tenth of a second, as the progress bar's.
    constexpr uint64_t MaxAgeMilliseconds = 100;
    const std::vector<GameplayWorldPoint> &marks = context.interactionState().remainingMonsterMarks.get(pWorld,
        SDL_GetTicks(), MaxAgeMilliseconds,
        [pParty, pWorld]()
        {
            std::vector<GameplayWorldPoint> found;
            const std::optional<RulesetMapProgress> progress = pParty->rules().monsters.mapProgress(*pWorld);
            MapKillProgress kills;

            if (!progress || !GameplayMapProgressBar::showsRemainingMonsters(*progress)
                || !pWorld->mapKillProgress(kills))
            {
                return found;
            }

            for (const size_t actorIndex : kills.remainingActors)
            {
                GameplayActorRulesView actor;

                if (pWorld->actorRulesView(actorIndex, actor) && !actor.isDead && !actor.isInvisible)
                {
                    found.push_back({actor.preciseX, actor.preciseY, actor.preciseZ});
                }
            }

            return found;
        });
    std::vector<GameplayJournalMapPoint> points;

    for (const GameplayWorldPoint &mark : marks)
    {
        points.push_back(gameplayJournalWorldToScreen(mark.x, mark.y, mapResolved.x, mapResolved.y,
            mapResolved.width, mapResolved.height, journalScreen, pMinimapState));
    }

    const std::optional<GameplayScreenRuntime::HudTextureHandle> dotTexture = points.empty()
        ? std::nullopt
        : context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__journal_remaining_monster__", DotColor);
    const std::optional<GameplayScreenRuntime::HudTextureHandle> rimTexture = points.empty()
        ? std::nullopt
        : context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__journal_remaining_monster__", RimColor);

    if (!dotTexture || !rimTexture)
    {
        return;
    }

    const float dotSize = std::max(3.0f, std::round(DotLogicalSize * mapResolved.scale));
    const float rimSize = std::max(1.0f, std::round(mapResolved.scale));
    std::vector<GameplayHudBatchQuad> quads;

    // Every rim first, so a pack of monsters reads as one red patch inside one rim.
    for (const bool dots : {false, true})
    {
        const float size = dots ? dotSize : dotSize + 2 * rimSize;

        for (const GameplayJournalMapPoint &point : points)
        {
            GameplayHudBatchQuad quad = {};
            quad.textureHandle = dots ? dotTexture->textureHandle : rimTexture->textureHandle;
            quad.x = std::round(point.x - dotSize * 0.5f) - (dots ? 0 : rimSize);
            quad.y = std::round(point.y - dotSize * 0.5f) - (dots ? 0 : rimSize);
            quad.width = size;
            quad.height = size;
            quad.clipped = true;
            quad.scissorX = uint16_t(std::max(0.0f, std::floor(mapResolved.x)));
            quad.scissorY = uint16_t(std::max(0.0f, std::floor(mapResolved.y)));
            quad.scissorWidth = uint16_t(std::max(0.0f, std::ceil(mapResolved.width)));
            quad.scissorHeight = uint16_t(std::max(0.0f, std::ceil(mapResolved.height)));
            quads.push_back(quad);
        }
    }

    context.submitHudQuadBatch(quads);
}

float resolvedLayoutFontScale(const GameplayScreenRuntime::HudLayoutElement &layout, float scale);

// A journal map quest marker under the pointer: its door and where and how large it is drawn.
struct JournalQuestMarkerHover
{
    const QuestMarkerDoor *pDoor = nullptr;
    float x = 0.0f;
    float y = 0.0f;
    float size = 0.0f;
};

// The current map's house doors with a quest hand-in (QuestHandInMarkers.h): the tinted ?, over the notes. It is about
// a house wide at the map's zoom, kept between a smallest readable size and the pins' size. Returns the one under the
// pointer.
JournalQuestMarkerHover renderJournalQuestMarkerDoors(
    GameplayScreenRuntime &context,
    const GameplayScreenRuntime::ResolvedHudLayoutElement &mapResolved,
    const GameplayUiController::JournalScreenState &journalScreen,
    const GameplayMinimapState *pMinimapState)
{
    constexpr float MarkerWorldSize = 640.0f;
    constexpr float SmallestLogicalSize = 6.0f;
    constexpr float LargestLogicalSize = 14.0f;
    JournalQuestMarkerHover hover;
    const std::vector<QuestMarkerDoor> &doors = context.questMarkerDoors();
    const std::optional<GameplayScreenRuntime::HudTextureHandle> texture = doors.empty()
        ? std::nullopt
        : context.gameplayUiRuntime().ensureHudTextureLoaded(QuestMarkerHudTextureName);

    if (!texture)
    {
        return hover;
    }

    const GameplayInputFrame *pInput = context.currentGameplayInputFrame();
    const bool pointerOnMap = pInput != nullptr
        && GameplayHudCommon::isPointerInsideResolvedElement(mapResolved, pInput->pointerX, pInput->pointerY);
    float bestDistanceSquared = std::numeric_limits<float>::max();
    std::vector<GameplayHudBatchQuad> quads;

    for (const QuestMarkerDoor &marker : doors)
    {
        const GameplayJournalMapPoint point = gameplayJournalWorldToScreen(marker.door.x, marker.door.y,
            mapResolved.x, mapResolved.y, mapResolved.width, mapResolved.height, journalScreen, pMinimapState);
        const GameplayJournalMapPoint along = gameplayJournalWorldToScreen(marker.door.x + MarkerWorldSize,
            marker.door.y, mapResolved.x, mapResolved.y, mapResolved.width, mapResolved.height, journalScreen,
            pMinimapState);
        const float size = std::clamp(std::hypot(along.x - point.x, along.y - point.y),
            SmallestLogicalSize * mapResolved.scale, LargestLogicalSize * mapResolved.scale);
        GameplayHudBatchQuad quad = {};
        quad.textureHandle = texture->textureHandle;
        quad.x = std::round(point.x - size * 0.5f);
        quad.y = std::round(point.y - size * 0.5f);
        quad.width = size;
        quad.height = size;
        quad.clipped = true;
        quad.scissorX = static_cast<uint16_t>(std::max(0.0f, std::floor(mapResolved.x)));
        quad.scissorY = static_cast<uint16_t>(std::max(0.0f, std::floor(mapResolved.y)));
        quad.scissorWidth = static_cast<uint16_t>(std::max(0.0f, std::ceil(mapResolved.width)));
        quad.scissorHeight = static_cast<uint16_t>(std::max(0.0f, std::ceil(mapResolved.height)));
        quad.tintAbgr = questMarkerColorAbgr(marker.state, 255);
        quads.push_back(quad);

        if (pointerOnMap)
        {
            const float radius = std::max(size * 0.6f, 6.0f * mapResolved.scale);
            const float dx = pInput->pointerX - point.x;
            const float dy = pInput->pointerY - point.y;
            const float distanceSquared = dx * dx + dy * dy;

            if (distanceSquared <= radius * radius && distanceSquared < bestDistanceSquared)
            {
                bestDistanceSquared = distanceSquared;
                hover = {&marker, point.x, point.y, size};
            }
        }
    }

    context.submitHudQuadBatch(quads);
    return hover;
}

// The hovered quest marker's quests, beside it inside the map: the house, then for each quest the resident who takes
// it, its journal text and whether the party can hand it in now. Drawn after the map's party arrow.
void renderJournalQuestMarkerPopup(
    GameplayScreenRuntime &context,
    const GameplayScreenRuntime::ResolvedHudLayoutElement &mapResolved,
    const JournalQuestMarkerHover &hover)
{
    constexpr uint32_t PopupFillColor = 0xe8101418u;
    constexpr uint32_t PopupBorderColor = 0xff4f8fb0u;
    constexpr uint32_t TitleColor = 0xff93c7e4u;
    constexpr uint32_t NameColor = 0xffc7dce5u;
    constexpr uint32_t QuestTextColor = 0xffb8c0c4u;
    const GameplayScreenRuntime::HudLayoutElement *pStyle = context.findHudLayoutElement("JournalMapQuestPopupText");
    const std::optional<GameplayScreenRuntime::HudFontHandle> font =
        pStyle != nullptr ? context.findHudFont(pStyle->fontName) : std::nullopt;

    if (hover.pDoor == nullptr || !font)
    {
        return;
    }

    struct PopupLine
    {
        std::string text;
        uint32_t colorAbgr = 0;
        bool gapBefore = false;
    };

    const float scale = mapResolved.scale;
    const float fontScale = resolvedLayoutFontScale(*pStyle, scale);
    const float lineHeight = static_cast<float>(font->fontHeight) * fontScale;
    const float padding = 5.0f * scale;
    const float gap = 3.0f * scale;
    const float popupWidth = std::min(pStyle->width * scale, mapResolved.width);
    const float textWidth = (popupWidth - 2.0f * padding) / fontScale;
    std::vector<PopupLine> lines;
    const HouseTable *pHouseTable = context.houseTable();
    const NpcDialogTable *pNpcTable = context.npcDialogTable();
    const JournalQuestTable *pQuestTable = context.journalQuestTable();
    const HouseEntry *pHouse = pHouseTable != nullptr ? pHouseTable->get(hover.pDoor->door.houseId) : nullptr;

    if (pHouse != nullptr && !pHouse->name.empty())
    {
        lines.push_back({Engine::localize(pHouse->name, "house"), TitleColor, false});
    }

    for (const QuestMarkerHandIn &handIn : hover.pDoor->handIns)
    {
        const NpcEntry *pNpc = pNpcTable != nullptr ? pNpcTable->getNpc(handIn.npcId) : nullptr;
        const JournalQuestEntry *pQuest = pQuestTable != nullptr ? pQuestTable->find(handIn.qbitId) : nullptr;
        bool first = !lines.empty();

        if (pNpc != nullptr && !pNpc->name.empty())
        {
            lines.push_back({Engine::localize(pNpc->name), NameColor, first});
            first = false;
        }

        if (pQuest != nullptr)
        {
            for (const std::string &line : context.wrapHudTextToWidth(*font, Engine::localize(pQuest->text), textWidth))
            {
                lines.push_back({line, QuestTextColor, first});
                first = false;
            }
        }

        lines.push_back({handIn.state == Mm9QuestMarkerState::Ready ? Engine::tr("Ready to hand in")
                                                                    : Engine::tr("Not ready to hand in yet"),
            questMarkerColorAbgr(handIn.state, 255), first});
    }

    float popupHeight = 2.0f * padding;

    for (const PopupLine &line : lines)
    {
        popupHeight += lineHeight + (line.gapBefore ? gap : 0.0f);
    }

    // Right of the marker, else left of it; inside the map.
    const float offset = hover.size * 0.6f + 4.0f * scale;
    float x = hover.x + offset;

    if (x + popupWidth > mapResolved.x + mapResolved.width)
    {
        x = hover.x - offset - popupWidth;
    }

    x = std::round(std::max(mapResolved.x, x));
    const float y = std::round(std::max(mapResolved.y,
        std::min(hover.y - popupHeight * 0.5f, mapResolved.y + mapResolved.height - popupHeight)));
    const auto fill = [&context](float fillX, float fillY, float fillWidth, float fillHeight, uint32_t colorAbgr)
    {
        const std::optional<GameplayScreenRuntime::HudTextureHandle> solid =
            context.gameplayUiRuntime().ensureSolidHudTextureLoaded(
                "__journal_quest_popup_" + std::to_string(colorAbgr) + "__", colorAbgr);

        if (solid)
        {
            context.submitHudTexturedQuad(*solid, fillX, fillY, fillWidth, fillHeight);
        }
    };
    const float border = std::max(1.0f, std::round(scale * 0.75f));
    fill(x, y, popupWidth, popupHeight, PopupFillColor);
    fill(x, y, popupWidth, border, PopupBorderColor);
    fill(x, y + popupHeight - border, popupWidth, border, PopupBorderColor);
    fill(x, y + border, border, popupHeight - 2.0f * border, PopupBorderColor);
    fill(x + popupWidth - border, y + border, border, popupHeight - 2.0f * border, PopupBorderColor);

    float lineY = y + padding;

    for (const PopupLine &line : lines)
    {
        lineY += line.gapBefore ? gap : 0.0f;
        context.renderHudTextLine(pStyle->fontName, line.colorAbgr, line.text, std::round(x + padding),
            std::round(lineY), fontScale);
        lineY += lineHeight;
    }
}

std::string journalMapCoordinatesText(
    const GameplayScreenRuntime &context,
    const GameplayUiController::JournalScreenState &journalScreen,
    const GameplayJournalMapPin *pActiveNote)
{
    if (pActiveNote != nullptr)
    {
        return Engine::tr("x: {x}  y: {y}",
            {{"x", std::to_string(pActiveNote->x)}, {"y", std::to_string(pActiveNote->y)}});
    }

    if (journalScreen.mapCursorWorldValid)
    {
        return Engine::tr("x: {x}  y: {y}",
            {{"x", std::to_string(static_cast<int>(std::round(journalScreen.mapCursorWorldX)))},
                {"y", std::to_string(static_cast<int>(std::round(journalScreen.mapCursorWorldY)))}});
    }

    return Engine::tr("x: {x}  y: {y}", {{"x", std::to_string(static_cast<int>(std::round(context.partyX())))},
        {"y", std::to_string(static_cast<int>(std::round(context.partyY())))}});
}

void renderJournalMapTextFields(
    GameplayScreenRuntime &context,
    const GameplayUiController::JournalScreenState &journalScreen,
    int width,
    int height,
    const GameplayJournalMapPin *pActiveNote)
{
    const GameplayScreenRuntime::HudLayoutElement *pNoteLayout =
        context.findHudLayoutElement("JournalMapNoteText");
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> noteResolved =
        pNoteLayout != nullptr
            ? context.resolveHudLayoutElement(
                "JournalMapNoteText",
                width,
                height,
                pNoteLayout->width,
                pNoteLayout->height)
            : std::nullopt;
    const GameplayScreenRuntime::HudLayoutElement *pCoordsLayout =
        context.findHudLayoutElement("JournalMapCoordinatesText");
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> coordsResolved =
        pCoordsLayout != nullptr
            ? context.resolveHudLayoutElement(
                "JournalMapCoordinatesText",
                width,
                height,
                pCoordsLayout->width,
                pCoordsLayout->height)
            : std::nullopt;

    if (pNoteLayout != nullptr && noteResolved)
    {
        if (journalScreen.mapNoteEditing)
        {
            // A personal note being written, with a steady caret as in the search fields.
            context.renderLayoutLabel(*pNoteLayout, *noteResolved, journalScreen.mapNoteEditText + "_");
        }
        else if (pActiveNote != nullptr)
        {
            // A door says which dungeon it leads into, by the dungeon's name.
            const std::string label = isTransitionJournalMapNote(pActiveNote->id)
                ? Engine::localize(context.mapDisplayName(pActiveNote->text))
                : pActiveNote->entrance ? Engine::localize(pActiveNote->text) : pActiveNote->text;
            context.renderLayoutLabel(*pNoteLayout, *noteResolved, label);
        }
        else
        {
            GameplayScreenRuntime::HudLayoutElement hintStyle = *pNoteLayout;
            hintStyle.textColorAbgr = 0xff70818au;
            context.renderLayoutLabel(hintStyle, *noteResolved, Engine::tr("Right-click the map to add your own note"));
        }
    }

    if (pCoordsLayout != nullptr && coordsResolved)
    {
        const std::string coordsText = journalMapCoordinatesText(context, journalScreen, pActiveNote);
        context.renderLayoutLabel(*pCoordsLayout, *coordsResolved, coordsText);
    }
}

void renderJournalVectorMap(
    GameplayScreenRuntime &context,
    const GameplayScreenRuntime::ResolvedHudLayoutElement &mapResolved,
    GameplayUiController::JournalScreenState &journalScreen,
    const std::vector<GameplayJournalMapPin> &pins)
{
    GameplayMinimapState minimapState = {};

    if (!context.tryGetGameplayMinimapState(minimapState) || !minimapState.vectorBackground)
    {
        return;
    }

    const std::optional<GameplayScreenRuntime::HudTextureHandle> backgroundTexture =
        context.gameplayUiRuntime().ensureSolidHudTextureLoaded(
            "__journal_vector_map_background__",
            GameplayUiSkin::MapSurface);

    if (backgroundTexture)
    {
        context.submitHudTexturedQuad(
            *backgroundTexture,
            mapResolved.x,
            mapResolved.y,
            mapResolved.width,
            mapResolved.height);
    }

    const GameplayJournalMapTransform transform = gameplayJournalMapTransform(
        journalScreen,
        &minimapState,
        mapResolved.width,
        mapResolved.height);
    const float uSpan = transform.uSpan;
    const float vSpan = transform.vSpan;
    const float uOrigin = transform.uOrigin;
    const float vOrigin = transform.vOrigin;
    const uint16_t mapScissorX = static_cast<uint16_t>(std::max(0.0f, std::floor(mapResolved.x)));
    const uint16_t mapScissorY = static_cast<uint16_t>(std::max(0.0f, std::floor(mapResolved.y)));
    const uint16_t mapScissorWidth = static_cast<uint16_t>(std::max(1.0f, std::ceil(mapResolved.width)));
    const uint16_t mapScissorHeight = static_cast<uint16_t>(std::max(1.0f, std::ceil(mapResolved.height)));
    std::vector<GameplayHudBatchQuad> mapQuads;
    std::vector<GameplayMinimapLineState> mapLines;
    std::unordered_map<uint32_t, std::optional<GameplayScreenRuntime::HudTextureHandle>> lineTextureByColor;

    context.collectGameplayMinimapLines(mapLines);

    for (const GameplayMinimapLineState &line : mapLines)
    {
        const float lineX0 = mapResolved.x + ((line.u0 - uOrigin) / std::max(uSpan, 0.000001f)) * mapResolved.width;
        const float lineY0 = mapResolved.y + ((line.v0 - vOrigin) / std::max(vSpan, 0.000001f)) * mapResolved.height;
        const float lineX1 = mapResolved.x + ((line.u1 - uOrigin) / std::max(uSpan, 0.000001f)) * mapResolved.width;
        const float lineY1 = mapResolved.y + ((line.v1 - vOrigin) / std::max(vSpan, 0.000001f)) * mapResolved.height;

        if ((lineX0 < mapResolved.x && lineX1 < mapResolved.x)
            || (lineX0 > mapResolved.x + mapResolved.width && lineX1 > mapResolved.x + mapResolved.width)
            || (lineY0 < mapResolved.y && lineY1 < mapResolved.y)
            || (lineY0 > mapResolved.y + mapResolved.height && lineY1 > mapResolved.y + mapResolved.height))
        {
            continue;
        }

        std::optional<GameplayScreenRuntime::HudTextureHandle> &lineTexture = lineTextureByColor[line.colorAbgr];

        if (!lineTexture)
        {
            lineTexture =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__journal_vector_map_line__", line.colorAbgr);
        }

        if (!lineTexture)
        {
            continue;
        }

        GameplayHudBatchQuad quad = {};
        quad.textureHandle = lineTexture->textureHandle;
        quad.x = lineX0;
        quad.y = lineY0;
        quad.x2 = lineX1;
        quad.y2 = lineY1;
        quad.width = std::max(1.0f, mapResolved.scale);
        quad.line = true;
        quad.clipped = true;
        quad.scissorX = mapScissorX;
        quad.scissorY = mapScissorY;
        quad.scissorWidth = mapScissorWidth;
        quad.scissorHeight = mapScissorHeight;
        mapQuads.push_back(quad);
    }

    context.submitHudQuadBatch(mapQuads);

    if (context.worldRuntime() == nullptr || context.partyReadOnly() == nullptr)
    {
        return;
    }

    renderRuntimeMapNotes(context, mapResolved, journalScreen, pins, &minimapState);
    const JournalQuestMarkerHover questHover =
        renderJournalQuestMarkerDoors(context, mapResolved, journalScreen, &minimapState);
    renderJournalRemainingMonsters(context, mapResolved, journalScreen, &minimapState);

    const GameplayJournalMapPoint markerPoint = gameplayJournalWorldToScreen(
        context.partyX(),
        context.partyY(),
        mapResolved.x,
        mapResolved.y,
        mapResolved.width,
        mapResolved.height,
        journalScreen,
        &minimapState);
    const int arrowIndex = outdoorMinimapArrowIndex(
        gameplayMinimapDisplayYaw(minimapState, context.gameplayCameraYawRadians()));
    const std::optional<GameplayScreenRuntime::HudTextureHandle> arrowTexture =
        context.gameplayUiRuntime().ensureHudTextureLoaded("MAPDIR" + std::to_string(arrowIndex + 1));

    if (arrowTexture)
    {
        const float arrowWidth = static_cast<float>(arrowTexture->width) * mapResolved.scale;
        const float arrowHeight = static_cast<float>(arrowTexture->height) * mapResolved.scale;
        submitJournalTextureClipped(
            context,
            *arrowTexture,
            markerPoint.x - arrowWidth * 0.5f,
            markerPoint.y - arrowHeight * 0.5f,
            arrowWidth,
            arrowHeight,
            mapResolved);
    }

    renderJournalQuestMarkerPopup(context, mapResolved, questHover);
}

std::string journalMainIconTextureName(
    const std::string &prefix,
    int frameCount,
    bool hovered,
    float elapsedSeconds)
{
    int frameIndex = 1;

    if (hovered && frameCount > 1)
    {
        frameIndex = 1 + (static_cast<int>(std::floor(elapsedSeconds * JournalMainIconAnimationFps)) % frameCount);
    }

    char buffer[32] = {};
    std::snprintf(buffer, sizeof(buffer), "%s_%02d", prefix.c_str(), frameIndex);
    return buffer;
}

std::string journalNotesCategoryTitle(GameplayUiController::JournalNotesCategory category)
{
    switch (category)
    {
        case GameplayUiController::JournalNotesCategory::Potion:
            return Engine::tr("Potion Notes");
        case GameplayUiController::JournalNotesCategory::Fountain:
            return Engine::tr("Fountains");
        case GameplayUiController::JournalNotesCategory::Obelisk:
            return Engine::tr("Obelisk Notes");
        case GameplayUiController::JournalNotesCategory::Seer:
            return Engine::tr("Seer Notes");
        case GameplayUiController::JournalNotesCategory::Misc:
            return Engine::tr("Miscellaneous");
        case GameplayUiController::JournalNotesCategory::Trainer:
            return Engine::tr("Teacher Locations");
        case GameplayUiController::JournalNotesCategory::Arcomage:
            return Engine::tr("Arcomage");
    }

    return Engine::tr("Notes");
}

struct JournalStackedPageEntry
{
    std::vector<std::string> lines;
    std::vector<uint8_t> paragraphEnds;
};

struct JournalStackedPage
{
    std::vector<JournalStackedPageEntry> entries;
};

struct JournalStoryPage
{
    std::string title;
    std::vector<std::string> lines;
    std::vector<uint8_t> paragraphEnds;
};

JournalStackedPageEntry wrapJournalParagraphs(const GameplayScreenRuntime &context,
    const auto &font, const std::string &text, float width)
{
    JournalStackedPageEntry result;
    size_t start = 0;
    do
    {
        const size_t end = text.find('\n', start);
        const std::string paragraph = text.substr(start, end == std::string::npos ? end : end - start);
        std::vector<std::string> lines = context.wrapHudTextToWidth(font, paragraph, width);
        if (lines.empty())
        {
            lines.emplace_back();
        }
        for (size_t i = 0; i < lines.size(); ++i)
        {
            result.lines.push_back(std::move(lines[i]));
            result.paragraphEnds.push_back(i + 1 == lines.size());
        }
        if (end == std::string::npos)
        {
            break;
        }
        start = end + 1;
    } while (start <= text.size());
    return result;
}

std::vector<JournalStackedPage> buildJournalStackedPages(
    const GameplayScreenRuntime &context,
    const auto &font,
    const std::vector<std::string> &texts,
    float pageWidthPixels,
    float pageHeightPixels,
    float fontScale)
{
    std::vector<JournalStackedPage> pages;

    if (texts.empty())
    {
        return pages;
    }

    const float wrapWidth = std::max(1.0f, pageWidthPixels / std::max(0.1f, fontScale));
    const float lineHeight = std::max(1.0f, static_cast<float>(font.fontHeight) * fontScale);
    const float dividerGap = std::max(10.0f, 12.0f * fontScale);
    const size_t maxLinesPerPage = std::max<size_t>(1, static_cast<size_t>(std::floor(pageHeightPixels / lineHeight)));
    JournalStackedPage currentPage = {};
    float currentHeight = 0.0f;

    for (const std::string &text : texts)
    {
        const JournalStackedPageEntry wrapped = wrapJournalParagraphs(context, font, text, wrapWidth);
        size_t first = 0;
        while (first < wrapped.lines.size())
        {
            const float gap = currentPage.entries.empty() ? 0 : dividerGap;
            size_t available = static_cast<size_t>(std::max(0.0f,
                std::floor((pageHeightPixels - currentHeight - gap) / lineHeight)));
            const size_t remaining = wrapped.lines.size() - first;
            if (!currentPage.entries.empty() && (available == 0 || (remaining <= maxLinesPerPage && remaining > available)))
            {
                pages.push_back(std::move(currentPage));
                currentPage = {};
                currentHeight = 0;
                continue;
            }
            available = std::max(size_t{1}, available);
            const size_t last = std::min(wrapped.lines.size(), first + available);
            JournalStackedPageEntry entry;
            entry.lines.assign(wrapped.lines.begin() + first, wrapped.lines.begin() + last);
            entry.paragraphEnds.assign(wrapped.paragraphEnds.begin() + first, wrapped.paragraphEnds.begin() + last);
            currentHeight += gap + (last - first) * lineHeight;
            currentPage.entries.push_back(std::move(entry));
            first = last;
            if (first < wrapped.lines.size())
            {
                pages.push_back(std::move(currentPage));
                currentPage = {};
                currentHeight = 0;
            }
        }
    }

    if (!currentPage.entries.empty())
    {
        pages.push_back(std::move(currentPage));
    }

    return pages;
}

std::vector<JournalStoryPage> buildJournalStoryPages(
    const GameplayScreenRuntime &context,
    const auto &font,
    const JournalHistoryTable &historyTable,
    const EventRuntimeState *pEventRuntimeState,
    const Party *pParty,
    float pageWidthPixels,
    float pageHeightPixels,
    float fontScale)
{
    std::vector<JournalStoryPage> pages;

    if (pEventRuntimeState == nullptr || pParty == nullptr)
    {
        return pages;
    }

    const float wrapWidth = std::max(1.0f, pageWidthPixels / std::max(0.1f, fontScale));
    const size_t linesPerPage = std::max<size_t>(
        1,
        static_cast<size_t>(std::floor(pageHeightPixels / std::max(1.0f, static_cast<float>(font.fontHeight) * fontScale))));
    const uint32_t historyContinentId = context.activeHistoryContinentId();
    const std::unordered_map<uint32_t, int32_t> &historyEventTimes =
        pParty->campaign().historyEventTimes(normalizedHistoryContinentId(historyContinentId));

    for (const JournalHistoryEntry &entry : historyTable.entriesForContinent(historyContinentId))
    {
        const auto historyTimeIt = historyEventTimes.find(entry.id);
        const std::optional<int32_t> gameMinutes = historyTimeIt != historyEventTimes.end()
            ? std::optional<int32_t>(historyTimeIt->second)
            : forwardHistoryEntryTime(normalizedHistoryContinentId(historyContinentId), entry.id);

        if (!gameMinutes)
        {
            continue;
        }

        const JournalStackedPageEntry wrapped = wrapJournalParagraphs(context, font,
            StoryTextFormatter::format(Engine::localize(entry.text), *pParty, *gameMinutes), wrapWidth);
        const std::vector<std::string> &wrappedLines = wrapped.lines;

        for (size_t lineIndex = 0; lineIndex < wrappedLines.size(); lineIndex += linesPerPage)
        {
            JournalStoryPage page = {};
            page.title = Engine::localize(entry.pageTitle);

            const size_t endIndex = std::min(wrappedLines.size(), lineIndex + linesPerPage);

            for (size_t chunkIndex = lineIndex; chunkIndex < endIndex; ++chunkIndex)
            {
                page.lines.push_back(wrappedLines[chunkIndex]);
                page.paragraphEnds.push_back(wrapped.paragraphEnds[chunkIndex]);
            }

            pages.push_back(std::move(page));
        }
    }

    return pages;
}

struct UtilityOverlayRenderLayout
{
    float panelX = 0.0f;
    float panelY = 0.0f;
    float panelWidth = 0.0f;
    float panelHeight = 0.0f;
    float closeX = 0.0f;
    float closeY = 0.0f;
    float closeSize = 0.0f;
    float titleX = 0.0f;
    float titleY = 0.0f;
    float contentX = 0.0f;
    float contentY = 0.0f;
    float contentWidth = 0.0f;
    float rowHeight = 0.0f;
    float rowGap = 0.0f;
    float tabWidth = 0.0f;
    float tabHeight = 0.0f;
    float tabGap = 0.0f;
    float scale = 1.0f;
};

UtilityOverlayRenderLayout computeUtilityOverlayRenderLayout(int screenWidth, int screenHeight)
{
    const float width = static_cast<float>(std::max(screenWidth, 1));
    const float height = static_cast<float>(std::max(screenHeight, 1));
    const float scale = std::clamp(std::min(width / 640.0f, height / 480.0f), 0.8f, MaxUiScale);

    UtilityOverlayRenderLayout layout = {};
    layout.scale = scale;
    layout.panelWidth = std::round(380.0f * scale);
    layout.panelHeight = std::round(320.0f * scale);
    layout.panelX = std::round((width - layout.panelWidth) * 0.5f);
    layout.panelY = std::round((height - layout.panelHeight) * 0.5f);
    layout.closeSize = std::round(24.0f * scale);
    layout.closeX = std::round(layout.panelX + layout.panelWidth - layout.closeSize - 12.0f * scale);
    layout.closeY = std::round(layout.panelY + 12.0f * scale);
    layout.titleX = std::round(layout.panelX + 24.0f * scale);
    layout.titleY = std::round(layout.panelY + 20.0f * scale);
    layout.contentX = std::round(layout.panelX + 24.0f * scale);
    layout.contentY = std::round(layout.panelY + 82.0f * scale);
    layout.contentWidth = std::round(layout.panelWidth - 48.0f * scale);
    layout.rowHeight = std::round(42.0f * scale);
    layout.rowGap = std::round(6.0f * scale);
    layout.tabWidth = std::round(120.0f * scale);
    layout.tabHeight = std::round(28.0f * scale);
    layout.tabGap = std::round(10.0f * scale);
    return layout;
}

bool utilityOverlayPointInsideRect(float x, float y, float rectX, float rectY, float rectWidth, float rectHeight)
{
    return x >= rectX && x < rectX + rectWidth && y >= rectY && y < rectY + rectHeight;
}

bool isUtilityTownPortalDestinationUnlocked(
    const Party *pParty,
    const GameplayTownPortalDestination &destination)
{
    if (destination.unlockQBitId == 0)
    {
        return true;
    }

    if (pParty == nullptr)
    {
        return false;
    }

    return pParty->campaign().hasQuestBit(destination.unlockQBitId);
}

size_t utilityOverlayMaxLloydBeaconSlots(const Character *pCharacter)
{
    if (pCharacter == nullptr)
    {
        return 1;
    }

    const CharacterSkill *pWaterSkill = pCharacter->findSkill("WaterMagic");

    if (pWaterSkill == nullptr)
    {
        return 1;
    }

    switch (pWaterSkill->mastery)
    {
        case SkillMastery::Master:
        case SkillMastery::Grandmaster:
            return 5;

        case SkillMastery::Expert:
            return 3;

        case SkillMastery::Normal:
        case SkillMastery::None:
        default:
            return 1;
    }
}

std::string formatUtilityDurationText(float remainingSeconds)
{
    return lloydsBeaconRemainingDurationText(remainingSeconds);
}

void renderHudLines(
    const GameplayScreenRuntime &context,
    const auto &font,
    uint32_t colorAbgr,
    const std::vector<std::string> &lines,
    float x,
    float y,
    float fontScale,
    float justifiedWidth = 0.0f,
    const std::vector<uint8_t> &paragraphEnds = {})
{
    const GameplayHudFontLayer coloredMainLayer = context.hudFontMainLayer(font, colorAbgr);


    const float lineHeight = static_cast<float>(font.fontHeight) * fontScale;

    for (size_t index = 0; index < lines.size(); ++index)
    {
        const float lineY = y + static_cast<float>(index) * lineHeight;
        const std::string &line = lines[index];
        const size_t spaces = std::count(line.begin(), line.end(), ' ');
        const bool finalLine = index < paragraphEnds.size() ? paragraphEnds[index] != 0 : index + 1 == lines.size();
        if (justifiedWidth <= 0 || finalLine || spaces == 0)
        {
            context.renderHudFontLayer(font, font.shadowLayer(), line, x, lineY, fontScale);
            context.renderHudFontLayer(font, coloredMainLayer, line, x, lineY, fontScale);
            continue;
        }
        const float extra = std::max(0.0f,
            justifiedWidth - context.measureHudTextWidth(font.fontName, line) * fontScale) / spaces;
        float pen = x;
        size_t first = 0;
        // Each word is drawn on its own, so it starts with the colour code still open before it.
        std::string openCode;
        while (first < line.size())
        {
            const size_t space = line.find(' ', first);
            const size_t last = space == std::string::npos ? line.size() : space + 1;
            const std::string word = openCode + line.substr(first, last - first);
            std::vector<std::string> carried = {word, std::string()};
            GameplayHudCommon::carryTextColorsAcrossLines(carried);
            openCode = carried[1];
            context.renderHudFontLayer(font, font.shadowLayer(), word, pen, lineY, fontScale);
            context.renderHudFontLayer(font, coloredMainLayer, word, pen, lineY, fontScale);
            pen += context.measureHudTextWidth(font.fontName, word) * fontScale + extra;
            first = last;
        }
    }
}

void renderCharacterAwardsList(
    GameplayScreenRuntime &context,
    const Character *pCharacter,
    const Party *pParty,
    int width,
    int height)
{
    const UiLayoutManager::LayoutElement *pListLayout = context.findHudLayoutElement("CharacterAwardsList");

    if (pListLayout == nullptr)
    {
        return;
    }

    const std::optional<GameplayResolvedHudLayoutElement> listRect =
        context.resolveHudLayoutElement(
            "CharacterAwardsList",
            width,
            height,
            pListLayout->width,
            pListLayout->height);

    if (!listRect)
    {
        return;
    }

    const std::optional<GameplayHudFontHandle> font = context.findHudFont(pListLayout->fontName);

    if (!font)
    {
        return;
    }

    float fontScale = listRect->scale * std::max(0.1f, pListLayout->textScale);

    if (fontScale >= 1.0f)
    {
        fontScale = snappedHudFontScale(fontScale);
    }
    else
    {
        fontScale = std::max(0.5f, fontScale);
    }

    std::vector<VisibleAward> awards;
    const AwardTable *pAwardTable = context.awardTable();

    if (pAwardTable != nullptr && pCharacter != nullptr && pParty != nullptr)
    {
        awards = buildVisibleAwards(
            *pAwardTable,
            *pCharacter,
            *pParty,
            [&context](uint32_t autonoteId)
            {
                return context.isAutonoteUnlocked(autonoteId);
            });
    }

    const float lineHeight = static_cast<float>(font->fontHeight) * fontScale;
    const float awardGap = 8.0f * listRect->scale;
    const float wrapWidth = std::max(1.0f, listRect->width - pListLayout->textPadX * listRect->scale);
    std::vector<std::vector<std::string>> wrappedAwardLines;
    std::vector<float> awardHeights;
    wrappedAwardLines.reserve(awards.size());
    awardHeights.reserve(awards.size());

    for (const VisibleAward &award : awards)
    {
        std::vector<std::string> wrappedLines =
            context.wrapHudTextToWidth(*font, Engine::localizeKnown(award.text), wrapWidth / fontScale);

        if (wrappedLines.empty())
        {
            wrappedLines.push_back("");
        }

        awardHeights.push_back(lineHeight * static_cast<float>(wrappedLines.size()));
        wrappedAwardLines.push_back(std::move(wrappedLines));
    }

    const auto suffixFits =
        [&awardHeights, listRect, awardGap](size_t startIndex) -> bool
        {
            float y = 0.0f;

            for (size_t index = startIndex; index < awardHeights.size(); ++index)
            {
                y += awardHeights[index];

                if (y > listRect->height)
                {
                    return false;
                }

                y += awardGap;
            }

            return true;
        };

    size_t maximumScrollOffset = 0;

    while (maximumScrollOffset < awards.size() && !suffixFits(maximumScrollOffset))
    {
        ++maximumScrollOffset;
    }

    if (!awards.empty())
    {
        maximumScrollOffset = std::min(maximumScrollOffset, awards.size() - 1);
    }

    GameplayUiController::CharacterScreenState &characterScreen = context.characterScreen();
    characterScreen.awardScrollOffset = std::min(characterScreen.awardScrollOffset, maximumScrollOffset);

    float textY = std::round(listRect->y + pListLayout->textPadY * listRect->scale);
    const float textX = std::round(listRect->x + pListLayout->textPadX * listRect->scale);

    for (size_t awardIndex = characterScreen.awardScrollOffset; awardIndex < awards.size(); ++awardIndex)
    {
        if (textY > listRect->y && textY + awardHeights[awardIndex] > listRect->y + listRect->height)
        {
            break;
        }

        const size_t colorIndex =
            static_cast<size_t>(std::max(0, awards[awardIndex].priority)) % CharacterAwardColorsAbgr.size();
        renderHudLines(
            context,
            *font,
            CharacterAwardColorsAbgr[colorIndex],
            wrappedAwardLines[awardIndex],
            textX,
            textY,
            fontScale);
        textY += awardHeights[awardIndex] + awardGap;
    }

    characterScreen.awardMaximumScrollOffset = maximumScrollOffset;
    float contentHeight = 0;
    for (float height : awardHeights)
    {
        contentHeight += height + awardGap;
    }
    characterScreen.awardVisibleFraction = maximumScrollOffset == 0 ? 1.0f
        : std::min(1.0f, listRect->height / std::max(1.0f, contentHeight));
    GameplayUiSkin::renderScrollbar(context, *listRect,
        maximumScrollOffset > 0 ? float(characterScreen.awardScrollOffset) / maximumScrollOffset : 0,
        characterScreen.awardVisibleFraction, characterScreen.scrollDragOffset.has_value());

}

struct RestDateText
{
    int weekday = 0;
    int day = 1;
    int month = 1;
    int year = RestStartingYear;
};

RestDateText formatRestDateText(float gameMinutes)
{
    const int totalDays = std::max(0, static_cast<int>(std::floor(gameMinutes / 1440.0f)));
    RestDateText result = {};
    result.weekday = totalDays % 7;
    result.year = RestStartingYear + totalDays / (RestDaysPerMonth * RestMonthsPerYear);
    result.month = 1 + (totalDays / RestDaysPerMonth) % RestMonthsPerYear;
    result.day = 1 + totalDays % RestDaysPerMonth;
    return result;
}

bool tryParseInteger(const std::string &value, int &parsedValue)
{
    if (value.empty())
    {
        return false;
    }

    size_t parsedCharacters = 0;

    try
    {
        parsedValue = std::stoi(value, &parsedCharacters);
    }
    catch (...)
    {
        return false;
    }

    return parsedCharacters == value.size();
}

struct InventoryGridMetrics
{
    float x = 0.0f;
    float y = 0.0f;
    float cellWidth = 0.0f;
    float cellHeight = 0.0f;
    float scale = 1.0f;
};

struct InventoryItemScreenRect
{
    float x = 0.0f;
    float y = 0.0f;
    float width = 0.0f;
    float height = 0.0f;
};

// A switched-off skill's name on the skills page (and the rotation label while the rotation is off).
constexpr uint32_t SkillSwitchedOffText = 0xff8a9aa0u;

struct CharacterSkillUiRow
{
    std::string canonicalName;
    std::string label;
    std::string level;
    bool upgradeable = false;
    // The next raise's cost when the rules show it ("3 pts"), and whether shared skills lower it.
    std::string raiseCost;
    bool raiseCostShared = false;
    // The row's on/off switch when the rules give the skill one (MAW's Cover and Mana Shield): whether it is on.
    std::optional<bool> switchOn;
    // What items, followers and potions add to the level (Character::skillBonus, after MAW's cap at the trained
    // level), drawn after it ("5+2"); raising costs and teachers go by the level itself.
    int levelBonus = 0;
};

struct CharacterSkillUiData
{
    std::vector<CharacterSkillUiRow> weaponRows;
    std::vector<CharacterSkillUiRow> magicRows;
    std::vector<CharacterSkillUiRow> armorRows;
    std::vector<CharacterSkillUiRow> miscRows;
    // Shown only when the character has a technology skill, so home-world sheets are unchanged.
    std::vector<CharacterSkillUiRow> techRows;
    // The Magic heading's rotation switch when the character has one (MAW's Elementalists): whether it is on.
    std::optional<bool> rotationOn;
};

constexpr size_t AdventurersInnVisibleRows = 4;
constexpr size_t AdventurersInnVisibleColumns = 2;
constexpr size_t AdventurersInnVisibleCount = AdventurersInnVisibleRows * AdventurersInnVisibleColumns;
constexpr float AdventurersInnPortraitX = 34.0f;
constexpr float AdventurersInnPortraitY = 47.0f;
constexpr float AdventurersInnPortraitWidth = 62.0f;
constexpr float AdventurersInnPortraitHeight = 72.0f;
constexpr float AdventurersInnPortraitGapX = 3.0f;
constexpr float AdventurersInnPortraitGapY = 3.0f;
constexpr float AdventurersInnColumn1X = 200.0f;
constexpr float AdventurersInnColumn1Y = 50.0f;
constexpr float AdventurersInnColumn2X = 330.0f;
constexpr float AdventurersInnColumn2Y = 82.0f;
constexpr float AdventurersInnBlurbX = 200.0f;
constexpr float AdventurersInnBlurbY = 210.0f;
constexpr float AdventurersInnBlurbWidth = 236.0f;
constexpr float AdventurersInnColumnLineStep = 16.0f;
constexpr uint32_t AdventurersInnTextColorAbgr = GameplayUiSkin::Ivory;
constexpr uint32_t CharacterDetailGoldColorAbgr = 0xff8ed9e9u;

struct SplitCharacterStatValue
{
    std::string actualText = "0";
    std::string baseText = "0";
    uint32_t actualColorAbgr = GameplayUiSkin::Ivory;
    bool active = false;
    // Text before the value the rules add (MAW: a resistance's share of hits taken off); with it the row shows the
    // actual value alone, as MAW's does.
    std::string prefixText;
};

struct QuickReferenceRow
{
    const char *pLabel = "";
    float y = 0.0f;
};

constexpr std::array<QuickReferenceRow, 14> QuickReferenceRows = {{
    {"Name", 18.0f},
    {"Level", 47.0f},
    {"Class", 67.0f},
    {"HP", 87.0f},
    {"SP", 107.0f},
    {"AC", 127.0f},
    {"Attack", 147.0f},
    {"Dmg", 167.0f},
    {"Shoot", 187.0f},
    {"Dmg", 207.0f},
    {"Skills", 227.0f},
    {"Points", 247.0f},
    {"Cond", 267.0f},
    {"QSpell", 287.0f},
}};

constexpr std::array<float, 5> QuickReferenceMemberColumnX = {{
    106.0f,
    214.0f,
    322.0f,
    430.0f,
    538.0f,
}};

std::string formatQuickReferenceSignedValue(int value)
{
    char buffer[32] = {};
    std::snprintf(buffer, sizeof(buffer), "%+d", value);
    return buffer;
}

uint32_t quickReferenceComparisonColor(int actualValue, int baseValue)
{
    if (actualValue > baseValue)
    {
        return GameplayUiSkin::Bonus;
    }

    if (actualValue < baseValue)
    {
        return GameplayUiSkin::Penalty;
    }

    return GameplayUiSkin::Ivory;
}

uint32_t quickReferenceResourceColor(int currentValue, int maximumValue)
{
    if (currentValue <= 0)
    {
        return GameplayUiSkin::Penalty;
    }

    if (maximumValue > 0 && currentValue * 2 < maximumValue)
    {
        return GameplayUiSkin::Low;
    }

    return GameplayUiSkin::Ivory;
}

uint32_t quickReferenceConditionColor(const std::string &conditionText)
{
    const std::string normalizedCondition = toLowerCopy(conditionText);

    if (normalizedCondition == "good" || normalizedCondition == "normal")
    {
        return GameplayUiSkin::Ivory;
    }

    return GameplayUiSkin::Penalty;
}

std::string quickReferenceClassName(const Party &party, const Character &character)
{
    return party.rules().classes.displayName(party, character);
}

size_t quickReferenceSkillCount(const Character &character)
{
    size_t count = 0;

    for (const auto &[skillName, skill] : character.skills)
    {
        if (skill.level > 0 && skill.mastery != SkillMastery::None && skillAvailable(skillName))
        {
            ++count;
        }
    }

    return count;
}

std::string quickReferenceSpellName(const Character &character, const SpellTable *pSpellTable, const Party *pParty)
{
    if (character.quickSpellName.empty())
    {
        return Engine::tr("None");
    }

    const SpellEntry *pSpell = pSpellTable != nullptr ? pSpellTable->findByName(character.quickSpellName, spellKnownBy(character)) : nullptr;
    const std::string ruleName = pSpell != nullptr ? partySpellName(pParty, character, *pSpell) : std::string();

    // A class's or a world's own name for the spell (MAW's, MM9's Fleet Foot) replaces the table's short name.
    if (pSpell != nullptr && ruleName != pSpell->name)
    {
        return Engine::localizeKnown(ruleName);
    }

    if (pSpell != nullptr && !pSpell->shortName.empty())
    {
        return Engine::localize(pSpell->shortName);
    }

    return Engine::localize(character.quickSpellName);
}

uint32_t quickReferencePartyFame(const Party &party)
{
    uint64_t totalExperience = 0;

    for (const Character &character : party.members())
    {
        totalExperience += character.experience;
    }

    return static_cast<uint32_t>(std::min<uint64_t>(
        totalExperience / 1000u,
        std::numeric_limits<uint32_t>::max()));
}

void renderQuickReferenceText(
    GameplayScreenRuntime &context,
    const GameplayResolvedHudLayoutElement &rootRect,
    float x,
    float y,
    float textWidth,
    float textHeight,
    const std::string &text,
    uint32_t colorAbgr,
    UiLayoutManager::TextAlignX alignX = UiLayoutManager::TextAlignX::Left)
{
    GameplayScreenRuntime::HudLayoutElement layout = {};
    layout.fontName = "Arrus";
    layout.textColorAbgr = colorAbgr;
    layout.textAlignX = alignX;
    layout.textAlignY = UiLayoutManager::TextAlignY::Top;
    layout.textScale = 1.0f;

    GameplayScreenRuntime::ResolvedHudLayoutElement textRect = {};
    textRect.x = rootRect.x + x * rootRect.scale;
    textRect.y = rootRect.y + y * rootRect.scale;
    textRect.width = textWidth * rootRect.scale;
    textRect.height = textHeight * rootRect.scale;
    textRect.scale = rootRect.scale;
    context.renderLayoutLabel(layout, textRect, text);
}

SplitCharacterStatValue makeSplitCharacterStatValue(const CharacterSheetValue &value)
{
    SplitCharacterStatValue result = {};
    result.active = true;
    result.baseText = std::to_string(value.base);
    result.actualText = value.infinite ? "INF" : std::to_string(value.actual);

    if (!value.infinite)
    {
        if (value.actual > value.base)
        {
            result.actualColorAbgr = GameplayUiSkin::Bonus;
        }
        else if (value.actual < value.base)
        {
            result.actualColorAbgr = GameplayUiSkin::Penalty;
        }
    }

    return result;
}

SplitCharacterStatValue makeSplitCharacterResourceValue(int currentValue, int maximumValue)
{
    SplitCharacterStatValue result = {};
    result.active = true;
    result.actualText = std::to_string(currentValue);
    result.baseText = std::to_string(maximumValue);

    if (currentValue <= 0)
    {
        result.actualColorAbgr = GameplayUiSkin::Penalty;
    }
    else if (maximumValue > 0 && currentValue * 2 < maximumValue)
    {
        result.actualColorAbgr = GameplayUiSkin::Low;
    }

    return result;
}

bool tryGetSplitCharacterStatValue(
    const std::string &normalizedLayoutId,
    const CharacterSheetSummary &summary,
    SplitCharacterStatValue &value)
{
    if (normalizedLayoutId == "characterstatmightvalue")
    {
        value = makeSplitCharacterStatValue(summary.might);
        return true;
    }

    if (normalizedLayoutId == "characterstatintellectvalue")
    {
        value = makeSplitCharacterStatValue(summary.intellect);
        return true;
    }

    if (normalizedLayoutId == "characterstatpersonalityvalue")
    {
        value = makeSplitCharacterStatValue(summary.personality);
        return true;
    }

    if (normalizedLayoutId == "characterstatendurancevalue")
    {
        value = makeSplitCharacterStatValue(summary.endurance);
        return true;
    }

    if (normalizedLayoutId == "characterstataccuracyvalue")
    {
        value = makeSplitCharacterStatValue(summary.accuracy);
        return true;
    }

    if (normalizedLayoutId == "characterstatspeedvalue")
    {
        value = makeSplitCharacterStatValue(summary.speed);
        return true;
    }

    if (normalizedLayoutId == "characterstatluckvalue")
    {
        value = makeSplitCharacterStatValue(summary.luck);
        return true;
    }

    if (normalizedLayoutId == "characterstathitpointsvalue")
    {
        value = makeSplitCharacterResourceValue(summary.health.current, summary.health.maximum);
        return true;
    }

    if (normalizedLayoutId == "characterstatlevelvalue")
    {
        value = makeSplitCharacterStatValue(summary.level);
        return true;
    }

    if (normalizedLayoutId == "characterstatfireresistancevalue")
    {
        value = makeSplitCharacterStatValue(summary.fireResistance);
        return true;
    }

    if (normalizedLayoutId == "characterstatairresistancevalue")
    {
        value = makeSplitCharacterStatValue(summary.airResistance);
        return true;
    }

    if (normalizedLayoutId == "characterstatwaterresistancevalue")
    {
        value = makeSplitCharacterStatValue(summary.waterResistance);
        return true;
    }

    if (normalizedLayoutId == "characterstatearthresistancevalue")
    {
        value = makeSplitCharacterStatValue(summary.earthResistance);
        return true;
    }

    if (normalizedLayoutId == "characterstatmindresistancevalue")
    {
        value = makeSplitCharacterStatValue(summary.mindResistance);
        return true;
    }

    if (normalizedLayoutId == "characterstatbodyresistancevalue")
    {
        value = makeSplitCharacterStatValue(summary.bodyResistance);
        return true;
    }

    return false;
}

bool shouldRenderCharacterLayoutInAdventurersInn(const std::string &normalizedLayoutId)
{
    return normalizedLayoutId.starts_with("adventurersinn")
        || normalizedLayoutId.starts_with("characterdoll")
        || normalizedLayoutId == "characterroot"
        || normalizedLayoutId == "charactertopbar"
        || normalizedLayoutId == "charactergoldfoodicon"
        || normalizedLayoutId == "charactergoldart"
        || normalizedLayoutId == "characterfoodart"
        || normalizedLayoutId == "charactergoldlabel"
        || normalizedLayoutId == "characterfoodlabel";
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

InventoryGridMetrics computeInventoryGridMetrics(
    float x,
    float y,
    float width,
    float height,
    float scale,
    int columns,
    int rows)
{
    InventoryGridMetrics metrics = {};
    metrics.x = x;
    metrics.y = y;
    metrics.cellWidth = width / static_cast<float>(std::max(1, columns));
    metrics.cellHeight = height / static_cast<float>(std::max(1, rows));
    metrics.scale = scale;
    return metrics;
}

InventoryGridMetrics computeInventoryGridMetrics(
    float x,
    float y,
    float width,
    float height,
    float scale)
{
    return computeInventoryGridMetrics(
        x,
        y,
        width,
        height,
        scale,
        Character::InventoryWidth,
        Character::InventoryHeight);
}

InventoryItemScreenRect computeInventoryItemScreenRect(
    const InventoryGridMetrics &gridMetrics,
    const InventoryItem &item,
    float textureWidth,
    float textureHeight)
{
    const float slotSpanWidth = static_cast<float>(item.width) * gridMetrics.cellWidth;
    const float slotSpanHeight = static_cast<float>(item.height) * gridMetrics.cellHeight;
    const float offsetX = (slotSpanWidth - textureWidth) * 0.5f;
    const float offsetY = (slotSpanHeight - textureHeight) * 0.5f;

    InventoryItemScreenRect rect = {};
    rect.x = std::round(
        gridMetrics.x + static_cast<float>(item.gridX) * gridMetrics.cellWidth + offsetX);
    rect.y = std::round(
        gridMetrics.y + static_cast<float>(item.gridY) * gridMetrics.cellHeight + offsetY);
    rect.width = textureWidth;
    rect.height = textureHeight;
    return rect;
}

uint32_t equippedItemId(const CharacterEquipment &equipment, EquipmentSlot slot)
{
    switch (slot)
    {
        case EquipmentSlot::OffHand:
            return equipment.offHand;
        case EquipmentSlot::MainHand:
            return equipment.mainHand;
        case EquipmentSlot::Bow:
            return equipment.bow;
        case EquipmentSlot::Armor:
            return equipment.armor;
        case EquipmentSlot::Helm:
            return equipment.helm;
        case EquipmentSlot::Belt:
            return equipment.belt;
        case EquipmentSlot::Cloak:
            return equipment.cloak;
        case EquipmentSlot::Gauntlets:
            return equipment.gauntlets;
        case EquipmentSlot::Boots:
            return equipment.boots;
        case EquipmentSlot::Amulet:
            return equipment.amulet;
        case EquipmentSlot::Ring1:
            return equipment.ring1;
        case EquipmentSlot::Ring2:
            return equipment.ring2;
        case EquipmentSlot::Ring3:
            return equipment.ring3;
        case EquipmentSlot::Ring4:
            return equipment.ring4;
        case EquipmentSlot::Ring5:
            return equipment.ring5;
        case EquipmentSlot::Ring6:
            return equipment.ring6;
    }

    return 0;
}

std::optional<EquipmentSlot> characterEquipmentSlotForLayoutId(const std::string &layoutId)
{
    const std::string normalized = toLowerCopy(layoutId);

    if (normalized == "characterdollbowslot")
    {
        return EquipmentSlot::Bow;
    }

    if (normalized == "characterdollrighthandslot")
    {
        return EquipmentSlot::MainHand;
    }

    if (normalized == "characterdolllefthandslot")
    {
        return EquipmentSlot::OffHand;
    }

    if (normalized == "characterdollarmorslot")
    {
        return EquipmentSlot::Armor;
    }

    if (normalized == "characterdollhelmetslot")
    {
        return EquipmentSlot::Helm;
    }

    if (normalized == "characterdollbeltslot")
    {
        return EquipmentSlot::Belt;
    }

    if (normalized == "characterdollcloakslot")
    {
        return EquipmentSlot::Cloak;
    }

    if (normalized == "characterdollbootsslot")
    {
        return EquipmentSlot::Boots;
    }

    if (normalized == "characterdollamuletslot")
    {
        return EquipmentSlot::Amulet;
    }

    if (normalized == "characterdollgauntletsslot")
    {
        return EquipmentSlot::Gauntlets;
    }

    if (normalized == "characterdollring1slot")
    {
        return EquipmentSlot::Ring1;
    }

    if (normalized == "characterdollring2slot")
    {
        return EquipmentSlot::Ring2;
    }

    if (normalized == "characterdollring3slot")
    {
        return EquipmentSlot::Ring3;
    }

    if (normalized == "characterdollring4slot")
    {
        return EquipmentSlot::Ring4;
    }

    if (normalized == "characterdollring5slot")
    {
        return EquipmentSlot::Ring5;
    }

    if (normalized == "characterdollring6slot")
    {
        return EquipmentSlot::Ring6;
    }

    return std::nullopt;
}

void logCharacterEquipmentRender(
    const std::string &renderKey,
    const std::string &parentId,
    const std::string &assetName,
    float x,
    float y,
    float width,
    float height,
    int zIndex,
    float logicalX,
    float logicalY,
    float logicalWidth,
    float logicalHeight)
{
    static_cast<void>(renderKey);
    static_cast<void>(parentId);
    static_cast<void>(assetName);
    static_cast<void>(x);
    static_cast<void>(y);
    static_cast<void>(width);
    static_cast<void>(height);
    static_cast<void>(zIndex);
    static_cast<void>(logicalX);
    static_cast<void>(logicalY);
    static_cast<void>(logicalWidth);
    static_cast<void>(logicalHeight);
}

std::optional<uint32_t> parseCharacterDataIdFromPortraitTextureName(const std::string &portraitTextureName)
{
    const std::string normalized = toLowerCopy(portraitTextureName);

    if (normalized.size() < 4 || !normalized.starts_with("pc"))
    {
        return std::nullopt;
    }

    std::string digits;

    for (size_t index = 2; index < normalized.size(); ++index)
    {
        const unsigned char character = static_cast<unsigned char>(normalized[index]);

        if (!std::isdigit(character))
        {
            break;
        }

        digits.push_back(normalized[index]);
    }

    if (digits.empty())
    {
        return std::nullopt;
    }

    char *pEnd = nullptr;
    const unsigned long parsed = std::strtoul(digits.c_str(), &pEnd, 10);

    if (pEnd == digits.c_str() || *pEnd != '\0')
    {
        return std::nullopt;
    }

    return static_cast<uint32_t>(parsed);
}

const CharacterDollEntry *resolveCharacterDollEntry(
    const CharacterDollTable *pCharacterDollTable,
    const Character *pCharacter)
{
    if (pCharacterDollTable == nullptr || pCharacter == nullptr)
    {
        return nullptr;
    }

    if (pCharacter->characterDataId != 0)
    {
        const CharacterDollEntry *pEntry = pCharacterDollTable->getCharacter(pCharacter->characterDataId);

        if (pEntry != nullptr)
        {
            return pEntry;
        }
    }

    const std::optional<uint32_t> portraitCharacterDataId =
        parseCharacterDataIdFromPortraitTextureName(pCharacter->portraitTextureName);

    if (portraitCharacterDataId)
    {
        const CharacterDollEntry *pEntry = pCharacterDollTable->getCharacter(*portraitCharacterDataId);

        if (pEntry != nullptr)
        {
            return pEntry;
        }
    }

    return pCharacterDollTable->getCharacter(1);
}

std::string skillPageMasteryDisplayName(SkillMastery mastery)
{
    if (mastery == SkillMastery::Grandmaster)
    {
        return Engine::tr("Grand");
    }

    return Engine::localize(masteryDisplayName(mastery), "mastery");
}

// A skill page row's name: the skill and its mastery above Normal.
std::string characterSkillRowLabel(const std::string &skillName, SkillMastery mastery)
{
    std::string label = Engine::localizeKnown(skillName, "skill");

    if (mastery != SkillMastery::None && mastery != SkillMastery::Normal)
    {
        label = Engine::tr("{skill} {mastery}", {{"skill", label}, {"mastery", skillPageMasteryDisplayName(mastery)}});
    }

    return label;
}

// The size of the overview's bag under the point against the full-size grid, or 1 elsewhere.
float bagOverviewFractionAt(GameplayScreenRuntime &context, int width, int height, float x, float y)
{
    const std::optional<GameplayResolvedHudLayoutElement> grid =
        context.resolveHudLayoutElement("CharacterInventoryGrid", width, height, 0, 0);

    // A pouch's tab has the overview's cell size.
    if (const std::optional<ItemPouch> pouch = GameplayHudOverlaySupport::inventoryPouchShown(context))
    {
        const InventoryBagOverview::Slot slot = grid
            ? GameplayHudOverlaySupport::pouchSlot(context, context.characterScreenReadOnly().inventoryPouch, *pouch,
                  *grid)
            : InventoryBagOverview::Slot{};
        return grid && InventoryBagOverview::insideGrid(slot, x, y) ? slot.fraction : 1.0f;
    }

    if (!context.characterScreenReadOnly().open || !GameplayHudOverlaySupport::bagOverviewActive(context))
    {
        return 1.0f;
    }

    for (int index = 0; grid && index < InventoryBagOverview::Bags; ++index)
    {
        const InventoryBagOverview::Slot slot = InventoryBagOverview::slot(*grid, index);

        if (InventoryBagOverview::insideGrid(slot, x, y))
        {
            return slot.fraction;
        }
    }

    return 1.0f;
}

// Under a held item over an overview bag or a pouch's tab, the cells it would take: green when it fits there, gold
// when it swaps with the item it would replace (outlined), red when it cannot go there (also where it would cross the
// divider, or into a pouch that is not its own).
void renderBagOverviewDropPreview(
    GameplayScreenRuntime &context,
    const GameplayResolvedHudLayoutElement &grid,
    const InventoryBagOverview::Slot &slot,
    const Party &party,
    size_t memberIndex,
    uint8_t bag,
    float mouseX,
    float mouseY)
{
    const GameplayUiController::HeldInventoryItemState &held = context.heldInventoryItem();

    if (!held.active || context.itemTable() == nullptr || !InventoryBagOverview::insideGrid(slot, mouseX, mouseY))
    {
        return;
    }

    const ItemDefinition *pDefinition = context.itemTable()->get(held.item.objectDescriptionId);
    const std::optional<GameplayHudTextureHandle> icon = pDefinition != nullptr && !pDefinition->iconName.empty()
        ? context.gameplayUiRuntime().ensureItemIconTextureLoaded(pDefinition->iconName)
        : std::nullopt;
    if (!icon)
    {
        return;
    }

    const float iconScale = grid.scale * slot.fraction * pDefinition->inventoryDrawScale;
    const auto [dropX, dropY] = InventoryBagOverview::dropCell(slot, party, memberIndex, bag, held.item,
        float(icon->width) * iconScale, float(icon->height) * iconScale, mouseX, mouseY, held.grabOffsetX,
        held.grabOffsetY);

    // An item with a pouch goes there from any bag or other pouch it is dropped on: no cells here to show.
    if (const std::optional<ItemPouch> pouch = party.pouchFor(held.item);
        pouch && bag != InventoryBags::pouchBag(*pouch))
    {
        return;
    }

    const InventoryBags::PlacementPreview preview = dropX >= 0 && dropY >= 0 && dropY <= 255
        ? InventoryBags::previewPlaceInBag(party, memberIndex, bag, held.item, uint8_t(dropX), uint8_t(dropY))
        : InventoryBags::PlacementPreview{};
    const uint32_t color = !preview.fits ? 0x664848e0u : preview.replacedItem ? 0x6650c8e8u : 0x6658d058u;
    const std::optional<GameplayHudTextureHandle> fill = context.gameplayUiRuntime().ensureSolidHudTextureLoaded(
        !preview.fits ? "__bag_drop_blocked__" : preview.replacedItem ? "__bag_drop_swap__" : "__bag_drop_free__",
        color);
    const float cellWidth = slot.cellWidth();
    const float cellHeight = slot.cellHeight();
    // The cells, clamped to the rows and columns shown where the item would stick out of them.
    const int left = std::max(0, preview.fits ? int(preview.gridX) : dropX);
    const int top = std::max(0, (preview.fits ? int(preview.gridY) : dropY) - slot.firstRow);
    const int right = std::min(slot.columns,
        (preview.fits ? int(preview.gridX) : dropX) + std::max<int>(1, held.item.width));
    const int bottom = std::min(slot.rows,
        (preview.fits ? int(preview.gridY) : dropY) - slot.firstRow + std::max<int>(1, held.item.height));

    if (fill && right > left && bottom > top)
    {
        context.submitHudTexturedQuad(*fill, slot.x + float(left) * cellWidth, slot.y + float(top) * cellHeight,
            float(right - left) * cellWidth, float(bottom - top) * cellHeight);
    }

    const std::optional<GameplayHudTextureHandle> gold =
        context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__bag_overview_open__", GameplayUiSkin::Gold);

    if (preview.replacedItem && gold)
    {
        const InventoryItem &replaced = *preview.replacedItem;
        const int replacedTop = std::max(0, int(replaced.gridY) - slot.firstRow);
        const int replacedBottom =
            std::min(slot.rows, int(replaced.gridY) - slot.firstRow + std::max<int>(1, replaced.height));
        const float x = slot.x + float(replaced.gridX) * cellWidth;
        const float y = slot.y + float(replacedTop) * cellHeight;
        const float width = float(std::max<int>(1, replaced.width)) * cellWidth;
        const float height = float(std::max(0, replacedBottom - replacedTop)) * cellHeight;
        const float line = std::max(1.0f, std::round(grid.scale));
        context.submitHudTexturedQuad(*gold, x, y, width, line);
        context.submitHudTexturedQuad(*gold, x, y + height - line, width, line);
        context.submitHudTexturedQuad(*gold, x, y, line, height);
        context.submitHudTexturedQuad(*gold, x + width - line, y, line, height);
    }
}

void setSkillRowRaiseCost(CharacterSkillUiRow &row, const std::optional<SkillRaiseCost> &cost)
{
    if (cost)
    {
        row.raiseCost = Engine::tr("{cost} pts", {{"cost", cost->cost}});
        row.raiseCostShared = cost->cost < cost->fullCost;
    }
}

void appendCharacterSkillUiRows(
    const Character &character,
    const SkillRules &skillRules,
    std::vector<CharacterSkillUiRow> &rows,
    std::unordered_set<std::string> &shownSkillNames,
    const std::vector<std::string> &skillNames)
{
    for (const std::string &canonicalName : skillNames)
    {
        const CharacterSkill *pSkill = character.findSkillByCanonicalName(canonicalName);

        if (pSkill == nullptr)
        {
            continue;
        }

        CharacterSkillUiRow row = {};
        row.canonicalName = canonicalName;
        row.label = characterSkillRowLabel(skillRules.skillDisplayName(character, canonicalName), pSkill->mastery);
        row.level = std::to_string(pSkill->level);
        row.levelBonus = character.skillBonus(canonicalName);
        row.upgradeable = skillRules.canRaiseSkill(character, canonicalName);
        row.switchOn = skillRules.skillSwitch(character, canonicalName);
        setSkillRowRaiseCost(row, skillRules.skillRaiseCostDetail(character, canonicalName));
        rows.push_back(std::move(row));
        shownSkillNames.insert(canonicalName);
    }
}

CharacterSkillUiData buildCharacterSkillUiData(
    const Character *pCharacter,
    const SkillRules &skillRules,
    const SpellRules &spellRules)
{
    CharacterSkillUiData data = {};

    if (pCharacter == nullptr)
    {
        return data;
    }

    std::unordered_set<std::string> shownSkillNames;
    appendCharacterSkillUiRows(
        *pCharacter,
        skillRules,
        data.weaponRows,
        shownSkillNames,
        skillSheetGroupSkillNames(SkillSheetGroup::Weapons));
    appendCharacterSkillUiRows(
        *pCharacter,
        skillRules,
        data.magicRows,
        shownSkillNames,
        skillSheetGroupSkillNames(SkillSheetGroup::Magic));
    appendCharacterSkillUiRows(
        *pCharacter,
        skillRules,
        data.armorRows,
        shownSkillNames,
        skillSheetGroupSkillNames(SkillSheetGroup::Armor));
    appendCharacterSkillUiRows(
        *pCharacter,
        skillRules,
        data.miscRows,
        shownSkillNames,
        skillSheetGroupSkillNames(SkillSheetGroup::Misc));
    appendCharacterSkillUiRows(
        *pCharacter,
        skillRules,
        data.techRows,
        shownSkillNames,
        skillSheetGroupSkillNames(SkillSheetGroup::Technology));

    std::vector<CharacterSkillUiRow> extraMiscRows;

    for (const auto &[ignoredSkillName, skill] : pCharacter->skills)
    {
        const std::string &canonicalName = ignoredSkillName;

        // A skill not in this game's content (Implants without Hesper) is kept, unseen.
        if (shownSkillNames.contains(canonicalName) || !skillAvailable(canonicalName))
        {
            continue;
        }

        CharacterSkillUiRow row = {};
        row.canonicalName = canonicalName;
        row.label = characterSkillRowLabel(skillRules.skillDisplayName(*pCharacter, canonicalName), skill.mastery);
        row.level = std::to_string(skill.level);
        row.levelBonus = pCharacter->skillBonus(canonicalName);
        row.upgradeable = skillRules.canRaiseSkill(*pCharacter, canonicalName);
        row.switchOn = skillRules.skillSwitch(*pCharacter, canonicalName);
        setSkillRowRaiseCost(row, skillRules.skillRaiseCostDetail(*pCharacter, canonicalName));
        extraMiscRows.push_back(std::move(row));
    }

    std::sort(
        extraMiscRows.begin(),
        extraMiscRows.end(),
        [](const CharacterSkillUiRow &left, const CharacterSkillUiRow &right)
        {
            return left.label < right.label;
        });

    data.miscRows.insert(data.miscRows.end(), extraMiscRows.begin(), extraMiscRows.end());
    data.rotationOn = spellRules.spellRotation(*pCharacter);
    return data;
}

bool isBodyEquipmentVisualSlot(EquipmentSlot slot)
{
    switch (slot)
    {
        case EquipmentSlot::OffHand:
        case EquipmentSlot::MainHand:
        case EquipmentSlot::Bow:
        case EquipmentSlot::Armor:
        case EquipmentSlot::Helm:
        case EquipmentSlot::Belt:
        case EquipmentSlot::Cloak:
        case EquipmentSlot::Gauntlets:
        case EquipmentSlot::Boots:
            return true;

        case EquipmentSlot::Amulet:
        case EquipmentSlot::Ring1:
        case EquipmentSlot::Ring2:
        case EquipmentSlot::Ring3:
        case EquipmentSlot::Ring4:
        case EquipmentSlot::Ring5:
        case EquipmentSlot::Ring6:
            return false;
    }

    return false;
}

bool isJewelryOverlayEquipmentSlot(EquipmentSlot slot)
{
    switch (slot)
    {
        case EquipmentSlot::Gauntlets:
        case EquipmentSlot::Amulet:
        case EquipmentSlot::Ring1:
        case EquipmentSlot::Ring2:
        case EquipmentSlot::Ring3:
        case EquipmentSlot::Ring4:
        case EquipmentSlot::Ring5:
        case EquipmentSlot::Ring6:
            return true;

        case EquipmentSlot::OffHand:
        case EquipmentSlot::MainHand:
        case EquipmentSlot::Bow:
        case EquipmentSlot::Armor:
        case EquipmentSlot::Helm:
        case EquipmentSlot::Belt:
        case EquipmentSlot::Cloak:
        case EquipmentSlot::Boots:
            return false;
    }

    return false;
}

bool isVisibleInCharacterDollOverlay(EquipmentSlot slot, bool jewelryOverlayOpen)
{
    return jewelryOverlayOpen
        ? isBodyEquipmentVisualSlot(slot) || isJewelryOverlayEquipmentSlot(slot)
        : !isJewelryOverlayEquipmentSlot(slot);
}

bool usesAlternateCloakBeltEquippedVariant(EquipmentSlot slot)
{
    return slot == EquipmentSlot::Cloak || slot == EquipmentSlot::Belt;
}

void setCharacterSkillRegionHeight(
    std::unordered_map<std::string, float> &runtimeHeightOverrides,
    float skillRowHeight,
    const char *pLayoutId,
    size_t rowCount)
{
    runtimeHeightOverrides[toLowerCopy(pLayoutId)] =
        skillRowHeight * static_cast<float>(std::max<size_t>(1, rowCount));
}

std::string formatMonsterDamageText(const MonsterTable::MonsterStatsEntry::DamageProfile &damage)
{
    if (damage.diceRolls <= 0 || damage.diceSides <= 0)
    {
        return "-";
    }

    std::string text = std::to_string(damage.diceRolls) + "D" + std::to_string(damage.diceSides);

    if (damage.bonus > 0)
    {
        text += "+" + std::to_string(damage.bonus);
    }
    else if (damage.bonus < 0)
    {
        text += std::to_string(damage.bonus);
    }

    return text;
}

std::string monsterSpellMasteryAbbreviation(SkillMastery mastery)
{
    switch (mastery)
    {
        case SkillMastery::Grandmaster:
            return Engine::trc("mastery letter", "GM");
        case SkillMastery::Master:
            return Engine::trc("mastery letter", "M");
        case SkillMastery::Expert:
            return Engine::trc("mastery letter", "E");
        case SkillMastery::Normal:
            return Engine::trc("mastery letter", "N");
        case SkillMastery::None:
        default:
            return "";
    }
}

std::string formatMonsterInspectSpellText(
    const std::string &spellName,
    uint32_t skillLevel,
    SkillMastery skillMastery,
    const SpellTable *pSpellTable)
{
    if (spellName.empty() || spellName == "0")
    {
        return "";
    }

    std::string displayName = spellName;

    if (pSpellTable != nullptr)
    {
        const SpellEntry *pSpellEntry = pSpellTable->findByName(spellName);

        if (pSpellEntry != nullptr && !pSpellEntry->shortName.empty())
        {
            displayName = pSpellEntry->shortName;
        }
    }

    displayName = Engine::localize(displayName);
    const std::string mastery = monsterSpellMasteryAbbreviation(skillMastery);

    if (skillLevel == 0 || mastery.empty())
    {
        return displayName;
    }

    return Engine::tr("{spell} {mastery}{level}",
        {{"spell", displayName}, {"mastery", mastery}, {"level", skillLevel}});
}

std::string joinNonEmptyTexts(const std::vector<std::string> &parts)
{
    std::string result;

    for (const std::string &part : parts)
    {
        if (part.empty() || part == "-" || part == "0")
        {
            continue;
        }

        if (!result.empty())
        {
            result += ", ";
        }

        result += part;
    }

    return result.empty() ? "-" : result;
}

std::string actorInspectSpellDisplayName(const std::string &spellName)
{
    const std::string lowerName = toLowerCopy(spellName);

    if (lowerName == "day of protection")
    {
        return Engine::tr("Day of Protection");
    }

    if (lowerName == "hour of power")
    {
        return Engine::tr("Hour of Power");
    }

    if (lowerName == "pain reflection")
    {
        return Engine::tr("Pain Reflection");
    }

    if (lowerName == "hammerhands")
    {
        return Engine::tr("Hammerhands");
    }

    if (lowerName == "haste")
    {
        return Engine::tr("Haste");
    }

    if (lowerName == "shield")
    {
        return Engine::tr("Shield");
    }

    if (lowerName == "stoneskin")
    {
        return Engine::tr("Stoneskin");
    }

    if (lowerName == "bless")
    {
        return Engine::tr("Bless");
    }

    if (lowerName == "fate")
    {
        return Engine::tr("Fate");
    }

    if (lowerName == "heroism")
    {
        return Engine::tr("Heroism");
    }

    return Engine::localize(spellName);
}

} // namespace

std::string resolveItemInspectTypeText(const InventoryItem *pItemState, const ItemDefinition &itemDefinition)
{
    if (pItemState != nullptr && !pItemState->identified && ItemRuntime::requiresIdentification(itemDefinition))
    {
        return Engine::tr("Not identified");
    }

    if (!itemDefinition.unidentifiedName.empty()
        && itemDefinition.unidentifiedName != "0"
        && itemDefinition.unidentifiedName != "N / A")
    {
        return Engine::localize(itemDefinition.unidentifiedName);
    }

    if (!itemDefinition.skillGroup.empty()
        && itemDefinition.skillGroup != "0"
        && itemDefinition.skillGroup != "Misc")
    {
        return Engine::localize(itemDefinition.skillGroup);
    }

    if (!itemDefinition.equipStat.empty()
        && itemDefinition.equipStat != "0"
        && itemDefinition.equipStat != "N / A")
    {
        return Engine::localize(itemDefinition.equipStat);
    }

    return Engine::tr("Misc");
}

namespace
{
std::string formatItemInspectDamageText(const std::string &damageDice, int bonus)
{
    if (damageDice.empty() || damageDice == "0")
    {
        if (bonus <= 0)
        {
            return {};
        }

        return std::to_string(bonus);
    }

    if (bonus <= 0)
    {
        return damageDice;
    }

    return damageDice + "+" + std::to_string(bonus);
}

} // namespace

std::string resolveItemInspectDetailText(
    const InventoryItem *pItemState,
    const ItemDefinition &itemDefinition,
    const std::optional<ItemBaseStats> &rulesetStats,
    const PotionDefinition *pPotion)
{
    const bool isBroken = pItemState != nullptr && pItemState->broken;
    const std::string &equipStat = itemDefinition.equipStat;

    const auto withBroken = [isBroken](const std::string &detail) -> std::string
    {
        if (!isBroken)
        {
            return detail;
        }

        return detail.empty() ? Engine::tr("Broken") : Engine::tr("Broken   {detail}", {{"detail", detail}});
    };

    // The ruleset's own numbers (MAW: by item power) replace the table's dice and armour.
    if (rulesetStats)
    {
        std::string detail;

        if (rulesetStats->maximumDamage > 0)
        {
            const std::string minimum = std::to_string(rulesetStats->minimumDamage);
            const std::string maximum = std::to_string(rulesetStats->maximumDamage);
            detail = equipStat == "Missile"
                ? Engine::tr("Shoot: +{bonus}   Damage: {minimum}-{maximum}",
                    {{"bonus", rulesetStats->attackBonus}, {"minimum", minimum}, {"maximum", maximum}})
                : Engine::tr("Attack: +{bonus}   Damage: {minimum}-{maximum}",
                    {{"bonus", rulesetStats->attackBonus}, {"minimum", minimum}, {"maximum", maximum}});
        }
        else if (rulesetStats->armorClass > 0)
        {
            detail = Engine::tr("Armor: +{armor}", {{"armor", rulesetStats->armorClass}});
        }

        if (!detail.empty() || equipStat != "WeaponW")
        {
            return withBroken(detail);
        }
    }
    int mod1Value = 0;
    int mod2Value = 0;
    const bool hasMod1Int = tryParseInteger(itemDefinition.mod1, mod1Value);
    const bool hasMod2Int = tryParseInteger(itemDefinition.mod2, mod2Value);

    // A potion without power shows the line only where its rules make power or drinks matter (MAW); Standard's shows
    // none, as before (audit STD2-U2).
    const bool potionRulesShowPower = itemDefinition.hasPotionPower && pPotion != nullptr
        && (pPotion->charges > 1 || pPotion->minimumPower > 0);

    if (equipStat == "Bottle" && pItemState != nullptr
        && (pItemState->standardEnchantPower > 0 || potionRulesShowPower))
    {
        // A bottle of several drinks (MAW) shows those left; no charges is a full bottle.
        if (pPotion != nullptr && pPotion->charges > 1)
        {
            const int uses = pItemState->currentCharges > 0 ? int(pItemState->currentCharges) : pPotion->charges;
            return Engine::tr("Power: {power}   Uses: {uses}",
                {{"power", pItemState->standardEnchantPower}, {"uses", uses}});
        }

        return Engine::tr("Power: {power}", {{"power", pItemState->standardEnchantPower}});
    }

    // A reagent with a drop level gets its power line from the rules (MAW's, by that level: ItemRules::inspectLines),
    // so it shows once (OY-250).
    const bool rulesShowReagentPower = pItemState != nullptr && pItemState->rulesetFields.dropLevel > 0;

    // MM6's reagents are herbs (1762-1764).
    const bool isReagent = equipStat == "Reagent" || equipStat == "Herb";

    if (isReagent && hasMod1Int && mod1Value > 0 && !rulesShowReagentPower)
    {
        return Engine::tr("Power: {power}", {{"power", mod1Value}});
    }

    if (equipStat == "Weapon" || equipStat == "Weapon2" || equipStat == "Weapon1or2")
    {
        const int attackBonus = hasMod2Int ? mod2Value : 0;
        const std::string damageText = formatItemInspectDamageText(itemDefinition.mod1, attackBonus);

        if (damageText.empty())
        {
            return withBroken(std::string {});
        }

        return withBroken(
            Engine::tr("Attack: +{bonus}   Damage: {damage}", {{"bonus", attackBonus}, {"damage", damageText}}));
    }

    if (equipStat == "Missile")
    {
        const int shootBonus = hasMod2Int ? mod2Value : 0;
        const std::string damageText = formatItemInspectDamageText(itemDefinition.mod1, shootBonus);

        if (damageText.empty())
        {
            return withBroken(std::string {});
        }

        return withBroken(
            Engine::tr("Shoot: +{bonus}   Damage: {damage}", {{"bonus", shootBonus}, {"damage", damageText}}));
    }

    if (equipStat == "WeaponW")
    {
        const int currentCharges =
            pItemState != nullptr
                ? pItemState->currentCharges
                : (hasMod2Int ? mod2Value : 0);
        const int maxCharges =
            pItemState != nullptr && pItemState->maxCharges > 0
                ? pItemState->maxCharges
                : (hasMod2Int ? mod2Value : currentCharges);

        if (maxCharges > 0)
        {
            return withBroken(
                Engine::tr("Charges: {current}/{maximum}", {{"current", currentCharges}, {"maximum", maxCharges}}));
        }

        return withBroken(std::string {});
    }

    if (equipStat == "Armor"
        || equipStat == "Shield"
        || equipStat == "Helm"
        || equipStat == "Belt"
        || equipStat == "Cloak"
        || equipStat == "Gauntlets"
        || equipStat == "Boots"
        || equipStat == "Ring"
        || equipStat == "Amulet")
    {
        const int armorValue = (hasMod1Int ? mod1Value : 0) + (hasMod2Int ? mod2Value : 0);

        if (armorValue > 0)
        {
            return withBroken(Engine::tr("Armor: +{armor}", {{"armor", armorValue}}));
        }

        return withBroken(std::string {});
    }

    return withBroken(std::string {});
}

namespace
{
std::string formatItemInspectDuration(float remainingSeconds)
{
    int totalMinutes = std::max(0, static_cast<int>(std::floor(remainingSeconds / 60.0f)));
    int years = totalMinutes / (12 * 28 * 24 * 60);
    totalMinutes %= 12 * 28 * 24 * 60;
    int months = totalMinutes / (28 * 24 * 60);
    totalMinutes %= 28 * 24 * 60;
    int days = totalMinutes / (24 * 60);
    totalMinutes %= 24 * 60;
    int hours = totalMinutes / 60;
    int minutes = totalMinutes % 60;

    std::string text = Engine::tr("Duration:");
    bool formatting = false;

    formatting = formatting || years != 0;
    if (formatting)
    {
        text += " " + Engine::tr("{count}:yr", {{"count", years}});
    }

    formatting = formatting || months != 0;
    if (formatting)
    {
        text += " " + Engine::tr("{count}:mo", {{"count", months}});
    }

    formatting = formatting || days != 0;
    if (formatting)
    {
        text += " " + Engine::tr("{count}:dy", {{"count", days}});
    }

    formatting = formatting || hours != 0;
    if (formatting)
    {
        text += " " + Engine::tr("{count}:hr", {{"count", hours}});
    }

    formatting = formatting || minutes != 0;
    if (formatting)
    {
        text += " " + Engine::tr("{count}:mn", {{"count", minutes}});
    }

    return text;
}

float resolvedLayoutFontScale(const GameplayScreenRuntime::HudLayoutElement &layout, float scale)
{
    float fontScale = scale * std::max(0.1f, layout.textScale);

    if (fontScale >= 1.0f)
    {
        fontScale = snappedHudFontScale(fontScale);
    }
    else
    {
        fontScale = std::max(0.5f, fontScale);
    }

    return fontScale;
}

void setupHudProjection(int width, int height)
{
    float projectionMatrix[16] = {};
    bx::mtxOrtho(
        projectionMatrix,
        0.0f,
        static_cast<float>(width),
        static_cast<float>(height),
        0.0f,
        0.0f,
        1000.0f,
        0.0f,
        bgfx::getCaps()->homogeneousDepth);
    bgfx::setViewRect(HudViewId, 0, 0, static_cast<uint16_t>(width), static_cast<uint16_t>(height));
    bgfx::setViewTransform(HudViewId, nullptr, projectionMatrix);
    bgfx::touch(HudViewId);
}

void renderRestHourglass(GameplayScreenRuntime &context,
    const GameplayScreenRuntime::HudLayoutElement &layout, const GameplayResolvedHudLayoutElement &rect,
    float elapsedSeconds)
{
    namespace Atlas = RestHourglassAtlas;
    GameplayUiRuntime &ui = context.gameplayUiRuntime();
    const std::optional<GameplayHudTextureHandle> sand = ui.ensureHudTextureLoaded(layout.primaryAsset);
    const std::optional<GameplayHudTextureHandle> frame = ui.ensureHudTextureLoaded(layout.tertiaryAsset);
    if (!sand || !frame)
    {
        return;
    }
    const RestHourglassFrame pose = restHourglassFrame(elapsedSeconds);
    const int column = pose.sandFrame % Atlas::columns;
    const int row = pose.sandFrame / Atlas::columns;
    const float u0 = float(column * Atlas::cellWidth + Atlas::padding) / float(Atlas::atlasWidth);
    const float v0 = float(row * Atlas::cellHeight + Atlas::padding) / float(Atlas::atlasHeight);
    const float u1 = u0 + float(Atlas::cropWidth) / float(Atlas::atlasWidth);
    const float v1 = v0 + float(Atlas::cropHeight) / float(Atlas::atlasHeight);
    // The centred sand crop and the full frame rotate around exactly the same pivot.
    const float sx = rect.width / float(Atlas::canvasWidth);
    const float sy = rect.height / float(Atlas::canvasHeight);
    ui.submitHudTexturedQuad(sand->textureHandle,
        rect.x + float(Atlas::cropX) * sx, rect.y + float(Atlas::cropY) * sy,
        float(Atlas::cropWidth) * sx, float(Atlas::cropHeight) * sy,
        u0, v0, u1, v1, TextureFilterProfile::Ui, pose.sandRotationRadians);
    ui.submitHudTexturedQuad(frame->textureHandle, rect.x, rect.y, rect.width, rect.height,
        0, 0, 1, 1, TextureFilterProfile::UiIllustration, pose.frameRotationRadians);
}

} // namespace

void GameplayPartyOverlayRenderer::renderRestOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::RestScreenState &restScreen = context.restScreenState();

    if (!restScreen.active || width <= 0 || height <= 0)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("RestRoot");

    if (pRootLayout == nullptr)
    {
        return;
    }

    setupHudProjection(width, height);
    context.renderViewportSidePanels(width, height, "obsidian_reading_surface");

    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float mouseX = pointerInput.mouseX;
    const float mouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;
    const float gameMinutes = context.worldRuntime() != nullptr ? context.worldRuntime()->gameMinutes() : 0.0f;
    const RestDateText dateText = formatRestDateText(gameMinutes);
    const std::string timeText = formatGameplayClock(gameMinutes);
    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("Rest");

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr || !pLayout->visible || toLowerCopy(pLayout->id) == "restroot")
        {
            continue;
        }

        if (pLayout->id == "RestHourglassAnimation" || pLayout->id == "RestDateDivider")
        {
            const std::optional<GameplayResolvedHudLayoutElement> rect =
                context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
            if (rect && pLayout->id == "RestHourglassAnimation")
            {
                renderRestHourglass(context, *pLayout, *rect, restScreen.hourglassElapsedSeconds);
            }
            else if (rect)
            {
                const std::optional<GameplayHudTextureHandle> line = context.gameplayUiRuntime()
                    .ensureSolidHudTextureLoaded("__obsidian_rest_date_divider", 0x5459849au);
                if (line)
                {
                    context.submitHudTexturedQuad(*line, rect->x, rect->y, rect->width, rect->height);
                }
            }
            continue;
        }

        if (pLayout->id == "RestBackground" || pLayout->id.ends_with("Block"))
        {
            const std::optional<GameplayResolvedHudLayoutElement> rect =
                context.resolveHudLayoutElement(layoutId, width, height, 0, 0);
            if (rect)
            {
                GameplayUiSkin::renderSurface(context, *rect);
                if (pLayout->id != "RestBackground")
                {
                    const float line = rect->scale;
                    const std::array<uint32_t, 3> colours = {{0xff131913u, 0xff697f88u, 0xff28342du}};
                    for (size_t i = 0; i < colours.size(); ++i)
                    {
                        const std::optional<GameplayHudTextureHandle> border = context.gameplayUiRuntime()
                            .ensureSolidHudTextureLoaded("__obsidian_rest_border_" + std::to_string(i), colours[i]);
                        if (!border)
                        {
                            continue;
                        }
                        const float inset = float(i) * line;
                        const float x = rect->x + inset;
                        const float y = rect->y + inset;
                        const float w = rect->width - 2 * inset;
                        const float h = rect->height - 2 * inset;
                        context.submitHudTexturedQuad(*border, x, y, w, line);
                        context.submitHudTexturedQuad(*border, x, y + h - line, w, line);
                        context.submitHudTexturedQuad(*border, x, y, line, h);
                        context.submitHudTexturedQuad(*border, x + w - line, y, line, h);
                    }
                }
            }
            continue;
        }

        std::string textureName = pLayout->primaryAsset;

        if (pLayout->id == "RestSkyAnimation")
        {
            textureName = formatRestSkyTextureName(gameMinutes);
        }

        if (!textureName.empty())
        {
            if (pLayout->interactive)
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> interactiveResolved =
                    context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
                const std::string *pAssetName =
                    interactiveResolved
                        ? context.resolveInteractiveAssetName(
                            *pLayout,
                            *interactiveResolved,
                            mouseX,
                            mouseY,
                            isLeftMousePressed)
                        : nullptr;

                if (pAssetName != nullptr)
                {
                    textureName = *pAssetName;
                }
            }

            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);

            if (texture)
            {
                const float fallbackWidth = pLayout->width > 0.0f
                    ? pLayout->width
                    : static_cast<float>(texture->width);
                const float fallbackHeight = pLayout->height > 0.0f
                    ? pLayout->height
                    : static_cast<float>(texture->height);
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                    context.resolveHudLayoutElement(layoutId, width, height, fallbackWidth, fallbackHeight);

                if (resolved)
                {
                    context.submitHudTexturedQuad(
                        *texture,
                        resolved->x,
                        resolved->y,
                        resolved->width,
                        resolved->height);
                }
            }
        }

        if (!pLayout->labelText.empty())
        {
            std::string label = pLayout->labelText;
            label = replaceAllText(label, "{time}", timeText);
            // Day 1 is a Monday, as on the save and load screens.
            label = replaceAllText(label, "{weekday}", weekdayName(dateText.weekday + 1));
            label = replaceAllText(label, "{day_num}", std::to_string(dateText.day));
            label = replaceAllText(label, "{month_num}", std::to_string(dateText.month));
            label = replaceAllText(label, "{year_num}", std::to_string(dateText.year));
            label = replaceAllText(label, "{rest_food_cost}", std::to_string(context.restFoodRequired()));

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);

            if (resolved)
            {
                context.renderLayoutLabel(*pLayout, *resolved, label);
            }
        }
    }
}

void GameplayPartyOverlayRenderer::renderMenuOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::MenuScreenState &menuScreen = context.menuScreenState();

    if (!menuScreen.active || width <= 0 || height <= 0)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("MenuRoot");

    if (pRootLayout == nullptr)
    {
        return;
    }

    setupHudProjection(width, height);
    context.renderViewportSidePanels(width, height, "obsidian_reading_surface");

    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float mouseX = pointerInput.mouseX;
    const float mouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;
    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("Menu");

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr || !pLayout->visible || toLowerCopy(pLayout->id) == "menuroot")
        {
            continue;
        }

        if (!pLayout->primaryAsset.empty())
        {
            std::string textureName = pLayout->primaryAsset;

            if (pLayout->interactive)
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> interactiveResolved =
                    context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
                const std::string *pAssetName =
                    interactiveResolved
                        ? context.resolveInteractiveAssetName(
                            *pLayout,
                            *interactiveResolved,
                            mouseX,
                            mouseY,
                            isLeftMousePressed)
                        : nullptr;

                if (pAssetName != nullptr)
                {
                    textureName = *pAssetName;
                }
            }

            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);

            if (texture)
            {
                const float fallbackWidth = pLayout->width > 0.0f
                    ? pLayout->width
                    : static_cast<float>(texture->width);
                const float fallbackHeight = pLayout->height > 0.0f
                    ? pLayout->height
                    : static_cast<float>(texture->height);
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                    context.resolveHudLayoutElement(layoutId, width, height, fallbackWidth, fallbackHeight);

                if (resolved)
                {
                    context.submitHudTexturedQuad(
                        *texture,
                        resolved->x,
                        resolved->y,
                        resolved->width,
                        resolved->height);
                }
            }
        }

        if (pLayout->id == "MenuBottomBarText")
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);

            if (resolved)
            {
                GameplayScreenRuntime::HudLayoutElement layout = *pLayout;

                if (menuScreen.bottomBarTextUseWhite)
                {
                    layout.textColorAbgr = 0xffffffffu;
                }

                context.renderLayoutLabel(layout, *resolved, menuScreen.bottomBarText);
            }
        }
    }
}

void GameplayPartyOverlayRenderer::renderQuickReferenceOverlay(GameplayScreenRuntime &context, int width, int height)
{
    if (!context.quickReferenceScreenStateReadOnly().active || width <= 0 || height <= 0)
    {
        return;
    }

    if (context.quickReferenceScreenStateReadOnly().page == GameplayUiController::QuickReferencePage::Statistics)
    {
        GameplayStatisticsScreen::render(context, width, height);
        return;
    }

    const Party *pParty = context.partyReadOnly();

    if (pParty == nullptr)
    {
        return;
    }

    context.prepareHudView(width, height);
    context.renderViewportSidePanels(width, height, "obsidian_reading_surface");

    const PointerRenderInput pointer = pointerRenderInput(context);
    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("QuickReference");

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr || !pLayout->visible)
        {
            continue;
        }

        std::string textureName = pLayout->primaryAsset;

        if (!textureName.empty())
        {
            if (pLayout->interactive)
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> interactiveResolved =
                    context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
                const std::string *pAssetName =
                    interactiveResolved
                        ? context.resolveInteractiveAssetName(
                            *pLayout,
                            *interactiveResolved,
                            pointer.mouseX,
                            pointer.mouseY,
                            pointer.isLeftMousePressed)
                        : nullptr;

                if (pAssetName != nullptr)
                {
                    textureName = *pAssetName;
                }
            }

            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);

            if (texture)
            {
                const float fallbackWidth = pLayout->width > 0.0f
                    ? pLayout->width
                    : static_cast<float>(texture->width);
                const float fallbackHeight = pLayout->height > 0.0f
                    ? pLayout->height
                    : static_cast<float>(texture->height);
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                    context.resolveHudLayoutElement(layoutId, width, height, fallbackWidth, fallbackHeight);

                if (resolved)
                {
                    context.submitHudTexturedQuad(
                        *texture,
                        resolved->x,
                        resolved->y,
                        resolved->width,
                        resolved->height);
                }
            }
        }

        if (!pLayout->labelText.empty() && pLayout->labelText.find('{') == std::string::npos)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);

            if (resolved)
            {
                context.renderLayoutLabel(*pLayout, *resolved, pLayout->labelText);
            }
        }
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("QuickReferenceRoot");
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> rootRect =
        pRootLayout != nullptr
            ? context.resolveHudLayoutElement(
                "QuickReferenceRoot",
                width,
                height,
                pRootLayout->width,
                pRootLayout->height)
            : std::nullopt;

    if (!rootRect)
    {
        return;
    }

    const std::optional<GameplayScreenRuntime::HudFontHandle> font = context.findHudFont("Arrus");
    const float textHeight = static_cast<float>(font ? font->fontHeight + 1 : 13);
    const uint32_t defaultColor = GameplayUiSkin::Ivory;
    const uint32_t headerColor = GameplayUiSkin::Gold;
    const uint32_t bonusColor = GameplayUiSkin::Bonus;
    const uint32_t negativeColor = GameplayUiSkin::Penalty;
    const size_t visibleMemberCount = std::min<size_t>(pParty->members().size(), 5);

    const auto renderMemberRow =
        [&context, width, height](size_t memberIndex, size_t rowIndex, const std::string &text, uint32_t color)
        {
            const std::array<const char *, 14> rows = {"Name", "Level", "Class", "Hp", "Sp", "Ac", "Attack",
                "MeleeDamage", "Shoot", "RangedDamage", "Skills", "Points", "Condition", "QuickSpell"};
            const std::optional<GameplayResolvedHudLayoutElement> column = context.resolveHudLayoutElement(
                "QuickReferenceMemberColumn" + std::to_string(memberIndex + 1), width, height, 0, 0);
            const std::optional<GameplayResolvedHudLayoutElement> row = context.resolveHudLayoutElement(
                std::string("QuickReference") + rows[rowIndex] + "Label", width, height, 0, 0);
            if (!column || !row)
            {
                return;
            }
            UiLayoutManager::LayoutElement label;
            label.fontName = "Arrus";
            label.textColorAbgr = color;
            label.textAlignX = UiLayoutManager::TextAlignX::Center;
            label.textAlignY = UiLayoutManager::TextAlignY::Top;
            const float naturalWidth = context.measureHudTextWidth(label.fontName, text);
            // A text fitted exactly loses its last letter to rounding when it is clamped: keep a margin, and stay
            // clear of a bitmap font's snap up to a whole scale.
            // A long class name ("Elder Priest of the Light") or a named class bar ("Runic Power 35") shrinks further
            // rather than lose its end.
            const float minimumScale = rowIndex == 2 || rowIndex == 4 ? 0.4f : 14.0f / 19.0f;
            label.textScale = std::clamp((column->width / column->scale - 10) / std::max(1.0f, naturalWidth),
                minimumScale, 1.0f);
            const float fontScale = row->scale * label.textScale;

            if (label.textScale < 1.0f && fontScale >= 1.0f && std::round(fontScale) > fontScale
                && std::round(fontScale) - fontScale <= 0.1f)
            {
                label.textScale = (std::round(fontScale) - 0.11f) / row->scale;
            }
            context.renderLayoutLabel(label, {column->x + 4 * row->scale, row->y,
                column->width - 8 * row->scale, row->height, row->scale}, text);
        };

    for (size_t memberIndex = 0; memberIndex < visibleMemberCount; ++memberIndex)
    {
        const Character &character = pParty->members()[memberIndex];
        const CharacterSheetSummary summary = GameMechanics::buildCharacterSheetSummary(
            character,
            context.itemTable(),
            context.standardItemEnchantTable(),
            context.specialItemEnchantTable(),
            characterAttackTuningFromSettings(context.settingsSnapshot()),
            gameRulesFor(pParty).experience);
        const std::string rangedAttack =
            summary.combat.shoot ? formatQuickReferenceSignedValue(*summary.combat.shoot) : "+0";
        const std::string rangedDamage =
            summary.combat.rangedDamageText.empty() || summary.combat.rangedDamageText == Engine::tr("N/A")
                ? "0-0"
                : summary.combat.rangedDamageText;

        renderMemberRow(memberIndex, 0, character.name, headerColor);
        renderMemberRow(
            memberIndex,
            1,
            std::to_string(summary.level.actual),
            quickReferenceComparisonColor(summary.level.actual, summary.level.base));
        renderMemberRow(memberIndex, 2, quickReferenceClassName(*pParty, character), defaultColor);
        renderMemberRow(
            memberIndex,
            3,
            std::to_string(summary.health.current),
            quickReferenceResourceColor(summary.health.current, summary.health.maximum));
        // A class whose bar replaces spell points (ClassResources.h): the bar on the SP row, named, in its colour.
        if (const ClassResourceDefinition *pClassBar = classResourceOf(character))
        {
            const uint32_t rgb = pClassBar->colors[0];
            renderMemberRow(memberIndex, 4, Engine::tr("{bar} {points}", {{"bar", Engine::localize(pClassBar->name)},
                {"points", int(character.classResource)}}),
                0xff000000u | (rgb & 0xffu) << 16 | (rgb & 0xff00u) | (rgb >> 16 & 0xffu));
        }
        else
        {
            renderMemberRow(
                memberIndex,
                4,
                std::to_string(summary.spellPoints.current),
                quickReferenceResourceColor(summary.spellPoints.current, summary.spellPoints.maximum));
        }
        renderMemberRow(
            memberIndex,
            5,
            std::to_string(summary.armorClass.actual),
            quickReferenceComparisonColor(summary.armorClass.actual, summary.armorClass.base));
        renderMemberRow(memberIndex, 6, formatQuickReferenceSignedValue(summary.combat.attack), defaultColor);
        renderMemberRow(memberIndex, 7, summary.combat.meleeDamageText, defaultColor);
        renderMemberRow(memberIndex, 8, rangedAttack, defaultColor);
        renderMemberRow(memberIndex, 9, rangedDamage, defaultColor);
        renderMemberRow(memberIndex, 10, std::to_string(quickReferenceSkillCount(character)), defaultColor);
        renderMemberRow(
            memberIndex,
            11,
            std::to_string(character.skillPoints),
            character.skillPoints > 0 ? bonusColor : defaultColor);
        renderMemberRow(
            memberIndex,
            12,
            Engine::localizeKnown(summary.conditionText),
            quickReferenceConditionColor(summary.conditionText));
        renderMemberRow(
            memberIndex,
            13,
            quickReferenceSpellName(character, context.spellTable(), pParty),
            defaultColor);
    }

    GameplayBattleOrders::renderQuickReferenceOrders(context, width, height);

    const IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
    const EventRuntimeState *pEventRuntimeState =
        pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;
    const int reputation =
        pWorldRuntime != nullptr
            ? effectivePartyReputation(pWorldRuntime->currentLocationReputation(), pEventRuntimeState)
            : 0;
    const uint32_t reputationColor =
        reputation < 0 ? bonusColor : (reputation > 5 ? negativeColor : defaultColor);

    for (bool isFame : {false, true})
    {
        const std::string id = isFame ? "QuickReferenceFame" : "QuickReferenceReputation";
        const UiLayoutManager::LayoutElement *pLabel = context.findHudLayoutElement(id);
        const std::optional<GameplayResolvedHudLayoutElement> rect =
            context.resolveHudLayoutElement(id, width, height, 0, 0);
        if (pLabel != nullptr && rect)
        {
            UiLayoutManager::LayoutElement label = *pLabel;
            label.textColorAbgr = isFame ? defaultColor : reputationColor;
            context.renderLayoutLabel(label, *rect, isFame
                ? Engine::tr("Fame: {fame}", {{"fame", quickReferencePartyFame(*pParty)}})
                : Engine::tr("Reputation: {reputation}", {{"reputation", reputationLabel(reputation)}}));
        }
    }
}

void GameplayPartyOverlayRenderer::renderControlsOverlay(GameplayScreenRuntime &context, int width, int height)
{
    if (!context.controlsScreenState().active || width <= 0 || height <= 0)
    {
        return;
    }

    static const std::array<const char *, 10> VolumeIndicatorAssetNames = {
        "convol10",
        "convol20",
        "convol30",
        "convol40",
        "convol50",
        "convol60",
        "convol70",
        "convol80",
        "convol90",
        "convol00"
    };

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("ControlsRoot");

    if (pRootLayout == nullptr)
    {
        return;
    }

    setupHudProjection(width, height);
    context.renderViewportSidePanels(width, height, "obsidian_reading_surface");

    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float mouseX = pointerInput.mouseX;
    const float mouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;
    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("Controls");
    const GameSettings &settings = context.settingsSnapshot();
    const auto isStateButtonLayoutId =
        [](const std::string &layoutId) -> bool
        {
            return layoutId == "ControlsTurnRate16Button"
                || layoutId == "ControlsTurnRate32Button"
                || layoutId == "ControlsTurnRateSmoothButton"
                || layoutId == "ControlsWalkSoundButton"
                || layoutId == "ControlsShowHitsButton"
                || layoutId == "ControlsAlwaysRunButton"
                || layoutId == "ControlsFlipOnExitButton";
        };

    const auto resolveLayout =
        [&context, width, height](const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            return context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
        };

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr
            || !pLayout->visible
            || toLowerCopy(pLayout->id) == "controlsroot"
            || isStateButtonLayoutId(layoutId))
        {
            continue;
        }

        if (pLayout->primaryAsset.empty())
        {
            continue;
        }

        std::string textureName = pLayout->primaryAsset;

        if (pLayout->interactive)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> interactiveResolved =
                context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
            const std::string *pAssetName =
                interactiveResolved
                    ? context.resolveInteractiveAssetName(
                        *pLayout,
                        *interactiveResolved,
                        mouseX,
                        mouseY,
                        isLeftMousePressed)
                    : nullptr;

            if (pAssetName != nullptr)
            {
                textureName = *pAssetName;
            }
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture = context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);

        if (!texture)
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
            context.resolveHudLayoutElement(
                layoutId,
                width,
                height,
                static_cast<float>(texture->width),
                static_cast<float>(texture->height));

        if (resolved)
        {
            context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
        }
    }

    const auto drawStateButton =
        [&context, &resolveLayout, mouseX, mouseY, isLeftMousePressed](
            const char *pButtonLayoutId,
            GameplayControlsRenderButton button,
            const char *pUpAsset,
            const char *pDownAsset,
            bool active)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> hitRect = resolveLayout(pButtonLayoutId);

            if (!hitRect)
            {
                return;
            }

            const bool hovered = context.isPointerInsideResolvedElement(*hitRect, mouseX, mouseY);
            const bool pressed =
                hovered
                && isLeftMousePressed
                && context.isControlsRenderButtonPressed(button);
            const char *pAssetName = (active && !pressed) ? pUpAsset : pDownAsset;
            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                context.gameplayUiRuntime().ensureHudTextureLoaded(pAssetName);

            if (!texture)
            {
                return;
            }

            context.submitHudTexturedQuad(
                *texture,
                hitRect->x,
                hitRect->y,
                hitRect->width,
                hitRect->height);
        };

    drawStateButton(
        "ControlsTurnRate16Button",
        GameplayControlsRenderButton::TurnRate16,
        "bt_16xU",
        "bt_16xD",
        settings.turnRate == TurnRateMode::X16);
    drawStateButton(
        "ControlsTurnRate32Button",
        GameplayControlsRenderButton::TurnRate32,
        "bt_32xU",
        "bt_32xD",
        settings.turnRate == TurnRateMode::X32);
    drawStateButton(
        "ControlsTurnRateSmoothButton",
        GameplayControlsRenderButton::TurnRateSmooth,
        "bt_smooU",
        "bt_smooD",
        settings.turnRate == TurnRateMode::Smooth);
    drawStateButton(
        "ControlsWalkSoundButton",
        GameplayControlsRenderButton::WalkSound,
        "bt_wksdU",
        "bt_wksdD",
        settings.walksound);
    drawStateButton(
        "ControlsShowHitsButton",
        GameplayControlsRenderButton::ShowHits,
        "bt_hitsU",
        "bt_hitsD",
        settings.showHits);
    drawStateButton(
        "ControlsAlwaysRunButton",
        GameplayControlsRenderButton::AlwaysRun,
        "bt_runU",
        "bt_runD",
        settings.alwaysRun);
    drawStateButton(
        "ControlsFlipOnExitButton",
        GameplayControlsRenderButton::FlipOnExit,
        "bt_flipU",
        "bt_flipD",
        settings.flipOnExit);

    const auto drawVolumeMarker =
        [&context, &resolveLayout](const char *pTrackLayoutId, int level)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> trackRect = resolveLayout(pTrackLayoutId);

            if (!trackRect)
            {
                return;
            }

            const int clampedLevel = std::clamp(level, 0, 9);
            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                context.gameplayUiRuntime().ensureHudTextureLoaded(VolumeIndicatorAssetNames[clampedLevel]);

            if (!texture)
            {
                return;
            }

            const float logicalKnobHeight = 18.0f;
            const float knobScale = logicalKnobHeight > 0.0f ? trackRect->height / logicalKnobHeight : 1.0f;
            const float drawWidth = static_cast<float>(texture->width) * knobScale;
            const float drawHeight = static_cast<float>(texture->height) * knobScale;
            const float t = static_cast<float>(clampedLevel) / 9.0f;
            const float drawX = std::round(trackRect->x + (trackRect->width - drawWidth) * t);
            const float drawY = std::round(trackRect->y + (trackRect->height - drawHeight) * 0.5f);
            context.submitHudTexturedQuad(
                *texture,
                drawX,
                drawY,
                drawWidth,
                drawHeight);
        };

    drawVolumeMarker("ControlsSoundKnobLane", settings.soundVolume);
    drawVolumeMarker("ControlsMusicKnobLane", settings.musicVolume);
    drawVolumeMarker("ControlsVoiceKnobLane", settings.voiceVolume);
}

void GameplayPartyOverlayRenderer::renderKeyboardOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::KeyboardScreenState &keyboardScreen = context.keyboardScreenState();

    if (!keyboardScreen.active || width <= 0 || height <= 0)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("KeyboardRoot");

    if (pRootLayout == nullptr)
    {
        return;
    }

    setupHudProjection(width, height);
    context.renderViewportSidePanels(width, height, "obsidian_reading_surface");

    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float mouseX = pointerInput.mouseX;
    const float mouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;
    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("Keyboard");

    const auto resolveLayout =
        [&context, width, height](const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            return context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
        };

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr
            || !pLayout->visible
            || toLowerCopy(pLayout->id) == "keyboardroot"
            || pLayout->primaryAsset.empty())
        {
            continue;
        }

        std::string textureName = pLayout->primaryAsset;

        if (pLayout->interactive)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> interactiveResolved =
                context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
            const std::string *pAssetName =
                interactiveResolved
                    ? context.resolveInteractiveAssetName(
                        *pLayout,
                        *interactiveResolved,
                        mouseX,
                        mouseY,
                        isLeftMousePressed)
                    : nullptr;

            if (pAssetName != nullptr)
            {
                textureName = *pAssetName;
            }
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);

        if (!texture)
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
            context.resolveHudLayoutElement(
                layoutId,
                width,
                height,
                static_cast<float>(texture->width),
                static_cast<float>(texture->height));

        if (resolved)
        {
            context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
        }
    }

    const std::optional<KeyboardScreenLayout> keyboardLayout = resolveKeyboardScreenLayout(context, width, height);

    if (!keyboardLayout)
    {
        return;
    }

    const std::optional<GameplayScreenRuntime::HudFontHandle> font = context.findHudFont("Create");

    if (!font)
    {
        return;
    }

    const float rootScale = keyboardLayout->rootScale;
    const float fontScale = 1.0f * rootScale;
    const float lineHeight = static_cast<float>(font->fontHeight) * fontScale;
    const GameSettings &settings = context.settingsSnapshot();

    for (const KeyboardBindingDefinition &definition : keyboardBindingDefinitions())
    {
        if (definition.page != keyboardScreen.page)
        {
            continue;
        }

        const float labelX = keyboardLayout->labelColumnX(definition.column);
        const float valueX = keyboardLayout->valueColumnX(definition.column);
        const float rowY = keyboardLayout->rowY(definition.row);
        const bool highlighted =
            keyboardScreen.waitingForBinding
            && keyboardScreen.pendingAction == definition.action;

        const uint32_t labelColor = definition.implemented ? 0xffffffffu : 0xffc8c8c8u;
        const uint32_t valueColor = highlighted ? 0xff9bffffu : 0xffffffffu;
        const float textY = rowY
            + keyboardLayout->textPaddingY
            + std::max(0.0f, (keyboardLayout->rowHeight - lineHeight) * 0.15f);

        renderHudLines(
            context,
            *font,
            labelColor,
            std::vector<std::string>{Engine::tr(definition.label)},
            labelX + keyboardLayout->textPaddingX,
            textY,
            fontScale);
        renderHudLines(
            context,
            *font,
            valueColor,
            std::vector<std::string>{
                highlighted
                    ? Engine::tr("Press Input")
                    : inputBindingDisplayName(settings.keyboard.binding(definition.action))
            },
            valueX + keyboardLayout->textPaddingX,
            textY,
            fontScale);
    }

}

void GameplayPartyOverlayRenderer::renderVideoOptionsOverlay(GameplayScreenRuntime &context, int width, int height)
{
    if (!context.videoOptionsScreenState().active || width <= 0 || height <= 0)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("VideoOptionsRoot");

    if (pRootLayout == nullptr)
    {
        return;
    }

    setupHudProjection(width, height);
    context.renderViewportSidePanels(width, height, "obsidian_reading_surface");

    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float mouseX = pointerInput.mouseX;
    const float mouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;
    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("VideoOptions");
    const GameSettings &settings = context.settingsSnapshot();

    const auto isStateButtonLayoutId =
        [](const std::string &layoutId) -> bool
        {
            return layoutId == "VideoOptionsBloodSplatsButton"
                || layoutId == "VideoOptionsColoredLightsButton"
                || layoutId == "VideoOptionsTintingButton";
        };

    const auto resolveLayout =
        [&context, width, height](const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            return context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
        };

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr
            || !pLayout->visible
            || toLowerCopy(pLayout->id) == "videooptionsroot"
            || isStateButtonLayoutId(layoutId))
        {
            continue;
        }

        if (pLayout->primaryAsset.empty())
        {
            continue;
        }

        std::string textureName = pLayout->primaryAsset;

        if (pLayout->interactive)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> interactiveResolved =
                context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
            const std::string *pAssetName =
                interactiveResolved
                    ? context.resolveInteractiveAssetName(
                        *pLayout,
                        *interactiveResolved,
                        mouseX,
                        mouseY,
                        isLeftMousePressed)
                    : nullptr;

            if (pAssetName != nullptr)
            {
                textureName = *pAssetName;
            }
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);

        if (!texture)
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
            context.resolveHudLayoutElement(
                layoutId,
                width,
                height,
                static_cast<float>(texture->width),
                static_cast<float>(texture->height));

        if (resolved)
        {
            context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
        }
    }

    const auto drawStateButton =
        [&context, &resolveLayout, mouseX, mouseY, isLeftMousePressed](
            const char *pButtonLayoutId,
            GameplayVideoOptionsRenderButton button,
            bool active)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> hitRect = resolveLayout(pButtonLayoutId);

            if (!hitRect)
            {
                return;
            }

            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pButtonLayoutId);

            if (pLayout == nullptr || pLayout->primaryAsset.empty())
            {
                return;
            }

            const bool hovered = context.isPointerInsideResolvedElement(*hitRect, mouseX, mouseY);
            const bool pressed =
                hovered
                && isLeftMousePressed
                && context.isVideoOptionsRenderButtonPressed(button);
            const std::string *pAssetName =
                active || pLayout->pressedAsset.empty() ? &pLayout->primaryAsset : &pLayout->pressedAsset;

            if (pressed && !pLayout->pressedAsset.empty())
            {
                pAssetName = &pLayout->pressedAsset;
            }

            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                context.gameplayUiRuntime().ensureHudTextureLoaded(*pAssetName);

            if (!texture)
            {
                return;
            }

            context.submitHudTexturedQuad(
                *texture,
                hitRect->x,
                hitRect->y,
                hitRect->width,
                hitRect->height);
        };

    drawStateButton(
        "VideoOptionsBloodSplatsButton",
        GameplayVideoOptionsRenderButton::BloodSplats,
        settings.bloodSplats);
    drawStateButton(
        "VideoOptionsColoredLightsButton",
        GameplayVideoOptionsRenderButton::ColoredLights,
        settings.coloredLights);
    drawStateButton(
        "VideoOptionsTintingButton",
        GameplayVideoOptionsRenderButton::Tinting,
        settings.tinting);

    const auto drawSolid = [&context](const char *pName, uint32_t color, float x, float y, float w, float h)
    {
        const std::optional<GameplayHudTextureHandle> texture =
            context.gameplayUiRuntime().ensureSolidHudTextureLoaded(pName, color);
        if (texture)
        {
            context.submitHudTexturedQuad(*texture, x, y, w, h);
        }
    };
    const auto drawLabel = [&context, &resolveLayout](const char *pId, const std::string &text)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pId);
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> rect = resolveLayout(pId);
        if (pLayout != nullptr && rect)
        {
            context.renderLayoutLabel(*pLayout, *rect, text);
        }
    };
    drawLabel("VideoOptionsCinematicTitle", Engine::tr("COLOR GRADING"));
    const auto button = resolveLayout("VideoOptionsCinematicButton");
    if (button)
    {
        drawSolid("cinematic_button", 0xff302820, button->x, button->y, button->width, button->height);
        drawLabel("VideoOptionsCinematicButton",
            settings.cinematicGrading ? Engine::tr("Cinematic grading: On") : Engine::tr("Cinematic grading: Off"));
    }
    drawLabel("VideoOptionsCinematicStrengthLabel",
        Engine::tr("Strength: {strength}%", {{"strength", settings.cinematicStrength}}));
    const auto track = resolveLayout("VideoOptionsCinematicStrengthTrack");
    if (track)
    {
        const float t = float(std::clamp(settings.cinematicStrength, 0, 100)) / 100.0f;
        const float knobWidth = track->height * 0.5f;
        drawSolid("cinematic_track", 0xff302820, track->x, track->y + track->height * 0.4f,
            track->width, track->height * 0.2f);
        drawSolid("cinematic_knob", 0xff80b8d8, track->x + (track->width - knobWidth) * t,
            track->y, knobWidth, track->height);
    }
}

constexpr size_t SaveLoadVisibleSlotCount = 10;

void GameplayPartyOverlayRenderer::renderSaveLoadOverlay(
    GameplayScreenRuntime &context,
    int width,
    int height,
    const char *pScreenName,
    const char *pRootId,
    const char *pThumbId,
    const char *pScrollUpId,
    const char *pScrollDownId,
    const char *pPreviewRectId,
    const char *pSelectedNameId,
    const char *pPreviewLine1Id,
    const char *pPreviewLine2Id,
    const char *pRowPrefix,
    const std::vector<GameplayUiController::SaveSlotSummary> &slots,
    size_t scrollOffset,
    size_t selectedIndex,
    bool renderSelectedDetails,
    const GameplayUiController::SaveGameScreenState *pSaveGameScreen)
{
    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement(pRootId);

    if (pRootLayout == nullptr)
    {
        return;
    }

    setupHudProjection(width, height);
    context.renderViewportSidePanels(width, height, "obsidian_reading_surface");

    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float mouseX = pointerInput.mouseX;
    const float mouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;
    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen(pScreenName);
    const uint32_t rowColor = makeAbgrColor(255, 255, 255);
    const uint32_t selectedRowColor = GameplayUiSkin::Low;

    const auto resolveLayout =
        [&context, width, height](const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            return context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
        };
    const auto submitSolidQuad =
        [&context](float x, float y, float quadWidth, float quadHeight, uint32_t abgr)
        {
            if (quadWidth <= 0.0f || quadHeight <= 0.0f)
            {
                return;
            }

            const std::string textureName = "__save_load_solid_" + std::to_string(abgr);
            const std::optional<GameplayScreenRuntime::HudTextureHandle> solidTexture =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded(textureName, abgr);

            if (solidTexture)
            {
                context.submitHudTexturedQuad(*solidTexture, x, y, quadWidth, quadHeight);
            }
        };

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr || !pLayout->visible)
        {
            continue;
        }

        const std::string normalizedId = toLowerCopy(pLayout->id);

        if (normalizedId == toLowerCopy(pRootId)
            || normalizedId == toLowerCopy(pThumbId)
            || normalizedId == toLowerCopy(pSelectedNameId)
            || normalizedId == toLowerCopy(pPreviewLine1Id)
            || normalizedId == toLowerCopy(pPreviewLine2Id)
            || normalizedId == toLowerCopy(pPreviewRectId)
            || normalizedId.rfind(toLowerCopy(pRowPrefix), 0) == 0)
        {
            continue;
        }

        if (!pLayout->primaryAsset.empty())
        {
            std::string textureName = pLayout->primaryAsset;

            if (pLayout->interactive)
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> interactiveResolved =
                    resolveLayout(layoutId);
                const std::string *pAssetName =
                    interactiveResolved
                        ? context.resolveInteractiveAssetName(
                            *pLayout,
                            *interactiveResolved,
                            mouseX,
                            mouseY,
                            isLeftMousePressed)
                        : nullptr;

                if (pAssetName != nullptr)
                {
                    textureName = *pAssetName;
                }
            }

            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(layoutId);

            if (texture && resolved)
            {
                context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
            }
        }
    }

    const size_t clampedSelectedIndex = slots.empty() ? 0 : std::min(selectedIndex, slots.size() - 1);

    if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> previewRect = resolveLayout(pPreviewRectId))
    {
        submitSolidQuad(previewRect->x, previewRect->y, previewRect->width, previewRect->height, makeAbgrColor(0, 0, 0));

        if (!slots.empty())
        {
            const GameplayUiController::SaveSlotSummary &selectedSlot = slots[clampedSelectedIndex];

            if (selectedSlot.previewWidth > 0
                && selectedSlot.previewHeight > 0
                && !selectedSlot.previewPixelsBgra.empty())
            {
                const std::string cacheName = std::string("__save_load_preview_") + toLowerCopy(pScreenName);
                const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                    context.gameplayUiRuntime().ensureDynamicHudTexture(
                        cacheName,
                        selectedSlot.previewWidth,
                        selectedSlot.previewHeight,
                        selectedSlot.previewPixelsBgra);

                if (texture && bgfx::isValid(texture->textureHandle))
                {
                    const float previewScale = std::min(
                        previewRect->width / static_cast<float>(selectedSlot.previewWidth),
                        previewRect->height / static_cast<float>(selectedSlot.previewHeight));
                    const float drawWidth = static_cast<float>(selectedSlot.previewWidth) * previewScale;
                    const float drawHeight = static_cast<float>(selectedSlot.previewHeight) * previewScale;
                    const float drawX = std::round(previewRect->x + (previewRect->width - drawWidth) * 0.5f);
                    const float drawY = std::round(previewRect->y + (previewRect->height - drawHeight) * 0.5f);
                    context.submitHudTexturedQuad(*texture, drawX, drawY, drawWidth, drawHeight);
                }
            }
        }
    }

    if (renderSelectedDetails && !slots.empty())
    {
        const GameplayUiController::SaveSlotSummary &selectedSlot = slots[clampedSelectedIndex];
        const bool hasSaveGameError =
            pSaveGameScreen != nullptr
            && !pSaveGameScreen->errorText.empty();

        if (const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pSelectedNameId))
        {
            if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(pSelectedNameId))
            {
                GameplayScreenRuntime::HudLayoutElement labelLayout = *pLayout;

                if (hasSaveGameError)
                {
                    labelLayout.textColorAbgr = makeAbgrColor(255, 64, 64);
                }

                context.renderLayoutLabel(
                    labelLayout,
                    *resolved,
                    hasSaveGameError ? pSaveGameScreen->errorText : selectedSlot.locationName);
            }
        }

        if (const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pPreviewLine1Id))
        {
            if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(pPreviewLine1Id))
            {
                const std::string text = hasSaveGameError ? std::string() : selectedSlot.weekdayClockText;
                context.renderLayoutLabel(*pLayout, *resolved, text);
            }
        }

        if (const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pPreviewLine2Id))
        {
            if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(pPreviewLine2Id))
            {
                const std::string text = hasSaveGameError ? std::string() : selectedSlot.dateText;
                context.renderLayoutLabel(*pLayout, *resolved, text);
            }
        }
    }

    for (size_t row = 0; row < SaveLoadVisibleSlotCount; ++row)
    {
        const size_t slotIndex = scrollOffset + row;
        const std::string layoutId = std::string(pRowPrefix) + std::to_string(row);
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(layoutId);

        if (pLayout == nullptr || !resolved)
        {
            continue;
        }

        std::string label = slotIndex < slots.size() ? slots[slotIndex].fileLabel : std::string();

        // An empty slot's label is the English marker "Empty" the save code compares with.
        if (label == "Empty")
        {
            label = Engine::tr("Empty");
        }

        if (std::strcmp(pScreenName, "SaveGame") == 0
            && pSaveGameScreen != nullptr
            && pSaveGameScreen->editActive
            && slotIndex == pSaveGameScreen->editSlotIndex)
        {
            label = pSaveGameScreen->editBuffer;

            if ((SDL_GetTicks() / 500u) % 2u == 0u)
            {
                label += "_";
            }
        }

        if (label.empty())
        {
            continue;
        }

        GameplayScreenRuntime::HudLayoutElement rowLayout = *pLayout;
        rowLayout.textColorAbgr = slotIndex == clampedSelectedIndex ? selectedRowColor : rowColor;
        context.renderLayoutLabel(rowLayout, *resolved, label);
    }

    const GameplayScreenRuntime::HudLayoutElement *pThumbLayout = context.findHudLayoutElement(pThumbId);
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> baseThumbRect = resolveLayout(pThumbId);
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> upButtonRect = resolveLayout(pScrollUpId);
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> downButtonRect = resolveLayout(pScrollDownId);

    if (pThumbLayout != nullptr && baseThumbRect && upButtonRect && downButtonRect)
    {
        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(pThumbLayout->primaryAsset);

        if (texture)
        {
            float thumbY = baseThumbRect->y;

            if (slots.size() > SaveLoadVisibleSlotCount)
            {
                const float trackTop = upButtonRect->y + upButtonRect->height;
                const float trackBottom = downButtonRect->y;
                const float travel = std::max(0.0f, trackBottom - trackTop - baseThumbRect->height);
                const float maxOffset = static_cast<float>(slots.size() - SaveLoadVisibleSlotCount);
                const float t = maxOffset > 0.0f ? static_cast<float>(scrollOffset) / maxOffset : 0.0f;
                thumbY = std::round(trackTop + travel * t);
            }

            context.submitHudTexturedQuad(*texture, baseThumbRect->x, thumbY, baseThumbRect->width, baseThumbRect->height);
        }
    }
}

void GameplayPartyOverlayRenderer::renderSaveGameOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::SaveGameScreenState &saveGameScreen = context.saveGameScreenState();

    if (!saveGameScreen.active || width <= 0 || height <= 0)
    {
        return;
    }

    renderSaveLoadOverlay(
        context,
        width,
        height,
        "SaveGame",
        "SaveGameRoot",
        "SaveGameScrollThumb",
        "SaveGameScrollUpButton",
        "SaveGameScrollDownButton",
        "SaveGamePreviewRect",
        "SaveGameSelectedName",
        "SaveGamePreviewLine1",
        "SaveGamePreviewLine2",
        "SaveGameSlotRow",
        saveGameScreen.slots,
        saveGameScreen.scrollOffset,
        saveGameScreen.selectedIndex,
        true,
        &saveGameScreen);
}

void GameplayPartyOverlayRenderer::renderLoadGameOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::LoadGameScreenState &loadGameScreen = context.loadGameScreenState();

    if (!loadGameScreen.active || width <= 0 || height <= 0)
    {
        return;
    }

    renderSaveLoadOverlay(
        context,
        width,
        height,
        "LoadGame",
        "LoadGameRoot",
        "LoadGameScrollThumb",
        "LoadGameScrollUpButton",
        "LoadGameScrollDownButton",
        "LoadGamePreviewRect",
        "LoadGameSelectedName",
        "LoadGamePreviewLine1",
        "LoadGamePreviewLine2",
        "LoadGameSlotRow",
        loadGameScreen.slots,
        loadGameScreen.scrollOffset,
        loadGameScreen.selectedIndex,
        true,
        nullptr);
}

namespace
{
constexpr std::array<const char *, 7> JournalNotesCategoryButtons = {"JournalNotesPotionButton",
    "JournalNotesFountainButton", "JournalNotesObeliskButton", "JournalNotesSeerButton", "JournalNotesMiscButton",
    "JournalNotesTrainerButton", "JournalNotesArcomageButton"};
}

void GameplayPartyOverlayRenderer::renderJournalOverlay(GameplayScreenRuntime &context, int width, int height)
{
    GameplayUiController::JournalScreenState &journalScreen = context.journalScreenState();

    if (!journalScreen.active || width <= 0 || height <= 0)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("JournalRoot");

    if (pRootLayout == nullptr)
    {
        return;
    }

    setupHudProjection(width, height);
    context.renderViewportSidePanels(width, height, "obsidian_reading_surface");

    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float mouseX = pointerInput.mouseX;
    const float mouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;

    const auto loadHudTexture =
        [&context](const std::string &textureName) -> std::optional<GameplayScreenRuntime::HudTextureHandle>
        {
            return context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);
        };

    const auto resolveLayout =
        [&context, width, height](const std::string &layoutId)
        -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            return context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
        };

    const auto renderTextureLayout =
        [&context, &loadHudTexture, &resolveLayout](const std::string &layoutId, const std::string &textureName)
        {
            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture = loadHudTexture(textureName);
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(layoutId);

            if (!texture || !resolved)
            {
                return;
            }

            context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
        };

    const auto renderInteractiveTextureLayout =
        [&context, &journalScreen, width, height](const std::string &id)
        {
            // The four tabs, or MAW's five (JournalTabs5*).
            const std::string tab = id.starts_with("JournalTabs5") ? id.substr(12)
                : id.starts_with("JournalMainView") ? id.substr(15) : std::string();
            bool selected = (tab == "Map" && journalScreen.view == GameplayUiController::JournalView::Map)
                || (tab == "Quests" && journalScreen.view == GameplayUiController::JournalView::Quests)
                || (tab == "Story" && journalScreen.view == GameplayUiController::JournalView::Story)
                || (tab == "Notes" && journalScreen.view == GameplayUiController::JournalView::Notes)
                || (tab == "Progress" && journalScreen.view == GameplayUiController::JournalView::Progress);
            const std::array<const char *, 7> categories = {
                "Potion", "Fountain", "Obelisk", "Seer", "Misc", "Trainer", "Arcomage"};
            for (size_t i = 0; i < categories.size(); ++i)
            {
                selected |= id == std::string("JournalNotes") + categories[i] + "Button"
                    && size_t(journalScreen.notesCategory) == i;
            }
            GameplayUiSkin::renderButton(context, id, width, height, selected);
        };

    const auto submitTexturedQuadUv =
        [&context](const GameplayScreenRuntime::HudTextureHandle &texture,
                   float x,
                   float y,
                   float quadWidth,
                   float quadHeight,
                   float u0,
                   float v0,
                   float u1,
                   float v1)
        {
            if (!bgfx::isValid(texture.textureHandle))
            {
                return;
            }

            context.submitWorldTextureQuad(texture.textureHandle, x, y, quadWidth, quadHeight, u0, v0, u1, v1);
        };

    const auto submitTexturedQuadClipped =
        [&submitTexturedQuadUv](const GameplayScreenRuntime::HudTextureHandle &texture,
                                float x,
                                float y,
                                float quadWidth,
                                float quadHeight,
                                float clipX,
                                float clipY,
                                float clipWidth,
                                float clipHeight)
        {
            const float quadRight = x + quadWidth;
            const float quadBottom = y + quadHeight;
            const float clipRight = clipX + clipWidth;
            const float clipBottom = clipY + clipHeight;
            const float clippedLeft = std::max(x, clipX);
            const float clippedTop = std::max(y, clipY);
            const float clippedRight = std::min(quadRight, clipRight);
            const float clippedBottom = std::min(quadBottom, clipBottom);

            if (clippedLeft >= clippedRight || clippedTop >= clippedBottom || quadWidth <= 0.0f || quadHeight <= 0.0f)
            {
                return;
            }

            const float u0 = (clippedLeft - x) / quadWidth;
            const float v0 = (clippedTop - y) / quadHeight;
            const float u1 = (clippedRight - x) / quadWidth;
            const float v1 = (clippedBottom - y) / quadHeight;
            submitTexturedQuadUv(
                texture,
                clippedLeft,
                clippedTop,
                clippedRight - clippedLeft,
                clippedBottom - clippedTop,
                u0,
                v0,
                u1,
                v1);
        };

    renderTextureLayout("JournalBackground", "obsidian_journal_background");
    const bool progressTab = journalHasProgressTab(context);

    // The aura panel has its own rail in place of the tabs.
    for (const char *pTab : {"Map", "Quests", "Story", "Notes", "Progress"})
    {
        if (journalScreen.view == GameplayUiController::JournalView::Auras)
        {
            break;
        }

        if (progressTab || std::string(pTab) != "Progress")
        {
            renderInteractiveTextureLayout(std::string(progressTab ? "JournalTabs5" : "JournalMainView") + pTab);
        }
    }

    switch (journalScreen.view)
    {
        case GameplayUiController::JournalView::Map:
            break;
        case GameplayUiController::JournalView::Quests:
            renderTextureLayout("JournalQuestsTopLeftArt", "obsidian_journal_icon_quests");
            break;
        case GameplayUiController::JournalView::Story:
            renderTextureLayout("JournalStoryTopLeftArt", "obsidian_journal_icon_story");
            break;
        case GameplayUiController::JournalView::Notes:
            renderTextureLayout("JournalNotesTopLeftArt", "obsidian_journal_icon_notes");
            break;
        case GameplayUiController::JournalView::Progress:
        case GameplayUiController::JournalView::Auras:
            break;
    }

    const GameplayScreenRuntime::HudLayoutElement *pTitleLayout = context.findHudLayoutElement("JournalTitleText");
    const GameplayScreenRuntime::HudLayoutElement *pTextLayout = context.findHudLayoutElement("JournalTextViewport");
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> titleResolved = resolveLayout("JournalTitleText");
    std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> textResolved = resolveLayout("JournalTextViewport");
    if (journalOwnerTabsShown(journalScreen))
    {
        if (const auto page = resolveLayout("JournalTrainerPage"))
        {
            renderJournalOwners(context, journalScreen, *page, mouseX, mouseY);
            if (textResolved)
            {
                textResolved->y += 27 * textResolved->scale;
                textResolved->height -= 27 * textResolved->scale;
            }
        }
    }
    const std::optional<GameplayScreenRuntime::HudFontHandle> bodyFont =
        pTextLayout != nullptr ? context.findHudFont(pTextLayout->fontName) : std::nullopt;

    if (journalScreen.view == GameplayUiController::JournalView::Progress)
    {
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> pageResolved =
            resolveLayout("JournalProgressPage");

        if (pageResolved && ensureJournalProgress(context, journalScreen))
        {
            renderJournalProgress(context, journalScreen, *pageResolved, mouseX, mouseY);
        }
    }
    else if (journalScreen.view == GameplayUiController::JournalView::Auras)
    {
        if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> pageResolved =
                resolveLayout("JournalAuraPage"))
        {
            renderJournalAuras(context, journalScreen, *pageResolved, mouseX, mouseY);
        }
    }
    else if (journalScreen.view == GameplayUiController::JournalView::Map)
    {
        renderInteractiveTextureLayout("JournalMapZoomInButton");
        renderInteractiveTextureLayout("JournalMapZoomOutButton");
        const GameplayScreenRuntime::HudLayoutElement *pMapNote =
            context.findHudLayoutElement("JournalMapNoteTextBackground");
        if (pMapNote != nullptr)
        {
            renderTextureLayout("JournalMapNoteTextBackground", pMapNote->primaryAsset);
        }

        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> mapResolved = resolveLayout("JournalMapViewport");
        const GameplayScreenRuntime::HudLayoutElement *pMapTitleLayout = context.findHudLayoutElement("JournalMapTitleText");
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> mapTitleResolved =
            resolveLayout("JournalMapTitleText");
        IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
        const EventRuntimeState *pEventRuntimeState =
            pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;
        const std::string normalizedCurrentMapFileName =
            gameplayJournalNormalizeMapFileName(context.currentMapFileName());
        const Party *pMapParty = context.partyReadOnly();
        const std::vector<GameplayJournalMapPin> mapPins = gameplayJournalMapPins(
            pMapParty != nullptr ? &pMapParty->campaign() : nullptr,
            normalizedCurrentMapFileName,
            context.knownMapEntrances());
        const GameplayJournalMapPin *pActiveMapNote = activeJournalMapPin(mapPins, journalScreen);

        if (pMapTitleLayout != nullptr && mapTitleResolved && pWorldRuntime != nullptr)
        {
            context.renderLayoutLabel(*pMapTitleLayout, *mapTitleResolved, Engine::localize(pWorldRuntime->mapName()));
        }

        if (mapResolved)
        {
            GameplayMinimapState minimapState = {};
            const bool hasMinimapState = context.tryGetGameplayMinimapState(minimapState);
            const std::string mapTextureName =
                hasMinimapState && !minimapState.vectorBackground ? minimapState.textureName : std::string();
            int mapTextureWidth = 0;
            int mapTextureHeight = 0;
            const std::optional<GameplayScreenRuntime::HudTextureHandle> sourceMapTexture =
                mapTextureName.empty()
                    ? std::nullopt
                    : context.gameplayUiRuntime().ensureHudTextureLoaded(mapTextureName);
            const std::vector<uint8_t> *pMapPixels =
                sourceMapTexture
                    ? context.gameplayUiRuntime().hudTexturePixels(
                        mapTextureName,
                        mapTextureWidth,
                        mapTextureHeight)
                    : nullptr;

            if (pMapPixels != nullptr)
            {
                const int mapPixelWidth = std::max(1, static_cast<int>(std::lround(mapResolved->width)));
                const int mapPixelHeight = std::max(1, static_cast<int>(std::lround(mapResolved->height)));
                const bool needsMapRebuild =
                    !journalScreen.cachedMapValid
                    || journalScreen.cachedMapWidth != mapPixelWidth
                    || journalScreen.cachedMapHeight != mapPixelHeight
                    || journalScreen.cachedMapTextureName != mapTextureName
                    || journalScreen.cachedMapZoomStep != journalScreen.mapZoomStep
                    || std::abs(journalScreen.cachedMapCenterX - journalScreen.mapCenterX) > 0.01f
                    || std::abs(journalScreen.cachedMapCenterY - journalScreen.mapCenterY) > 0.01f;
                std::optional<GameplayScreenRuntime::HudTextureHandle> journalMapTexture =
                    context.gameplayUiRuntime().ensureHudTextureLoaded(JournalMapTextureCacheName);

                if (needsMapRebuild)
                {
                    const GameplayJournalMapTransform transform = gameplayJournalMapTransform(
                        journalScreen,
                        hasMinimapState ? &minimapState : nullptr,
                        mapResolved->width,
                        mapResolved->height);
                    const float sourceCenterX =
                        (transform.uOrigin + transform.uSpan * 0.5f) * static_cast<float>(mapTextureWidth);
                    const float sourceCenterY =
                        (transform.vOrigin + transform.vSpan * 0.5f) * static_cast<float>(mapTextureHeight);
                    const float sourceWindowWidth =
                        static_cast<float>(mapTextureWidth) * transform.uSpan;
                    const float sourceWindowHeight =
                        static_cast<float>(mapTextureHeight) * transform.vSpan;
                    const float sourceOriginX = sourceCenterX - sourceWindowWidth * 0.5f;
                    const float sourceOriginY = sourceCenterY - sourceWindowHeight * 0.5f;
                    std::vector<uint8_t> composedMapPixels(
                        static_cast<size_t>(mapPixelWidth) * static_cast<size_t>(mapPixelHeight) * 4,
                        0);
                    const std::vector<uint8_t> *pFullyRevealedCells = context.journalMapFullyRevealedCells();
                    const std::vector<uint8_t> *pPartiallyRevealedCells = context.journalMapPartiallyRevealedCells();

                    for (int pixelY = 0; pixelY < mapPixelHeight; ++pixelY)
                    {
                        const float sourceYFloat =
                            sourceOriginY
                            + ((static_cast<float>(pixelY) + 0.5f) / static_cast<float>(mapPixelHeight))
                                * sourceWindowHeight;
                        const int sourceY = static_cast<int>(std::floor(sourceYFloat));
                        const float sourceV = sourceYFloat / static_cast<float>(mapTextureHeight);

                        for (int pixelX = 0; pixelX < mapPixelWidth; ++pixelX)
                        {
                            const float sourceXFloat =
                                sourceOriginX
                                + ((static_cast<float>(pixelX) + 0.5f) / static_cast<float>(mapPixelWidth))
                                    * sourceWindowWidth;
                            const int sourceX = static_cast<int>(std::floor(sourceXFloat));
                            const GameplayMinimapPoint revealUv = gameplayMinimapUvToOutdoorRevealUv(
                                minimapState,
                                sourceXFloat / static_cast<float>(mapTextureWidth),
                                sourceV);
                            const int revealCellX =
                                static_cast<int>(std::floor(revealUv.x * static_cast<float>(minimapState.revealSide)));
                            const int revealCellY =
                                static_cast<int>(std::floor(revealUv.y * static_cast<float>(minimapState.revealSide)));
                            const size_t targetOffset =
                                (static_cast<size_t>(pixelY) * static_cast<size_t>(mapPixelWidth)
                                    + static_cast<size_t>(pixelX))
                                * 4;
                            bool fullyRevealed = false;
                            bool partiallyRevealed = false;

                            if (hasMinimapState && minimapState.revealEntireMap)
                            {
                                fullyRevealed = true;
                            }
                            else if (pFullyRevealedCells != nullptr
                                && pPartiallyRevealedCells != nullptr
                                && revealCellX >= 0 && revealCellX < minimapState.revealSide
                                && revealCellY >= 0 && revealCellY < minimapState.revealSide)
                            {
                                const size_t revealIndex =
                                    static_cast<size_t>(revealCellY * minimapState.revealSide + revealCellX);
                                fullyRevealed = packedRevealBit(*pFullyRevealedCells, revealIndex);
                                partiallyRevealed = packedRevealBit(*pPartiallyRevealedCells, revealIndex);
                            }
                            else if (pFullyRevealedCells == nullptr || pPartiallyRevealedCells == nullptr)
                            {
                                fullyRevealed = true;
                            }

                            if (!fullyRevealed && !partiallyRevealed)
                            {
                                composedMapPixels[targetOffset + 3] = 255;
                                continue;
                            }

                            if (sourceX < 0 || sourceX >= mapTextureWidth || sourceY < 0 || sourceY >= mapTextureHeight)
                            {
                                composedMapPixels[targetOffset + 3] = 255;
                                continue;
                            }

                            const bool drawBlackChecker = partiallyRevealed
                                && (((pixelX + pixelY + mapPixelWidth / 2) % 2) == 0);

                            if (drawBlackChecker)
                            {
                                composedMapPixels[targetOffset + 3] = 255;
                                continue;
                            }

                            const size_t sourceOffset =
                                (static_cast<size_t>(sourceY) * static_cast<size_t>(mapTextureWidth)
                                    + static_cast<size_t>(sourceX))
                                * 4;
                            composedMapPixels[targetOffset + 0] = (*pMapPixels)[sourceOffset + 0];
                            composedMapPixels[targetOffset + 1] = (*pMapPixels)[sourceOffset + 1];
                            composedMapPixels[targetOffset + 2] = (*pMapPixels)[sourceOffset + 2];
                            composedMapPixels[targetOffset + 3] = 255;
                        }
                    }

                    journalMapTexture =
                        context.gameplayUiRuntime().ensureDynamicHudTexture(JournalMapTextureCacheName, mapPixelWidth, mapPixelHeight, composedMapPixels);

                    if (journalMapTexture)
                    {
                        journalScreen.cachedMapValid = true;
                        journalScreen.cachedMapWidth = mapPixelWidth;
                        journalScreen.cachedMapHeight = mapPixelHeight;
                        journalScreen.cachedMapTextureName = mapTextureName;
                        journalScreen.cachedMapZoomStep = journalScreen.mapZoomStep;
                        journalScreen.cachedMapCenterX = journalScreen.mapCenterX;
                        journalScreen.cachedMapCenterY = journalScreen.mapCenterY;
                    }
                    else
                    {
                        journalScreen.cachedMapValid = false;
                    }
                }

                if (journalMapTexture)
                {
                    context.submitHudTexturedQuad(
                        *journalMapTexture,
                        mapResolved->x,
                        mapResolved->y,
                        mapResolved->width,
                        mapResolved->height);
                }

                if (pWorldRuntime != nullptr && context.partyReadOnly() != nullptr)
                {
                    renderRuntimeMapNotes(
                        context,
                        *mapResolved,
                        journalScreen,
                        mapPins,
                        hasMinimapState ? &minimapState : nullptr);
                    const JournalQuestMarkerHover questHover = renderJournalQuestMarkerDoors(
                        context, *mapResolved, journalScreen, hasMinimapState ? &minimapState : nullptr);
                    renderJournalRemainingMonsters(
                        context, *mapResolved, journalScreen, hasMinimapState ? &minimapState : nullptr);

                    const GameplayJournalMapPoint markerPoint = gameplayJournalWorldToScreen(
                        context.partyX(),
                        context.partyY(),
                        mapResolved->x,
                        mapResolved->y,
                        mapResolved->width,
                        mapResolved->height,
                        journalScreen,
                        hasMinimapState ? &minimapState : nullptr);
                    const float cameraYaw = context.gameplayCameraYawRadians();
                    const int arrowIndex = outdoorMinimapArrowIndex(
                        hasMinimapState ? gameplayMinimapDisplayYaw(minimapState, cameraYaw) : cameraYaw);
                    const std::optional<GameplayScreenRuntime::HudTextureHandle> arrowTexture =
                        loadHudTexture("MAPDIR" + std::to_string(arrowIndex + 1));

                    if (arrowTexture)
                    {
                        const float arrowWidth = static_cast<float>(arrowTexture->width) * mapResolved->scale;
                        const float arrowHeight = static_cast<float>(arrowTexture->height) * mapResolved->scale;
                        submitTexturedQuadClipped(
                            *arrowTexture,
                            markerPoint.x - arrowWidth * 0.5f,
                            markerPoint.y - arrowHeight * 0.5f,
                            arrowWidth,
                            arrowHeight,
                            mapResolved->x,
                            mapResolved->y,
                            mapResolved->width,
                            mapResolved->height);
                    }

                    renderJournalQuestMarkerPopup(context, *mapResolved, questHover);
                }
            }
            else
            {
                renderJournalVectorMap(context, *mapResolved, journalScreen, mapPins);
            }
        }

        renderJournalMapTextFields(context, journalScreen, width, height, pActiveMapNote);
    }
    else if (pTitleLayout != nullptr && titleResolved && pTextLayout != nullptr && textResolved && bodyFont)
    {
        const float bodyFontScale = textResolved->scale * pTextLayout->textScale;
        const IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
        const EventRuntimeState *pEventRuntimeState =
            pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;
        const Party *pParty = context.partyReadOnly();
        std::vector<std::string> bodyLines;
        std::vector<uint8_t> bodyParagraphEnds;
        std::string titleText;

        if (journalScreen.view == GameplayUiController::JournalView::Quests)
        {
            titleText = Engine::tr("Current Quests");

            std::vector<std::string> questTexts;
            const JournalQuestTable *pJournalQuestTable = context.journalQuestTable();

            if (pJournalQuestTable != nullptr && pParty != nullptr)
            {
                questTexts = buildCurrentQuestTexts(*pJournalQuestTable, *pParty, journalOwner(context, journalScreen));

                for (std::string &questText : questTexts)
                {
                    questText = Engine::localizeKnown(questText);
                }
            }

            const std::vector<JournalStackedPage> pages = buildJournalStackedPages(
                context,
                *bodyFont,
                questTexts,
                textResolved->width,
                textResolved->height,
                bodyFontScale);
            const size_t pageIndex = pages.empty() ? 0 : std::min(journalScreen.questPage, pages.size() - 1);
            journalScreen.questPage = pageIndex;
            GameplayUiSkin::renderButton(context, "JournalPrevPageButton", width, height, false, pageIndex > 0);
            GameplayUiSkin::renderButton(context, "JournalNextPageButton", width, height,
                false, pageIndex + 1 < pages.size());

            if (!pages.empty())
            {
                float textY = textResolved->y;
                const float lineHeight = static_cast<float>(bodyFont->fontHeight) * bodyFontScale;
                const std::optional<GameplayScreenRuntime::HudTextureHandle> dividerTexture = loadHudTexture("obsidian_value_divider");

                for (size_t entryIndex = 0; entryIndex < pages[pageIndex].entries.size(); ++entryIndex)
                {
                    const JournalStackedPageEntry &entry = pages[pageIndex].entries[entryIndex];
                    renderHudLines(context, *bodyFont, pTextLayout->textColorAbgr, entry.lines, textResolved->x, textY, bodyFontScale,
                        textResolved->width, entry.paragraphEnds);
                    textY += static_cast<float>(entry.lines.size()) * lineHeight;

                    if (entryIndex + 1 < pages[pageIndex].entries.size() && dividerTexture)
                    {
                        const float dividerWidth =
                            std::min(textResolved->width, static_cast<float>(dividerTexture->width) * textResolved->scale);
                        const float dividerHeight = 0.533333f * textResolved->scale;
                        const float dividerX = textResolved->x + (textResolved->width - dividerWidth) * 0.5f;
                        textY += 6.0f * bodyFontScale;
                        context.submitHudTexturedQuad(*dividerTexture, dividerX, textY, dividerWidth, dividerHeight);
                        textY += 6.0f * bodyFontScale;
                    }
                }
            }
        }
        else if (journalScreen.view == GameplayUiController::JournalView::Story)
        {

            const JournalHistoryTable *pJournalHistoryTable = context.journalHistoryTable();
            const std::vector<JournalStoryPage> pages =
                pJournalHistoryTable != nullptr
                    ? buildJournalStoryPages(
                        context,
                        *bodyFont,
                        *pJournalHistoryTable,
                        pEventRuntimeState,
                        pParty,
                        textResolved->width,
                        textResolved->height,
                        bodyFontScale)
                    : std::vector<JournalStoryPage>{};
            const size_t pageIndex = pages.empty() ? 0 : std::min(journalScreen.storyPage, pages.size() - 1);
            journalScreen.storyPage = pageIndex;
            GameplayUiSkin::renderButton(context, "JournalPrevPageButton", width, height, false, pageIndex > 0);
            GameplayUiSkin::renderButton(context, "JournalNextPageButton", width, height,
                false, pageIndex + 1 < pages.size());

            if (!pages.empty())
            {
                titleText = pages[pageIndex].title;
                bodyLines = pages[pageIndex].lines;
                bodyParagraphEnds = pages[pageIndex].paragraphEnds;
            }
            else
            {
                titleText = Engine::tr("Story");
            }
        }
        else if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> trainerPage =
                     journalTrainersShown(journalScreen) ? resolveLayout("JournalTrainerPage") : std::nullopt)
        {
            // The Trainers notes are the trainer finder (GameplayJournalTrainers.h).
            titleText = Engine::tr("Trainers");

            for (const char *pButton : JournalNotesCategoryButtons)
            {
                renderInteractiveTextureLayout(pButton);
            }

            renderJournalTrainers(context, journalScreen, *trainerPage, width, height, mouseX, mouseY);
        }
        else
        {
            titleText = journalNotesCategoryTitle(journalScreen.notesCategory);

            for (const char *pButton : JournalNotesCategoryButtons)
            {
                renderInteractiveTextureLayout(pButton);
            }

            const GameplayScreenRuntime::HudLayoutElement *pSearchLayout =
                context.findHudLayoutElement("JournalNotesSearch");
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> searchResolved =
                resolveLayout("JournalNotesSearch");

            if (pSearchLayout != nullptr && searchResolved)
            {
                renderSearchField(context, *pSearchLayout, *searchResolved, journalScreen.notesSearch,
                    journalScreen.notesSearchActive, Engine::tr("Search notes"));
            }

            // The typed text is matched against the notes as shown, in the interface language.
            const std::string search = Engine::Utf8::lower(journalScreen.notesSearch);
            std::vector<std::string> noteTexts;
            const std::string owner = journalOwner(context, journalScreen);
            const JournalAutonoteTable *pJournalAutonoteTable = context.journalAutonoteTable();

            if (pJournalAutonoteTable != nullptr && pParty != nullptr)
            {
                for (const JournalAutonoteEntry &entry : pJournalAutonoteTable->entries())
                {
                    if (!pParty->campaign().hasAutonote(entry.id)
                        || (entry.owner.empty() ? "Shared" : entry.owner) != owner)
                    {
                        continue;
                    }

                    const bool categoryMatches =
                        (entry.category == JournalAutonoteCategory::Potion
                            && journalScreen.notesCategory == GameplayUiController::JournalNotesCategory::Potion)
                        || (entry.category == JournalAutonoteCategory::Fountain
                            && journalScreen.notesCategory == GameplayUiController::JournalNotesCategory::Fountain)
                        || (entry.category == JournalAutonoteCategory::Obelisk
                            && journalScreen.notesCategory == GameplayUiController::JournalNotesCategory::Obelisk)
                        || (entry.category == JournalAutonoteCategory::Seer
                            && journalScreen.notesCategory == GameplayUiController::JournalNotesCategory::Seer)
                        || (entry.category == JournalAutonoteCategory::Misc
                            && journalScreen.notesCategory == GameplayUiController::JournalNotesCategory::Misc)
                        || (entry.category == JournalAutonoteCategory::Trainer
                            && journalScreen.notesCategory == GameplayUiController::JournalNotesCategory::Trainer);

                    if (!categoryMatches)
                    {
                        continue;
                    }

                    std::string noteText = Engine::localize(entry.text);

                    if (search.empty() || Engine::Utf8::lower(noteText).find(search) != std::string::npos)
                    {
                        noteTexts.push_back(std::move(noteText));
                    }
                }
            }

            if (pParty != nullptr && context.houseTable() != nullptr
                && journalScreen.notesCategory == GameplayUiController::JournalNotesCategory::Arcomage)
            {
                for (const std::string &text : buildArcomageTavernTexts(*context.houseTable(), context.mapStats(),
                         pParty->trainerDirectory(), *pParty))
                {
                    if (search.empty() || Engine::Utf8::lower(text).find(search) != std::string::npos)
                    {
                        noteTexts.push_back(text);
                    }
                }
            }

            if (noteTexts.empty() && !search.empty())
            {
                bodyLines = {Engine::tr("No notes match \"{search}\".", {{"search", journalScreen.notesSearch}})};
                bodyParagraphEnds = {1};
            }

            const std::vector<JournalStackedPage> pages = buildJournalStackedPages(
                context,
                *bodyFont,
                noteTexts,
                textResolved->width,
                textResolved->height,
                bodyFontScale);
            const size_t pageIndex = pages.empty() ? 0 : std::min(journalScreen.notesPage, pages.size() - 1);
            journalScreen.notesPage = pageIndex;
            GameplayUiSkin::renderButton(context, "JournalPrevPageButton", width, height, false, pageIndex > 0);
            GameplayUiSkin::renderButton(context, "JournalNextPageButton", width, height,
                false, pageIndex + 1 < pages.size());

            if (!pages.empty())
            {
                float textY = textResolved->y;
                const float lineHeight = static_cast<float>(bodyFont->fontHeight) * bodyFontScale;
                const std::optional<GameplayScreenRuntime::HudTextureHandle> dividerTexture = loadHudTexture("obsidian_value_divider");

                for (size_t entryIndex = 0; entryIndex < pages[pageIndex].entries.size(); ++entryIndex)
                {
                    const JournalStackedPageEntry &entry = pages[pageIndex].entries[entryIndex];
                    renderHudLines(context, *bodyFont, pTextLayout->textColorAbgr, entry.lines, textResolved->x, textY, bodyFontScale,
                        textResolved->width, entry.paragraphEnds);
                    textY += static_cast<float>(entry.lines.size()) * lineHeight;

                    if (entryIndex + 1 < pages[pageIndex].entries.size() && dividerTexture)
                    {
                        const float dividerWidth =
                            std::min(textResolved->width, static_cast<float>(dividerTexture->width) * textResolved->scale);
                        const float dividerHeight = 0.533333f * textResolved->scale;
                        const float dividerX = textResolved->x + (textResolved->width - dividerWidth) * 0.5f;
                        textY += 6.0f * bodyFontScale;
                        context.submitHudTexturedQuad(*dividerTexture, dividerX, textY, dividerWidth, dividerHeight);
                        textY += 6.0f * bodyFontScale;
                    }
                }
            }
        }

        context.renderLayoutLabel(*pTitleLayout, *titleResolved, titleText);

        if (!bodyLines.empty())
        {
            renderHudLines(context, *bodyFont, pTextLayout->textColorAbgr, bodyLines, textResolved->x, textResolved->y, bodyFontScale,
                textResolved->width, bodyParagraphEnds);
        }
    }

    renderInteractiveTextureLayout("JournalCloseButton");
}

void GameplayPartyOverlayRenderer::renderUtilitySpellOverlay(GameplayScreenRuntime &context, int width, int height)
{
    if (!context.utilitySpellOverlayReadOnly().active
        || context.utilitySpellOverlayReadOnly().mode == GameplayUiController::UtilitySpellOverlayMode::InventoryTarget
        || !context.hasHudRenderResources()
        || width <= 0
        || height <= 0)
    {
        return;
    }

    setupHudProjection(width, height);
    renderViewportParchmentSidePanels(context, width, height);

    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float mouseX = pointerInput.mouseX;
    const float mouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;

    if (context.utilitySpellOverlayReadOnly().mode == GameplayUiController::UtilitySpellOverlayMode::TownPortal
        || context.utilitySpellOverlayReadOnly().mode == GameplayUiController::UtilitySpellOverlayMode::DimensionDoor)
    {
        if (!context.ensureTownPortalDestinationsLoaded())
        {
            return;
        }

        const Party *pParty = context.partyReadOnly();
        const auto resolveLayout =
            [&context, width, height](
                const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
            {
                const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

                if (pLayout == nullptr)
                {
                    return std::nullopt;
                }

                return context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
            };
        const auto renderTexture =
            [&context](const std::string &textureName, const GameplayScreenRuntime::ResolvedHudLayoutElement &resolved)
            {
                if (textureName.empty())
                {
                    return;
                }

                const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                    context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);

                if (!texture.has_value())
                {
                    return;
                }

                context.submitHudTexturedQuad(*texture, resolved.x, resolved.y, resolved.width, resolved.height);
            };

        std::string hoveredDestinationLabel;
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> backgroundResolved =
            resolveLayout("TownPortalBackground");

        if (!backgroundResolved.has_value())
        {
            return;
        }

        // The Web of Worlds page: the star chart over the whole page, with its own buttons (GameplayWebOfWorlds).
        if (GameplayWebOfWorlds::pageShown(context))
        {
            GameplayResolvedHudLayoutElement page = *backgroundResolved;
            page.scale = backgroundResolved->width / 640.0f;
            GameplayWebOfWorlds::renderChart(context, page, mouseX, mouseY, isLeftMousePressed);
            return;
        }

        renderTexture(context.townPortalBackgroundTextureName(), *backgroundResolved);

        const float townPortalScale = backgroundResolved->width / 640.0f;

        const GameplayUtilitySpellPointerTarget pressedTarget =
            context.interactionState().utilitySpellPressedTarget;

        for (size_t destinationIndex = 0; destinationIndex < context.townPortalDestinations().size(); ++destinationIndex)
        {
            const GameplayTownPortalDestination &destination = context.townPortalDestinations()[destinationIndex];

            if (!isUtilityTownPortalDestinationUnlocked(pParty, destination))
            {
                continue;
            }

            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                context.gameplayUiRuntime().ensureHudTextureLoaded(destination.iconTextureName);

            if (!texture.has_value())
            {
                continue;
            }

            const uint32_t iconWidth =
                destination.iconWidth != 0 ? destination.iconWidth : static_cast<uint32_t>(texture->width);
            const uint32_t iconHeight =
                destination.iconHeight != 0 ? destination.iconHeight : static_cast<uint32_t>(texture->height);
            const GameplayScreenRuntime::ResolvedHudLayoutElement drawResolved = {
                backgroundResolved->x + static_cast<float>(destination.iconX) * townPortalScale,
                backgroundResolved->y + static_cast<float>(destination.iconY) * townPortalScale,
                static_cast<float>(iconWidth) * townPortalScale,
                static_cast<float>(iconHeight) * townPortalScale,
                townPortalScale};
            const int32_t hitX = destination.hitWidth != 0 ? destination.hitX : destination.iconX;
            const int32_t hitY = destination.hitHeight != 0 ? destination.hitY : destination.iconY;
            const uint32_t hitWidth = destination.hitWidth != 0 ? destination.hitWidth : iconWidth;
            const uint32_t hitHeight = destination.hitHeight != 0 ? destination.hitHeight : iconHeight;
            const GameplayScreenRuntime::ResolvedHudLayoutElement hitResolved = {
                backgroundResolved->x + static_cast<float>(hitX) * townPortalScale,
                backgroundResolved->y + static_cast<float>(hitY) * townPortalScale,
                static_cast<float>(hitWidth) * townPortalScale,
                static_cast<float>(hitHeight) * townPortalScale,
                townPortalScale};

            const bool isHovered = context.isPointerInsideResolvedElement(hitResolved, mouseX, mouseY);

            if (hoveredDestinationLabel.empty() && isHovered)
            {
                hoveredDestinationLabel = Engine::localize(destination.label);
            }

            const bool isPressed =
                isLeftMousePressed
                && pressedTarget.type == GameplayUtilitySpellPointerTargetType::TownPortalDestination
                && pressedTarget.index == destinationIndex;

            if (!isHovered && !isPressed)
            {
                continue;
            }

            context.submitHudTexturedQuad(*texture, drawResolved.x, drawResolved.y, drawResolved.width, drawResolved.height);
        }

        // Dimension Door's names under the portals, at all times, after every picture (one font run); the text style is
        // TownPortalDoorName's, the place is the door's (dimension_doors.yml `label`). A dark door is no destination.
        const GameplayScreenRuntime::HudLayoutElement *pDoorNameLayout =
            context.findHudLayoutElement("TownPortalDoorName");

        for (size_t index = 0; pDoorNameLayout != nullptr && pDoorNameLayout->visible
             && index < context.townPortalDestinations().size(); ++index)
        {
            const GameplayTownPortalDestination &destination = context.townPortalDestinations()[index];

            if (destination.nameWidth == 0 || !isUtilityTownPortalDestinationUnlocked(pParty, destination))
            {
                continue;
            }

            const GameplayScreenRuntime::ResolvedHudLayoutElement nameResolved = {
                backgroundResolved->x + static_cast<float>(destination.nameX) * townPortalScale,
                backgroundResolved->y + static_cast<float>(destination.nameY) * townPortalScale,
                static_cast<float>(destination.nameWidth) * townPortalScale,
                static_cast<float>(destination.nameHeight) * townPortalScale,
                townPortalScale};
            context.renderLayoutLabel(*pDoorNameLayout, nameResolved, Engine::localize(destination.label));
        }

        // Every continent this installation has towns on; Dimension Door's single map has no buttons. The Web of
        // Worlds (always the last page) has its own button on the page's corner, once a planet is unlocked.
        const std::vector<GameplayTownPortalContinent> &continents = context.townPortalContinents();
        const bool webTab = GameplayWebOfWorlds::hasPage(context);
        const size_t continentButtons = continents.size() - (webTab ? 1 : 0);

        for (size_t index = 0; (continentButtons > 1 || webTab) && index < continentButtons; ++index)
        {
            const std::string label = Engine::localize(continents[index].label);
            GameplayUiSkin::renderButton(
                context,
                townPortalContinentButtonId(index),
                width,
                height,
                index == context.townPortalContinentIndex(),
                true,
                &label);
        }

        if (webTab)
        {
            GameplayWebOfWorlds::renderTab(context, width, height, mouseX, mouseY,
                isLeftMousePressed && pressedTarget.type == GameplayUtilitySpellPointerTargetType::TownPortalWebTab);
        }

        const GameplayScreenRuntime::HudLayoutElement *pCloseLayout =
            context.findHudLayoutElement("TownPortalCloseButton");

        if (pCloseLayout != nullptr && pCloseLayout->visible)
        {
            GameplayUiSkin::renderButton(context, pCloseLayout->id, width, height);
        }

        if (!hoveredDestinationLabel.empty())
        {
            const GameplayScreenRuntime::HudLayoutElement *pLabelLayout =
                context.findHudLayoutElement("TownPortalDestinationLabel");

            if (pLabelLayout != nullptr && pLabelLayout->visible)
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> labelResolved =
                    resolveLayout("TownPortalDestinationLabel");

                if (labelResolved.has_value())
                {
                    context.renderLayoutLabel(*pLabelLayout, *labelResolved, hoveredDestinationLabel);
                }
            }
        }

        return;
    }

    if (context.utilitySpellOverlayReadOnly().mode == GameplayUiController::UtilitySpellOverlayMode::LloydsBeacon)
    {
        const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("LloydsBeacon");
        const auto resolveLayout =
            [&context, width, height](
                const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
            {
                const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

                if (pLayout == nullptr)
                {
                    return std::nullopt;
                }

                return context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);
            };
        const auto loadHudTexture =
            [&context](const std::string &textureName) -> std::optional<GameplayScreenRuntime::HudTextureHandle>
            {
                return context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);
            };
        const auto submitSolidQuad =
            [&context](float x, float y, float quadWidth, float quadHeight, uint32_t abgr)
            {
                if (quadWidth <= 0.0f || quadHeight <= 0.0f)
                {
                    return;
                }

                const std::string textureName = "__lloyds_beacon_solid_" + std::to_string(abgr);
                const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                    context.gameplayUiRuntime().ensureSolidHudTextureLoaded(textureName, abgr);

                if (texture.has_value())
                {
                    context.submitHudTexturedQuad(*texture, x, y, quadWidth, quadHeight);
                }
            };
        const auto renderLabel =
            [&context](const std::string &text,
                float x,
                float y,
                float rectWidth,
                float rectHeight,
                float scale,
                const char *pFontName,
                uint32_t colorAbgr,
                UiLayoutManager::TextAlignX alignX,
                UiLayoutManager::TextAlignY alignY)
            {
                GameplayScreenRuntime::HudLayoutElement labelLayout = {};
                labelLayout.fontName = pFontName;
                labelLayout.textColorAbgr = colorAbgr;
                labelLayout.textAlignX = alignX;
                labelLayout.textAlignY = alignY;

                GameplayScreenRuntime::ResolvedHudLayoutElement labelRect = {};
                labelRect.x = x;
                labelRect.y = y;
                labelRect.width = rectWidth;
                labelRect.height = rectHeight;
                labelRect.scale = scale;
                context.renderLayoutLabel(labelLayout, labelRect, text);
            };
        const Character *pCaster =
            context.partyReadOnly() != nullptr
                ? context.partyReadOnly()->member(context.utilitySpellOverlayReadOnly().casterMemberIndex)
                : nullptr;
        const size_t slotCount = lloydsBeaconMaxSlotsForCharacter(pCaster);
        const bool recallMode = context.utilitySpellOverlayReadOnly().lloydRecallMode;
        const uint32_t slotBorderColor = makeAbgrColor(123, 113, 84);
        const uint32_t slotBackgroundColor = makeAbgrColor(12, 22, 19);

        for (const std::string &layoutId : orderedLayoutIds)
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr || !pLayout->visible)
            {
                continue;
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(layoutId);

            if (!resolved.has_value())
            {
                continue;
            }

            if ((layoutId == "LloydsBeaconSetModeText" && recallMode)
                || (layoutId == "LloydsBeaconRecallModeText" && !recallMode))
            {
                continue;
            }

            if (layoutId == "LloydsBeaconBackground")
            {
                GameplayUiSkin::renderPanel(context, *resolved);
                submitSolidQuad(resolved->x + 42 * resolved->scale, resolved->y + 82 * resolved->scale,
                    434 * resolved->scale, resolved->scale, slotBorderColor);
                continue;
            }
            if (layoutId == "LloydsBeaconSetBeacon" || layoutId == "LloydsBeaconRecallBeacon"
                || layoutId == "LloydsBeaconCloseButton")
            {
                const bool selected = (layoutId == "LloydsBeaconSetBeacon" && !recallMode)
                    || (layoutId == "LloydsBeaconRecallBeacon" && recallMode);
                GameplayUiSkin::renderButton(context, layoutId, width, height, selected);
                continue;
            }

            if (!pLayout->labelText.empty())
            {
                context.renderLayoutLabel(*pLayout, *resolved, pLayout->labelText);
                continue;
            }

            if (layoutId.rfind("LloydsBeaconSlot", 0) == 0)
            {
                const size_t slotIndex = static_cast<size_t>(std::max(0, std::atoi(layoutId.c_str() + 16)));

                if (slotIndex == 0 || slotIndex > slotCount)
                {
                    continue;
                }

                if (recallMode
                    && (pCaster == nullptr
                        || slotIndex > pCaster->lloydsBeacons.size()
                        || !pCaster->lloydsBeacons[slotIndex - 1].has_value()))
                {
                    continue;
                }
            }

            const std::string *pAssetName = pLayout->interactive
                ? context.resolveInteractiveAssetName(*pLayout, *resolved, mouseX, mouseY, isLeftMousePressed)
                : &pLayout->primaryAsset;

            if (pAssetName == nullptr || pAssetName->empty())
            {
                continue;
            }

            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture = loadHudTexture(*pAssetName);

            if (texture.has_value())
            {
                context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
            }
        }

        const uint32_t textColor = GameplayUiSkin::Ivory;

        const auto submitSlotBorder =
            [&submitSolidQuad](
                const GameplayScreenRuntime::ResolvedHudLayoutElement &slotRect,
                float thickness,
                uint32_t colorAbgr)
            {
                submitSolidQuad(slotRect.x, slotRect.y, slotRect.width, thickness, colorAbgr);
                submitSolidQuad(
                    slotRect.x,
                    slotRect.y + slotRect.height - thickness,
                    slotRect.width,
                    thickness,
                    colorAbgr);
                submitSolidQuad(slotRect.x, slotRect.y, thickness, slotRect.height, colorAbgr);
                submitSolidQuad(
                    slotRect.x + slotRect.width - thickness,
                    slotRect.y,
                    thickness,
                    slotRect.height,
                    colorAbgr);
            };

        for (size_t index = 0; index < slotCount; ++index)
        {
            const std::string layoutId = "LloydsBeaconSlot" + std::to_string(index + 1);
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> slotRect = resolveLayout(layoutId);

            if (!slotRect.has_value())
            {
                continue;
            }

            const LloydBeacon *pBeacon =
                pCaster != nullptr && index < pCaster->lloydsBeacons.size() && pCaster->lloydsBeacons[index].has_value()
                    ? &*pCaster->lloydsBeacons[index]
                    : nullptr;

            if (pBeacon == nullptr && recallMode)
            {
                continue;
            }

            const float borderThickness = std::max(1.0f, slotRect->scale);
            const float previewInset = borderThickness;
            const float previewX = slotRect->x + previewInset;
            const float previewY = slotRect->y + previewInset;
            const float previewWidth = std::max(1.0f, slotRect->width - previewInset * 2.0f);
            const float previewHeight = std::max(1.0f, slotRect->height - previewInset * 2.0f);
            const bool hovered = context.isPointerInsideResolvedElement(*slotRect, mouseX, mouseY);
            submitSlotBorder(*slotRect, borderThickness, hovered ? GameplayUiSkin::Gold : slotBorderColor);
            submitSolidQuad(previewX, previewY, previewWidth, previewHeight, slotBackgroundColor);

            if (pBeacon != nullptr
                && pBeacon->previewWidth > 0
                && pBeacon->previewHeight > 0
                && !pBeacon->previewPixelsBgra.empty())
            {
                const std::string cacheName =
                    "__lloyds_beacon_preview_" + std::to_string(context.utilitySpellOverlayReadOnly().casterMemberIndex)
                    + "_" + std::to_string(index);
                const std::optional<GameplayScreenRuntime::HudTextureHandle> previewTexture =
                    context.gameplayUiRuntime().ensureDynamicHudTexture(
                        cacheName,
                        pBeacon->previewWidth,
                        pBeacon->previewHeight,
                        pBeacon->previewPixelsBgra);

                if (previewTexture && bgfx::isValid(previewTexture->textureHandle))
                {
                    context.submitHudTexturedQuad(
                        *previewTexture,
                        previewX,
                        previewY,
                        previewWidth,
                        previewHeight);
                }
            }
            else if (!recallMode)
            {
                renderLabel(
                    Engine::tr("Available"),
                    previewX,
                    previewY,
                    previewWidth,
                    previewHeight,
                    slotRect->scale,
                    "SPELL",
                    textColor,
                    UiLayoutManager::TextAlignX::Center,
                    UiLayoutManager::TextAlignY::Middle);
            }

            if (pBeacon == nullptr)
            {
                continue;
            }

            // Saved in English, as every stored text: shown in the language's words, as the beacon's page shows it.
            const std::string locationName =
                pBeacon->locationName.empty() ? pBeacon->mapName : Engine::localize(pBeacon->locationName);
            renderLabel(
                locationName,
                slotRect->x - 10.0f * slotRect->scale,
                slotRect->y - 20.0f * slotRect->scale,
                slotRect->width + 20.0f * slotRect->scale,
                18.0f * slotRect->scale,
                slotRect->scale,
                "SPELL",
                textColor,
                UiLayoutManager::TextAlignX::Center,
                UiLayoutManager::TextAlignY::Middle);
            renderLabel(
                formatUtilityDurationText(pBeacon->remainingSeconds),
                slotRect->x - 10.0f * slotRect->scale,
                slotRect->y + slotRect->height + 4.0f * slotRect->scale,
                slotRect->width + 20.0f * slotRect->scale,
                18.0f * slotRect->scale,
                slotRect->scale,
                "SPELL",
                textColor,
                UiLayoutManager::TextAlignX::Center,
                UiLayoutManager::TextAlignY::Middle);
        }

        return;
    }

    const UtilityOverlayRenderLayout layout = computeUtilityOverlayRenderLayout(width, height);
    const uint32_t screenShadeColor = makeAbgrColor(0, 0, 0, 144);
    const uint32_t panelColor = makeAbgrColor(18, 24, 32, 235);
    const uint32_t borderColor = makeAbgrColor(100, 134, 170, 255);
    const uint32_t titleColor = makeAbgrColor(255, 228, 176);
    const uint32_t textColor = makeAbgrColor(232, 236, 242);
    const uint32_t mutedColor = makeAbgrColor(150, 160, 174);
    const uint32_t rowColor = makeAbgrColor(34, 43, 57, 220);
    const uint32_t hoverRowColor = makeAbgrColor(52, 69, 92, 235);
    const uint32_t activeTabColor = makeAbgrColor(80, 112, 148, 255);
    const uint32_t inactiveTabColor = makeAbgrColor(42, 54, 70, 230);
    const uint32_t closeHoverColor = makeAbgrColor(128, 52, 52, 255);
    const float borderThickness = std::max(1.0f, std::round(2.0f * layout.scale));

    const auto submitSolidQuad =
        [&context](float x, float y, float quadWidth, float quadHeight, uint32_t abgr)
        {
            if (quadWidth <= 0.0f || quadHeight <= 0.0f)
            {
                return;
            }

            const std::string textureName = "__utility_overlay_solid_" + std::to_string(abgr);
            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded(textureName, abgr);

            if (texture.has_value())
            {
                context.submitHudTexturedQuad(*texture, x, y, quadWidth, quadHeight);
            }
        };
    const auto renderLabel =
        [&context](const std::string &text,
            float x,
            float y,
            float rectWidth,
            float rectHeight,
            float scale,
            const char *pFontName,
            uint32_t colorAbgr,
            UiLayoutManager::TextAlignX alignX,
            UiLayoutManager::TextAlignY alignY)
        {
            GameplayScreenRuntime::HudLayoutElement labelLayout = {};
            labelLayout.fontName = pFontName;
            labelLayout.textColorAbgr = colorAbgr;
            labelLayout.textAlignX = alignX;
            labelLayout.textAlignY = alignY;

            GameplayScreenRuntime::ResolvedHudLayoutElement labelRect = {};
            labelRect.x = x;
            labelRect.y = y;
            labelRect.width = rectWidth;
            labelRect.height = rectHeight;
            labelRect.scale = scale;
            context.renderLayoutLabel(labelLayout, labelRect, text);
        };

    submitSolidQuad(0.0f, 0.0f, static_cast<float>(width), static_cast<float>(height), screenShadeColor);
    submitSolidQuad(layout.panelX, layout.panelY, layout.panelWidth, layout.panelHeight, panelColor);
    submitSolidQuad(layout.panelX, layout.panelY, layout.panelWidth, borderThickness, borderColor);
    submitSolidQuad(layout.panelX, layout.panelY + layout.panelHeight - borderThickness, layout.panelWidth, borderThickness, borderColor);
    submitSolidQuad(layout.panelX, layout.panelY, borderThickness, layout.panelHeight, borderColor);
    submitSolidQuad(
        layout.panelX + layout.panelWidth - borderThickness,
        layout.panelY,
        borderThickness,
        layout.panelHeight,
        borderColor);

    const bool closeHovered =
        utilityOverlayPointInsideRect(mouseX, mouseY, layout.closeX, layout.closeY, layout.closeSize, layout.closeSize);
    submitSolidQuad(
        layout.closeX,
        layout.closeY,
        layout.closeSize,
        layout.closeSize,
        closeHovered ? closeHoverColor : inactiveTabColor);
    renderLabel(
        "X",
        layout.closeX,
        layout.closeY,
        layout.closeSize,
        layout.closeSize,
        layout.scale,
        "arrus",
        makeAbgrColor(255, 255, 255),
        UiLayoutManager::TextAlignX::Center,
        UiLayoutManager::TextAlignY::Middle);

    if (context.utilitySpellOverlayReadOnly().mode != GameplayUiController::UtilitySpellOverlayMode::LloydsBeacon)
    {
        return;
    }

    renderLabel(
        Engine::tr("Lloyd's Beacon"),
        layout.titleX,
        layout.titleY,
        layout.contentWidth,
        24.0f * layout.scale,
        layout.scale,
        "arrus",
        titleColor,
        UiLayoutManager::TextAlignX::Left,
        UiLayoutManager::TextAlignY::Top);

    const float tabY = layout.panelY + 48.0f * layout.scale;
    const float setTabX = layout.contentX;
    const float recallTabX = setTabX + layout.tabWidth + layout.tabGap;
    const bool setHovered =
        utilityOverlayPointInsideRect(mouseX, mouseY, setTabX, tabY, layout.tabWidth, layout.tabHeight);
    const bool recallHovered =
        utilityOverlayPointInsideRect(mouseX, mouseY, recallTabX, tabY, layout.tabWidth, layout.tabHeight);
    const bool recallMode = context.utilitySpellOverlayReadOnly().lloydRecallMode;

    submitSolidQuad(
        setTabX,
        tabY,
        layout.tabWidth,
        layout.tabHeight,
        !recallMode ? activeTabColor : (setHovered ? hoverRowColor : inactiveTabColor));
    submitSolidQuad(
        recallTabX,
        tabY,
        layout.tabWidth,
        layout.tabHeight,
        recallMode ? activeTabColor : (recallHovered ? hoverRowColor : inactiveTabColor));
    renderLabel(
        Engine::tr("Set"),
        setTabX,
        tabY,
        layout.tabWidth,
        layout.tabHeight,
        layout.scale,
        "Lucida",
        textColor,
        UiLayoutManager::TextAlignX::Center,
        UiLayoutManager::TextAlignY::Middle);
    renderLabel(
        Engine::tr("Recall"),
        recallTabX,
        tabY,
        layout.tabWidth,
        layout.tabHeight,
        layout.scale,
        "Lucida",
        textColor,
        UiLayoutManager::TextAlignX::Center,
        UiLayoutManager::TextAlignY::Middle);

    const Character *pCaster =
        context.partyReadOnly() != nullptr
            ? context.partyReadOnly()->member(context.utilitySpellOverlayReadOnly().casterMemberIndex)
            : nullptr;
    const size_t slotCount = utilityOverlayMaxLloydBeaconSlots(pCaster);

    for (size_t index = 0; index < slotCount; ++index)
    {
        const float rowY = layout.contentY + static_cast<float>(index) * (layout.rowHeight + layout.rowGap);
        const bool hovered =
            utilityOverlayPointInsideRect(mouseX, mouseY, layout.contentX, rowY, layout.contentWidth, layout.rowHeight);
        submitSolidQuad(
            layout.contentX,
            rowY,
            layout.contentWidth,
            layout.rowHeight,
            hovered ? hoverRowColor : rowColor);

        const float leftPadding = 12.0f * layout.scale;
        renderLabel(
            Engine::tr("Beacon {number}", {{"number", index + 1}}),
            layout.contentX + leftPadding,
            rowY + 2.0f * layout.scale,
            90.0f * layout.scale,
            layout.rowHeight - 4.0f * layout.scale,
            layout.scale,
            "Lucida",
            mutedColor,
            UiLayoutManager::TextAlignX::Left,
            UiLayoutManager::TextAlignY::Middle);

        std::string primaryText = Engine::tr("Available");
        std::string secondaryText = recallMode ? Engine::tr("Empty") : Engine::tr("Set beacon here");
        uint32_t primaryColor = textColor;
        uint32_t secondaryColor = mutedColor;

        if (pCaster != nullptr && pCaster->lloydsBeacons[index].has_value())
        {
            const LloydBeacon &beacon = *pCaster->lloydsBeacons[index];
            primaryText = beacon.locationName.empty() ? beacon.mapName : Engine::localize(beacon.locationName);
            secondaryText = Engine::tr("{duration} remaining",
                {{"duration", formatUtilityDurationText(beacon.remainingSeconds)}});
            primaryColor = textColor;
            secondaryColor = makeAbgrColor(122, 204, 136);
        }
        else if (recallMode)
        {
            primaryColor = mutedColor;
            secondaryColor = mutedColor;
        }

        renderLabel(
            primaryText,
            layout.contentX + 104.0f * layout.scale,
            rowY + 2.0f * layout.scale,
            layout.contentWidth - 116.0f * layout.scale,
            layout.rowHeight * 0.55f,
            layout.scale,
            "Lucida",
            primaryColor,
            UiLayoutManager::TextAlignX::Left,
            UiLayoutManager::TextAlignY::Middle);
        renderLabel(
            secondaryText,
            layout.contentX + 104.0f * layout.scale,
            rowY + layout.rowHeight * 0.45f,
            layout.contentWidth - 116.0f * layout.scale,
            layout.rowHeight * 0.45f,
            layout.scale,
            "Lucida",
            secondaryColor,
            UiLayoutManager::TextAlignX::Left,
            UiLayoutManager::TextAlignY::Middle);
    }
}

void GameplayPartyOverlayRenderer::renderSpellbookOverlay(GameplayScreenRuntime &context, int width, int height)
{
    if (!context.spellbookReadOnly().active
        || !context.hasHudRenderResources()
        || width <= 0
        || height <= 0)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("SpellbookRoot");

    if (pRootLayout == nullptr)
    {
        return;
    }

    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedRoot =
        context.resolveHudLayoutElement("SpellbookRoot", width, height, pRootLayout->width, pRootLayout->height);

    if (!resolvedRoot)
    {
        return;
    }

    const auto loadHudTexture =
        [&context](const std::string &textureName) -> std::optional<GameplayScreenRuntime::HudTextureHandle>
        {
            return context.gameplayUiRuntime().ensureHudTextureLoaded(textureName);
        };

    setupHudProjection(width, height);
    renderViewportParchmentSidePanels(context, width, height);

    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float mouseX = pointerInput.mouseX;
    const float mouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;

    const auto submitTexturedQuad =
        [&context](const GameplayScreenRuntime::HudTextureHandle &texture, float x, float y, float quadWidth, float quadHeight)
        {
            context.submitHudTexturedQuad(texture, x, y, quadWidth, quadHeight);
        };

    const auto renderLayoutPrimaryAsset =
        [&context, width, height, &loadHudTexture, &submitTexturedQuad](const std::string &layoutId)
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr || pLayout->primaryAsset.empty())
            {
                return;
            }

            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture = loadHudTexture(pLayout->primaryAsset);

            if (!texture)
            {
                return;
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                context.resolveHudLayoutElement(
                    layoutId,
                    width,
                    height,
                    pLayout->width > 0.0f ? pLayout->width : static_cast<float>(texture->width),
                    pLayout->height > 0.0f ? pLayout->height : static_cast<float>(texture->height));

            if (!resolved)
            {
                return;
            }

            submitTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
        };

    const GameplayUiController::SpellbookState &spellbook = context.spellbookReadOnly();
    const SpellbookSchoolUiDefinition *pSchoolDefinition = findSpellbookSchoolUiDefinition(spellbook.school);

    if (pSchoolDefinition == nullptr)
    {
        return;
    }

    // A class with its own spellbook look (MAW's Death Knight and Thief lines) draws its own page, tabs and spell
    // pictures; everything else is the standard book.
    const SpellbookSkin *pSkin = activeSpellbookSkin(context.partyReadOnly());
    const SpellbookSkinPage *pSkinPage = activeSpellbookSkinPage(context.partyReadOnly(), spellbook.school);
    const auto renderSkinAsset =
        [&resolvedRoot, &loadHudTexture, &submitTexturedQuad](const char *pAsset, const SpellbookSkinRect &rect)
        {
            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture = loadHudTexture(pAsset);

            if (texture)
            {
                const GameplayScreenRuntime::ResolvedHudLayoutElement screen =
                    spellbookSkinScreenRect(*resolvedRoot, rect);
                submitTexturedQuad(*texture, screen.x, screen.y, screen.width, screen.height);
            }
        };

    if (pSkinPage != nullptr)
    {
        renderSkinAsset(pSkinPage->pPageAsset, {0, 0, 640, 480});
    }
    else
    {
        renderLayoutPrimaryAsset(pSchoolDefinition->pPageLayoutId);
    }

    const std::vector<SpellbookSkinTab> skinTabs = pSkin != nullptr
        ? spellbookSkinTabs(*pSkin, [&context](SpellbookSchool school)
            {
                return context.activeMemberHasSpellbookSchool(school);
            })
        : std::vector<SpellbookSkinTab>();

    for (const SpellbookSkinTab &tab : skinTabs)
    {
        const bool isActive = tab.school == spellbook.school;
        // A skinned tab and spell are drawn by hand, not as interactive layouts: they are listed for a pad's D-pad
        // here.
        const GameplayScreenRuntime::ResolvedHudLayoutElement tabScreen =
            spellbookSkinScreenRect(*resolvedRoot, tab.rect);
        context.gameplayUiRuntime().addRenderedGamepadButton(
            tabScreen.x, tabScreen.y, tabScreen.width, tabScreen.height);

        if (tab.pPage != nullptr)
        {
            renderSkinAsset(isActive ? tab.pPage->pTabSelectedAsset : tab.pPage->pTabAsset, tab.rect);
            continue;
        }

        // Another school (a racial page): its standard tab art at the stacked place.
        const SpellbookSchoolUiDefinition *pDefinition = findSpellbookSchoolUiDefinition(tab.school);
        const GameplayScreenRuntime::HudLayoutElement *pLayout =
            pDefinition != nullptr ? context.findHudLayoutElement(pDefinition->pButtonLayoutId) : nullptr;

        if (pLayout != nullptr)
        {
            const std::string &asset =
                isActive && !pLayout->pressedAsset.empty() ? pLayout->pressedAsset : pLayout->primaryAsset;
            renderSkinAsset(asset.c_str(), tab.rect);
        }
    }

    // The standard book's tabs: the nine schools at their fixed places on the right with the racial pages stacked below
    // them, the later schools (Arcane, Summoning) on the left strip (spellbookStandardTabs); the button layouts give
    // the art.
    const std::vector<SpellbookSkinTab> standardTabs = skinTabs.empty()
        ? spellbookStandardTabs([&context](SpellbookSchool school)
            {
                return context.activeMemberHasSpellbookSchool(school);
            })
        : std::vector<SpellbookSkinTab>();

    for (const SpellbookSkinTab &tab : standardTabs)
    {
        const SpellbookSchoolUiDefinition *pDefinition = findSpellbookSchoolUiDefinition(tab.school);
        const GameplayScreenRuntime::HudLayoutElement *pLayout =
            pDefinition != nullptr ? context.findHudLayoutElement(pDefinition->pButtonLayoutId) : nullptr;

        if (pLayout == nullptr || pLayout->primaryAsset.empty())
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> defaultTexture =
            loadHudTexture(pLayout->primaryAsset);

        if (!defaultTexture)
        {
            continue;
        }

        const GameplayScreenRuntime::ResolvedHudLayoutElement resolved =
            spellbookSkinScreenRect(*resolvedRoot, tab.rect);
        const bool isActive = tab.school == spellbook.school;
        const std::string *pInteractiveAssetName = context.resolveInteractiveAssetName(
            *pLayout,
            resolved,
            mouseX,
            mouseY,
            isLeftMousePressed);
        const std::string *pSelectedAssetName =
            !pLayout->pressedAsset.empty()
                ? &pLayout->pressedAsset
                : (!pLayout->hoverAsset.empty() ? &pLayout->hoverAsset : &pLayout->primaryAsset);
        const std::string *pAssetName = isActive ? pSelectedAssetName : pInteractiveAssetName;
        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            pAssetName != nullptr ? loadHudTexture(*pAssetName) : defaultTexture;

        if (texture)
        {
            submitTexturedQuad(*texture, resolved.x, resolved.y, resolved.width, resolved.height);
        }
    }

    const auto renderInteractiveButton =
        [&context, width, height, mouseX, mouseY, isLeftMousePressed, &loadHudTexture, &submitTexturedQuad](
            const std::string &layoutId)
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr || pLayout->primaryAsset.empty())
            {
                return;
            }

            const std::optional<GameplayScreenRuntime::HudTextureHandle> defaultTexture =
                loadHudTexture(pLayout->primaryAsset);

            if (!defaultTexture)
            {
                return;
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                context.resolveHudLayoutElement(
                    layoutId,
                    width,
                    height,
                    pLayout->width > 0.0f ? pLayout->width : static_cast<float>(defaultTexture->width),
                    pLayout->height > 0.0f ? pLayout->height : static_cast<float>(defaultTexture->height));

            if (!resolved)
            {
                return;
            }

            const std::string *pAssetName = context.resolveInteractiveAssetName(
                *pLayout,
                *resolved,
                mouseX,
                mouseY,
                isLeftMousePressed);
            const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                pAssetName != nullptr ? loadHudTexture(*pAssetName) : defaultTexture;

            if (texture)
            {
                submitTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
            }
        };

    renderInteractiveButton("SpellbookCloseButton");
    renderInteractiveButton("SpellbookAttackCastButton");
    renderInteractiveButton("SpellbookQuickCastButton");
    renderInteractiveButton("SpellbookBattleOrdersButton");

    // A spell the active member cannot cast again yet (SpellCooldowns.h) darkens with its seconds left.
    const Party *pCooldownParty = context.partyReadOnly();
    const Character *pCooldownMember = pCooldownParty != nullptr ? pCooldownParty->activeMember() : nullptr;
    const GameplayObsidianPainter cooldownPainter(context, *resolvedRoot);

    if (pSkinPage != nullptr)
    {
        for (const SpellbookSkinSpell &spell : pSkinPage->spells)
        {
            if (!context.activeMemberKnowsSpell(spell.spellId))
            {
                continue;
            }

            const GameplayScreenRuntime::ResolvedHudLayoutElement spellScreen =
                spellbookSkinScreenRect(*resolvedRoot, spell.rect);
            context.gameplayUiRuntime().addRenderedGamepadButton(
                spellScreen.x, spellScreen.y, spellScreen.width, spellScreen.height);
            const bool isHighlighted = spellbook.selectedSpellId == spell.spellId
                || GameplayHudCommon::isPointerInsideResolvedElement(spellScreen, mouseX, mouseY);
            renderSkinAsset(isHighlighted ? spell.pHighlightedAsset : spell.pAsset, spell.rect);

            if (pCooldownMember != nullptr)
            {
                cooldownPainter.spellCooldown(*pCooldownMember, spell.spellId,
                    {spellScreen.x, spellScreen.y, spellScreen.width, spellScreen.height});
            }
        }
    }

    for (size_t i = 0; pSkinPage == nullptr && i < pSchoolDefinition->spellIds.size(); ++i)
    {
        const uint32_t spellId = spellbookPlaceSpellId(pSchoolDefinition->spellIds[i],
            [&context](uint32_t spell) { return context.activeMemberKnowsSpell(spell); });

        if (!context.activeMemberKnowsSpell(spellId))
        {
            continue;
        }

        const std::string layoutId = spellbookSpellLayoutIdForSpell(spellId);
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr)
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> defaultTexture =
            loadHudTexture(pLayout->primaryAsset);

        if (!defaultTexture)
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
            context.resolveHudLayoutElement(
                layoutId,
                width,
                height,
                pLayout->width > 0.0f ? pLayout->width : static_cast<float>(defaultTexture->width),
                pLayout->height > 0.0f ? pLayout->height : static_cast<float>(defaultTexture->height));

        if (!resolved)
        {
            continue;
        }

        const bool isSelected = spellbook.selectedSpellId == spellId;
        const std::string *pInteractiveAssetName = context.resolveInteractiveAssetName(
            *pLayout,
            *resolved,
            mouseX,
            mouseY,
            isLeftMousePressed);
        const std::string *pSelectedAssetName =
            !pLayout->pressedAsset.empty()
                ? &pLayout->pressedAsset
                : (!pLayout->hoverAsset.empty() ? &pLayout->hoverAsset : &pLayout->primaryAsset);
        const std::string *pAssetName = isSelected ? pSelectedAssetName : pInteractiveAssetName;
        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            pAssetName != nullptr ? loadHudTexture(*pAssetName) : defaultTexture;

        if (texture)
        {
            submitTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
        }

        if (pCooldownMember != nullptr)
        {
            cooldownPainter.spellCooldown(*pCooldownMember, spellId,
                {resolved->x, resolved->y, resolved->width, resolved->height});
        }
    }

    const Party *pParty = context.partyReadOnly();
    const Character *pActiveMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    const SpellEntry *pSelectedSpell =
        context.spellTable() != nullptr && spellbook.selectedSpellId != 0
            ? context.spellTable()->findById(static_cast<int>(spellbook.selectedSpellId))
            : nullptr;
    const bool hasSelectedSpell =
        pSelectedSpell != nullptr && context.activeMemberKnowsSpell(static_cast<uint32_t>(pSelectedSpell->id));

    const auto resolveSpellbookLayout =
        [&context, width, height](const char *pLayoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pLayoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            return context.resolveHudLayoutElement(pLayoutId, width, height, pLayout->width, pLayout->height);
        };

    const auto renderSpellbookTopLabel =
        [&context, &resolveSpellbookLayout](const char *pLayoutId, const std::string &text)
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pLayoutId);
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                resolveSpellbookLayout(pLayoutId);

            if (pLayout == nullptr || !resolved || text.empty())
            {
                return;
            }

            const std::optional<GameplayScreenRuntime::HudFontHandle> font = context.findHudFont(pLayout->fontName);

            if (!font)
            {
                context.renderLayoutLabel(*pLayout, *resolved, text);
                return;
            }

            float fontScale = resolved->scale * std::max(0.1f, pLayout->textScale);

            if (fontScale >= 1.0f)
            {
                fontScale = snappedHudFontScale(fontScale);
            }
            else
            {
                fontScale = std::max(0.5f, fontScale);
            }

            const float labelWidth = context.measureHudTextWidth(*font, text) * fontScale;
            const float labelHeight = static_cast<float>(font->fontHeight) * fontScale;
            float textX = resolved->x + pLayout->textPadX * resolved->scale;
            float textY = resolved->y + pLayout->textPadY * resolved->scale;

            switch (pLayout->textAlignX)
            {
                case UiLayoutManager::TextAlignX::Center:
                    textX = resolved->x + (resolved->width - labelWidth) * 0.5f + pLayout->textPadX * resolved->scale;
                    break;
                case UiLayoutManager::TextAlignX::Right:
                    textX = resolved->x + resolved->width - labelWidth + pLayout->textPadX * resolved->scale;
                    break;
                case UiLayoutManager::TextAlignX::Left:
                default:
                    break;
            }

            switch (pLayout->textAlignY)
            {
                case UiLayoutManager::TextAlignY::Middle:
                    textY = resolved->y + (resolved->height - labelHeight) * 0.5f + pLayout->textPadY * resolved->scale;
                    break;
                case UiLayoutManager::TextAlignY::Bottom:
                    textY = resolved->y + resolved->height - labelHeight + pLayout->textPadY * resolved->scale;
                    break;
                case UiLayoutManager::TextAlignY::Top:
                default:
                    break;
            }

            textX = std::round(textX);
            textY = std::round(textY);

            const uint32_t shadowColor = makeAbgrColor(255, 255, 255);
            const uint32_t textColor = makeAbgrColor(40, 24, 12);
            const GameplayHudFontLayer shadowLayer = context.hudFontMainLayer(*font, shadowColor);
            const GameplayHudFontLayer textLayer = context.hudFontMainLayer(*font, textColor);



            const float shadowOffset = std::max(1.0f, std::round(resolved->scale));
            context.renderHudFontLayer(*font, shadowLayer, text, textX + shadowOffset, textY + shadowOffset, fontScale);
            context.renderHudFontLayer(*font, textLayer, text, textX, textY, fontScale);
        };

    renderSpellbookTopLabel(
        "SpellbookSelectLabel",
        hasSelectedSpell && pActiveMember != nullptr
            ? Engine::tr("Select {spell}", {{"spell",
                Engine::localizeKnown(partySpellName(pParty, *pActiveMember, *pSelectedSpell))}})
            : std::string());
    renderSpellbookTopLabel(
        "SpellbookCasterName",
        pActiveMember != nullptr ? pActiveMember->name : std::string());
    GameplayBattleOrders::renderSpellMenu(context, width, height);
    GameplayBattleOrders::render(context, width, height);
}

void GameplayPartyOverlayRenderer::renderHeldInventoryItem(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::HeldInventoryItemState &heldItem = context.heldInventoryItem();

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    const GameplayInputFrame *pInput = context.currentGameplayInputFrame();
    if (context.currentHudScreenState() == GameplayHudScreenState::Gameplay
        || (pInput != nullptr && pInput->rightMouseButton.held))
    {
        return;
    }
#endif

    if (!heldItem.active
        || context.itemTable() == nullptr
        || !context.hasHudRenderResources()
        || width <= 0
        || height <= 0)
    {
        return;
    }

    const ItemDefinition *pItemDefinition = context.itemTable()->get(heldItem.item.objectDescriptionId);

    if (pItemDefinition == nullptr || pItemDefinition->iconName.empty())
    {
        return;
    }

    const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
        context.gameplayUiRuntime().ensureItemIconTextureLoaded(pItemDefinition->iconName);

    if (!texture)
    {
        return;
    }

    setupHudProjection(width, height);

    const GameplayUiViewportRect uiViewport = GameplayHudCommon::computeUiViewportRect(width, height);
    const float scale = std::min(
        std::min(uiViewport.width / HudReferenceWidth, uiViewport.height / HudReferenceHeight),
        MaxUiScale);
    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float mouseX = pointerInput.mouseX;
    const float mouseY = pointerInput.mouseY;
    // Over a bag of the compact view the item shrinks to that bag's size, as it would lie there.
    const float fraction = bagOverviewFractionAt(context, width, height, mouseX, mouseY);
    const float itemX = std::round(mouseX - heldItem.grabOffsetX * fraction);
    const float itemY = std::round(mouseY - heldItem.grabOffsetY * fraction);
    const float itemWidth =
        static_cast<float>(texture->width) * scale * fraction * pItemDefinition->inventoryDrawScale;
    const float itemHeight =
        static_cast<float>(texture->height) * scale * fraction * pItemDefinition->inventoryDrawScale;

    context.submitHudTexturedQuad(*texture, itemX, itemY, itemWidth, itemHeight);
    submitItemTintOverlay(
        context,
        *texture,
        itemX,
        itemY,
        itemWidth,
        itemHeight,
        false,
        itemTintColorAbgr(&heldItem.item, pItemDefinition, ItemTintContext::Held));
}

void GameplayPartyOverlayRenderer::renderItemInspectOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::ItemInspectOverlayState &overlay = context.itemInspectOverlayReadOnly();

    if (!overlay.active
        || context.itemTable() == nullptr
        || !context.hasHudRenderResources()
        || width <= 0
        || height <= 0)
    {
        return;
    }

    const ItemDefinition *pItemDefinition = context.itemTable()->get(overlay.objectDescriptionId);

    if (pItemDefinition == nullptr)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("ItemInspectRoot");

    if (pRootLayout == nullptr)
    {
        return;
    }

    const GameplayUiViewportRect uiViewport = GameplayHudCommon::computeUiViewportRect(width, height);
    const float baseScale = std::min(uiViewport.width / HudReferenceWidth, uiViewport.height / HudReferenceHeight);
    const float popupScale = std::clamp(baseScale, pRootLayout->minScale, pRootLayout->maxScale);
    const InventoryItem *pItemState = overlay.hasItemState ? &overlay.itemState : nullptr;
    InventoryItem defaultItemState = {};
    defaultItemState.objectDescriptionId = overlay.objectDescriptionId;
    defaultItemState.identified = true;
    const InventoryItem &resolvedItemState = pItemState != nullptr ? *pItemState : defaultItemState;
    const bool showBrokenOnly = pItemState != nullptr && pItemState->broken;
    const bool showUnidentifiedOnly =
        !showBrokenOnly
        && pItemState != nullptr
        && !pItemState->identified
        && ItemRuntime::requiresIdentification(*pItemDefinition);
    const ImplantDefinition *pInspectedImplant = context.itemTable()->implant(pItemDefinition->itemId);
    // An implant's name carries its stage (DECISIONS H-83).
    const std::string baseItemName = ItemRuntime::displayName(
        resolvedItemState,
        *pItemDefinition,
        context.standardItemEnchantTable(),
        context.specialItemEnchantTable());
    const std::string itemName = pInspectedImplant != nullptr
        ? Engine::tr("{item} {stage}", {{"item", baseItemName},
              {"stage", implantStageName(implantStage(*pInspectedImplant, resolvedItemState.implantKills,
                  boundGameRules().skills.implantEvolveFactor()))}})
        : baseItemName;
    const std::string itemType =
        showBrokenOnly || showUnidentifiedOnly
            ? std::string {}
            : resolveItemInspectTypeText(pItemState, *pItemDefinition);
    const Party *pViewerParty = context.partyReadOnly();
    const Character *pViewer = pViewerParty != nullptr ? pViewerParty->member(overlay.sourceMemberIndex) : nullptr;
    const ItemRules &itemRules = boundGameRules().items;
    const std::string itemDetail =
        showBrokenOnly || showUnidentifiedOnly
            ? std::string {}
            : resolveItemInspectDetailText(
                pItemState,
                *pItemDefinition,
                itemRules.baseStats(
                    *pItemDefinition, resolvedItemState.rulesetFields, pViewer != nullptr ? int(pViewer->level) : 1),
                context.mergedPotionSettingTable() != nullptr
                    ? context.mergedPotionSettingTable()->effects().find(pItemDefinition->itemId)
                    : nullptr);
    const std::string enchantDescription = boundGameRules().items.enchantDescription(
        resolvedItemState,
        *pItemDefinition,
        context.standardItemEnchantTable(),
        context.specialItemEnchantTable(),
        pViewer);
    std::string setDescription;

    if (!showBrokenOnly && !showUnidentifiedOnly && !pItemDefinition->setId.empty())
    {
        const auto foundSet = std::find_if(
            context.itemTable()->setBonuses().begin(),
            context.itemTable()->setBonuses().end(),
            [pItemDefinition](const ItemSetBonusDefinition &setBonus)
            {
                return setBonus.setId == pItemDefinition->setId;
            });

        if (foundSet != context.itemTable()->setBonuses().end())
        {
            const Party *pParty = context.partyReadOnly();
            const size_t equippedPieces = pParty != nullptr
                ? pParty->equippedItemSetPieceCount(overlay.sourceMemberIndex, foundSet->setId)
                : 0;
            const std::string setName = Engine::localize(itemSetDisplayName(foundSet->setId));
            const std::initializer_list<Engine::TextArgument> setArguments = {
                {"set", setName}, {"equipped", equippedPieces}, {"required", foundSet->requiredPieceCount}};
            setDescription = equippedPieces >= foundSet->requiredPieceCount
                ? Engine::tr("Set: {set} ({equipped}/{required}, active)", setArguments)
                : Engine::tr("Set: {set} ({equipped}/{required}, inactive)", setArguments);
        }
    }

    std::string itemSpecialDetail;
    // Lines the rules add (MAW: enchantments, legendary affix, attack speed, level required), each in its colour,
    // then the comparison with what the viewer wears.
    std::vector<ItemInspectLine> rulesetLines;
    size_t ownRulesetLineCount = 0;
    if (!showBrokenOnly && !showUnidentifiedOnly)
    {
        if (!enchantDescription.empty())
        {
            itemSpecialDetail = Engine::tr("Special: {enchantment}", {{"enchantment", enchantDescription}});
        }
        if (!setDescription.empty())
        {
            itemSpecialDetail += (itemSpecialDetail.empty() ? std::string {} : "\n") + setDescription;
        }

        // A Workshop mod fitted to it.
        if (const WorkshopModDefinition *pMod = resolvedItemState.workshopModId != 0
                ? context.itemTable()->workshopMod(resolvedItemState.workshopModId) : nullptr)
        {
            itemSpecialDetail += (itemSpecialDetail.empty() ? std::string {} : "\n")
                + Engine::tr("Mod: {mod}", {{"mod", Engine::localize(pMod->name)}});
        }

        rulesetLines = itemRules.inspectLines(
            resolvedItemState,
            *pItemDefinition,
            context.standardItemEnchantTable(),
            context.specialItemEnchantTable(),
            pViewer,
            GameplayHudOverlaySupport::showsCraftPreview(context));

        // Hesper's implants (DECISIONS H-91): the effect at its stage and the viewer's Implants, how it grows, stage
        // II's (dimmed until reached), the kills to it and the viewer's own Implants.
        if (const ImplantDefinition *pImplant = context.itemTable()->implant(pItemDefinition->itemId))
        {
            const CharacterSkill *pSkill = pViewer != nullptr ? pViewer->findSkill("Implants") : nullptr;
            const int effectLevel = pViewer != nullptr ? boundGameRules().skills.implantEffectLevel(*pViewer) : 0;
            const float evolveFactor = boundGameRules().skills.implantEvolveFactor();
            const uint32_t stage = implantStage(*pImplant, resolvedItemState.implantKills, evolveFactor);
            const size_t stageIndex = stage >= 2 ? 1 : 0;

            // Each part on one line: what it does now and how it grows (a cost grows downwards). Kept short: an implant
            // of three parts must still leave room for its description.
            for (const ImplantComponent &component : pImplant->components)
            {
                const ImplantShare &share = boundGameRules().skills.implantShare(component);
                const bool cost = share.basePercent[stageIndex] < 0.0f || share.perLevelPercent[stageIndex] < 0.0f;
                const std::string effect = implantEffectText(
                    component.effect, implantEffectPercent(share, stage, effectLevel), component.exceptStats);
                const std::string base = implantRateText(std::fabs(share.basePercent[stageIndex]));
                const std::string perLevel = implantRateText(std::fabs(share.perLevelPercent[stageIndex]));
                ItemInspectLine line;
                line.text = cost
                    ? Engine::tr("{effect} (-{base} % - {perLevel} % per level)",
                          {{"effect", effect}, {"base", base}, {"perLevel", perLevel}})
                    : Engine::tr("{effect} ({base} % + {perLevel} % per level)",
                          {{"effect", effect}, {"base", base}, {"perLevel", perLevel}});
                line.color = 0xe4c793;
                rulesetLines.push_back(line);
            }

            ItemInspectLine progress;
            progress.text = stage >= ImplantStageCount
                ? Engine::tr("Fully evolved")
                : Engine::tr("Kills: {kills} / {needed} to {stage}",
                    {{"kills", int64_t(resolvedItemState.implantKills)},
                        {"needed", int64_t(implantStageKills(*pImplant, stage + 1, evolveFactor))},
                        {"stage", implantStageName(stage + 1)}});
            progress.color = stage >= ImplantStageCount ? 0xe4c793 : 0xe5dcc7;
            rulesetLines.push_back(progress);

            // Stage II's parts, dimmed, on one line.
            if (stage < ImplantStageCount)
            {
                std::string effects;

                for (const ImplantComponent &component : pImplant->components)
                {
                    const ImplantShare &share = boundGameRules().skills.implantShare(component);
                    effects += (effects.empty() ? "" : "; ")
                        + implantEffectText(component.effect, implantEffectPercent(share, 2, effectLevel),
                            component.exceptStats);
                }

                ItemInspectLine next;
                next.text = Engine::tr("Stage II: {effect}", {{"effect", effects}});
                next.color = 0x8a8478;
                rulesetLines.push_back(next);
            }

            if (pSkill != nullptr)
            {
                ItemInspectLine own;
                own.text = Engine::tr("Your Implants: {level} (counts up to {cap})",
                    {{"level", int64_t(pSkill->level)}, {"cap", int64_t(ImplantEffectLevelCap)}});
                own.color = 0xe5dcc7;
                rulesetLines.push_back(own);
            }
        }

        ownRulesetLineCount = rulesetLines.size();

        if (pViewer != nullptr)
        {
            const std::vector<ItemInspectLine> comparison = itemRules.comparisonLines(
                *pViewerParty, overlay.sourceMemberIndex, resolvedItemState, *pItemDefinition);
            rulesetLines.insert(rulesetLines.end(), comparison.begin(), comparison.end());
        }
    }
    std::string itemDescription;
    if (!showBrokenOnly && !showUnidentifiedOnly)
    {
        if (const std::optional<std::string> text = itemRules.itemDescription(resolvedItemState, pViewer))
        {
            itemDescription = Engine::localizeKnown(*text);
        }
        else if (const auto book = InventoryItemUseRuntime::spellbookDescription(*pItemDefinition))
        {
            itemDescription = *book;
        }
        else
        {
            itemDescription = Engine::localizeKnown(pItemDefinition->notes);
        }
    }
    const std::string itemStatusText = showBrokenOnly
        ? Engine::tr("Broken item")
        : (showUnidentifiedOnly ? Engine::tr("Not identified") : std::string {});
    const bool showStatusOnly = !itemStatusText.empty();
    const bool showDuration =
        !showStatusOnly
        && pItemState != nullptr
        && pItemState->temporaryBonusRemainingSeconds > 0.0f
        && (pItemState->standardEnchantId != 0 || pItemState->specialEnchantId != 0);
    const bool showStolen =
        !showStatusOnly
        && pItemState != nullptr
        && pItemState->stolen;
    // The red tag beside the value reads Stolen, or else Hardened.
    const bool showHardened =
        !showStatusOnly
        && !showStolen
        && pItemState != nullptr
        && pItemState->hardened;
    const std::string durationText =
        showDuration ? formatItemInspectDuration(pItemState->temporaryBonusRemainingSeconds) : std::string {};
    // On a shop's buy screen an item is worth what the shop's prices start from (MAW's CalcItemValue on house screens
    // 2 and 95; Standard's is the item value).
    const GameplayUiController::HouseShopOverlayState &shop = context.houseShopOverlay();
    const bool shopBuyScreen = shop.active
        && (shop.mode == GameplayUiController::HouseShopMode::BuyStandard
            || shop.mode == GameplayUiController::HouseShopMode::BuySpecial
            || shop.mode == GameplayUiController::HouseShopMode::BuySpellbooks);
    const int resolvedItemValue =
        overlay.hasValueOverride ? overlay.valueOverride
        : shopBuyScreen
        ? itemRules.shopBuyValue(
              resolvedItemState, *pItemDefinition, context.standardItemEnchantTable(), context.specialItemEnchantTable())
        : ItemEnchantRuntime::itemInspectValue(
              resolvedItemState,
              *pItemDefinition,
              context.standardItemEnchantTable(),
              context.specialItemEnchantTable());
    const std::string itemValue = std::to_string(std::max(0, resolvedItemValue));
    const std::optional<GameplayScreenRuntime::HudTextureHandle> itemTexture =
        !pItemDefinition->iconName.empty()
            ? context.gameplayUiRuntime().ensureItemIconTextureLoaded(pItemDefinition->iconName)
            : std::nullopt;
    const std::optional<GameplayScreenRuntime::HudFontHandle> bodyFont = context.findHudFont("SMALLNUM");
    const GameplayScreenRuntime::HudFontHandle *pBodyFont = bodyFont ? &*bodyFont : nullptr;
    const float bodyLineHeight =
        pBodyFont != nullptr ? static_cast<float>(pBodyFont->fontHeight) * popupScale : 12.0f * popupScale;

    const GameplayScreenRuntime::HudLayoutElement *pPreviewLayout = context.findHudLayoutElement("ItemInspectPreviewImage");
    const GameplayScreenRuntime::HudLayoutElement *pTypeLayout = context.findHudLayoutElement("ItemInspectType");
    const GameplayScreenRuntime::HudLayoutElement *pDetailRowLayout = context.findHudLayoutElement("ItemInspectDetailRow");
    const GameplayScreenRuntime::HudLayoutElement *pDetailValueLayout = context.findHudLayoutElement("ItemInspectDetailValue");
    const GameplayScreenRuntime::HudLayoutElement *pDescriptionLayout = context.findHudLayoutElement("ItemInspectDescription");
    const GameplayScreenRuntime::HudLayoutElement *pValueLayout = context.findHudLayoutElement("ItemInspectValue");

    if (pPreviewLayout == nullptr
        || pTypeLayout == nullptr
        || pDetailRowLayout == nullptr
        || pDetailValueLayout == nullptr
        || pDescriptionLayout == nullptr
        || pValueLayout == nullptr)
    {
        return;
    }

    const float previewNativeWidth = itemTexture ? static_cast<float>(itemTexture->width) : pPreviewLayout->width;
    const float previewNativeHeight = itemTexture ? static_cast<float>(itemTexture->height) : pPreviewLayout->height;
    const float previewFit = previewNativeWidth > 0.0f && previewNativeHeight > 0.0f
        ? std::min({1.0f, pPreviewLayout->width / previewNativeWidth, pPreviewLayout->height / previewNativeHeight})
        : 0.0f;
    const float previewImageWidth = previewNativeWidth * previewFit * popupScale;
    const float previewImageHeight = previewNativeHeight * previewFit * popupScale;
    // A spellbook shows who in the party knows its spell under its picture.
    const std::vector<SpellbookKnowledge> bookKnowledge = pViewerParty != nullptr && !showStatusOnly
        ? InventoryItemUseRuntime::spellbookKnowledge(*pViewerParty, *pItemDefinition)
        : std::vector<SpellbookKnowledge>();
    static constexpr float BookKnowledgeGap = 4.0f;
    const float bookKnowledgeHeight = bookKnowledge.empty()
        ? 0.0f
        : (BookKnowledgeGap + SpellbookKnowledgeMarkers::plateHeight()) * popupScale;
    const GameplayScreenRuntime::ResolvedHudLayoutElement provisionalRoot = {
        0.0f,
        0.0f,
        pRootLayout->width * popupScale,
        pRootLayout->height * popupScale,
        popupScale
    };
    const GameplayScreenRuntime::ResolvedHudLayoutElement typeRectForSizing =
        GameplayHudCommon::resolveAttachedHudLayoutRect(
            pTypeLayout->attachTo,
            provisionalRoot,
            pTypeLayout->width * popupScale,
            pTypeLayout->height * popupScale,
            pTypeLayout->gapX,
            pTypeLayout->gapY,
            popupScale);
    const GameplayScreenRuntime::ResolvedHudLayoutElement descriptionRectForSizing =
        GameplayHudCommon::resolveAttachedHudLayoutRect(
            pDescriptionLayout->attachTo,
            provisionalRoot,
            pDescriptionLayout->width * popupScale,
            pDescriptionLayout->height * popupScale,
            pDescriptionLayout->gapX,
            pDescriptionLayout->gapY,
            popupScale);
    const float descriptionWidthScaled =
        std::max(0.0f, descriptionRectForSizing.width - std::abs(pDescriptionLayout->textPadX * popupScale) * 2.0f);
    const float descriptionWidth = std::max(0.0f, descriptionWidthScaled / std::max(1.0f, popupScale));
    const std::vector<std::string> descriptionLines =
        pBodyFont != nullptr
            ? context.wrapHudTextToWidth(*pBodyFont, itemDescription, descriptionWidth)
            : std::vector<std::string>{itemDescription};
    const bool showDetail = !itemDetail.empty();
    const bool showSpecialDetail = !itemSpecialDetail.empty() || !rulesetLines.empty();
    const float descriptionHeight =
        itemDescription.empty() || descriptionLines.empty() ? 0.0f : bodyLineHeight * static_cast<float>(descriptionLines.size());
    const float detailRowHeight = pDetailRowLayout->height * popupScale;
    const std::optional<GameplayScreenRuntime::HudFontHandle> detailFont =
        context.findHudFont(pDetailValueLayout->fontName);
    const GameplayScreenRuntime::HudFontHandle *pDetailFont = detailFont ? &*detailFont : nullptr;
    float detailFontScale = popupScale * std::max(0.1f, pDetailValueLayout->textScale);

    if (detailFontScale >= 1.0f)
    {
        detailFontScale = snappedHudFontScale(detailFontScale);
    }
    else
    {
        detailFontScale = std::max(0.5f, detailFontScale);
    }

    const float detailLineHeight =
        pDetailFont != nullptr ? static_cast<float>(pDetailFont->fontHeight) * detailFontScale : detailRowHeight;
    const float detailTextWidthScaled = std::max(
        0.0f,
        pDetailValueLayout->width * popupScale - std::abs(pDetailValueLayout->textPadX * popupScale) * 2.0f);
    const float detailTextWidth = std::max(0.0f, detailTextWidthScaled / std::max(0.1f, detailFontScale));
    // One drawn line; a part of it may have a colour of its own (MAW's stat names).
    struct SpecialDetailLine
    {
        std::string text;
        uint32_t colorAbgr = 0;
        size_t accentBegin = 0;
        size_t accentLength = 0;
        uint32_t accentAbgr = 0;
    };
    std::vector<SpecialDetailLine> specialDetailLines;
    const auto abgrFromRgb = [](uint32_t rgb)
    {
        return 0xff000000u | ((rgb & 0xffu) << 16) | (rgb & 0xff00u) | ((rgb >> 16) & 0xffu);
    };

    if (pDetailFont != nullptr)
    {
        // The rules' own lines, then the special, set and mod lines (Standard's "Special:"), then the comparison.
        const auto addSpecialDetail = [&]()
        {
            if (!itemSpecialDetail.empty())
            {
                for (const std::string &line :
                    context.wrapHudTextToWidth(*pDetailFont, itemSpecialDetail, detailTextWidth))
                {
                    specialDetailLines.push_back({line, pDetailValueLayout->textColorAbgr});
                }
            }
        };

        for (size_t index = 0; index < rulesetLines.size(); ++index)
        {
            if (index == ownRulesetLineCount)
            {
                addSpecialDetail();
            }

            const ItemInspectLine &rulesetLine = rulesetLines[index];
            const std::vector<std::string> wrapped =
                context.wrapHudTextToWidth(*pDetailFont, rulesetLine.text, detailTextWidth);

            for (const std::string &line : wrapped)
            {
                specialDetailLines.push_back({line, abgrFromRgb(rulesetLine.color)});
            }

            // The accent is drawn on a line that does not wrap.
            if (wrapped.size() == 1
                && rulesetLine.accentLength > 0
                && rulesetLine.accentBegin + rulesetLine.accentLength <= wrapped.front().size())
            {
                specialDetailLines.back().accentBegin = rulesetLine.accentBegin;
                specialDetailLines.back().accentLength = rulesetLine.accentLength;
                specialDetailLines.back().accentAbgr = abgrFromRgb(rulesetLine.accentColor);
            }
        }

        if (ownRulesetLineCount >= rulesetLines.size())
        {
            addSpecialDetail();
        }
    }
    else if (!itemSpecialDetail.empty())
    {
        specialDetailLines.push_back({itemSpecialDetail, pDetailValueLayout->textColorAbgr});
    }
    const float specialDetailHeight = showSpecialDetail
        ? std::max(
            detailRowHeight,
            detailLineHeight * static_cast<float>(std::max<size_t>(1, specialDetailLines.size())))
        : 0.0f;
    const float valueFontScale = resolvedLayoutFontScale(*pValueLayout, popupScale);
    const std::optional<GameplayScreenRuntime::HudFontHandle> valueFont =
        context.findHudFont(pValueLayout->fontName);
    const float valueLineHeight =
        valueFont ? static_cast<float>(valueFont->fontHeight) * valueFontScale : pValueLayout->height * popupScale;
    const float durationHeight = showDuration ? valueLineHeight : 0.0f;
    const int detailRowCount = (showDetail ? 1 : 0) + (showSpecialDetail ? 1 : 0);
    static constexpr float ItemInspectTypeToDetailGap = 3.0f;
    static constexpr float ItemInspectDetailToDescriptionGap = 8.0f;
    static constexpr float ItemInspectDescriptionToValueGap = 12.0f;
    static constexpr float ItemInspectBottomPadding = 16.0f;
    const float detailSectionHeight = detailRowCount > 0
        ? ItemInspectTypeToDetailGap * popupScale
            + (showDetail ? detailRowHeight : 0.0f)
            + (showSpecialDetail ? specialDetailHeight : 0.0f)
            + ItemInspectTypeToDetailGap * popupScale * static_cast<float>(detailRowCount - 1)
        : 0.0f;
    const float descriptionSectionHeight =
        descriptionHeight > 0.0f ? ItemInspectDetailToDescriptionGap * popupScale + descriptionHeight : 0.0f;
    const float previewContentHeight =
        typeRectForSizing.y + previewImageHeight + bookKnowledgeHeight + ItemInspectBottomPadding * popupScale;
    const float textContentHeight =
        typeRectForSizing.y
        + typeRectForSizing.height
        + detailSectionHeight
        + descriptionSectionHeight
        + ItemInspectDescriptionToValueGap * popupScale
        + durationHeight
        + pValueLayout->height * popupScale
        + ItemInspectBottomPadding * popupScale;
    // A broken or unidentified item shows only a red status line, in the band beside the icon below the title.
    GameplayScreenRuntime::HudLayoutElement statusLayout = *pTypeLayout;
    statusLayout.id = "ItemInspectStatus";
    statusLayout.fontName = "Arrus";
    statusLayout.textColorAbgr = 0xff0000ffu;
    statusLayout.textAlignX = UiLayoutManager::TextAlignX::Center;
    statusLayout.textAlignY = UiLayoutManager::TextAlignY::Middle;
    const std::optional<GameplayScreenRuntime::HudFontHandle> statusFont = context.findHudFont(statusLayout.fontName);
    const float statusHeight =
        statusFont
            ? static_cast<float>(statusFont->fontHeight) * resolvedLayoutFontScale(statusLayout, popupScale)
            : pTypeLayout->height * popupScale;
    const float statusContentHeight = typeRectForSizing.y + statusHeight + ItemInspectBottomPadding * popupScale;
    const float rootWidth = provisionalRoot.width;
    const float rootHeight = std::min(uiViewport.height - 8 * popupScale, std::max(
        previewContentHeight,
        showStatusOnly ? statusContentHeight : textContentHeight));
    const float popupGap = 12.0f * popupScale;
    float rootX = overlay.sourceX + overlay.sourceWidth + popupGap;

    if (rootX + rootWidth > uiViewport.x + uiViewport.width)
    {
        rootX = overlay.sourceX - rootWidth - popupGap;
    }

    rootX = std::clamp(rootX, uiViewport.x, uiViewport.x + uiViewport.width - rootWidth);
    float rootY = overlay.sourceY + (overlay.sourceHeight - rootHeight) * 0.5f;
    rootY = std::clamp(rootY, uiViewport.y, uiViewport.y + uiViewport.height - rootHeight);
    const GameplayScreenRuntime::ResolvedHudLayoutElement rootRect = {
        std::round(rootX),
        std::round(rootY),
        std::round(rootWidth),
        std::round(rootHeight),
        popupScale
    };

    setupHudProjection(width, height);

    const std::optional<GameplayScreenRuntime::HudTextureHandle> backgroundTexture =
        context.gameplayUiRuntime().ensureHudTextureLoaded(pRootLayout->primaryAsset);

    if (backgroundTexture)
    {
        GameplayUiSkin::renderPanel(context, rootRect);
    }

    std::function<std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>(const std::string &)> resolveItemInspectLayout =
        [&context,
         &rootRect,
         &resolveItemInspectLayout,
         previewImageWidth,
         previewImageHeight,
         popupScale](
            const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            const std::string normalizedLayoutId = toLowerCopy(layoutId);
            std::optional<GameplayScreenRuntime::HudTextureHandle> baseTexture;

            if ((pLayout->width <= 0.0f || pLayout->height <= 0.0f) && !pLayout->primaryAsset.empty())
            {
                baseTexture = context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);
            }

            float resolvedWidth =
                normalizedLayoutId == "iteminspectpreviewimage"
                    ? previewImageWidth
                    : (pLayout->width > 0.0f
                        ? pLayout->width * popupScale
                        : (baseTexture ? static_cast<float>(baseTexture->width) * popupScale : 0.0f));
            float resolvedHeight =
                normalizedLayoutId == "iteminspectpreviewimage"
                    ? previewImageHeight
                    : (pLayout->height > 0.0f
                        ? pLayout->height * popupScale
                        : (baseTexture ? static_cast<float>(baseTexture->height) * popupScale : 0.0f));

            if (normalizedLayoutId == "iteminspectcorner_topedge"
                || normalizedLayoutId == "iteminspectcorner_bottomedge")
            {
                resolvedWidth = rootRect.width;
            }

            if (normalizedLayoutId == "iteminspectcorner_leftedge"
                || normalizedLayoutId == "iteminspectcorner_rightedge")
            {
                resolvedHeight = rootRect.height;
            }

            if (pLayout->parentId.empty() || toLowerCopy(pLayout->parentId) == "iteminspectroot")
            {
                return GameplayHudCommon::resolveAttachedHudLayoutRect(
                    pLayout->attachTo,
                    rootRect,
                    resolvedWidth,
                    resolvedHeight,
                    pLayout->gapX,
                    pLayout->gapY,
                    popupScale);
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> parentRect =
                resolveItemInspectLayout(pLayout->parentId);

            if (!parentRect)
            {
                return std::nullopt;
            }

            return GameplayHudCommon::resolveAttachedHudLayoutRect(
                pLayout->attachTo,
                *parentRect,
                resolvedWidth,
                resolvedHeight,
                pLayout->gapX,
                pLayout->gapY,
                popupScale);
        };

    const auto isItemInspectRootDescendant =
        [&context](const GameplayScreenRuntime::HudLayoutElement &layout) -> bool
        {
            std::string currentLayoutId = layout.id;

            while (!currentLayoutId.empty())
            {
                if (toLowerCopy(currentLayoutId) == "iteminspectroot")
                {
                    return true;
                }

                const GameplayScreenRuntime::HudLayoutElement *pCurrentLayout =
                    context.findHudLayoutElement(currentLayoutId);

                if (pCurrentLayout == nullptr || pCurrentLayout->parentId.empty())
                {
                    break;
                }

                currentLayoutId = pCurrentLayout->parentId;
            }

            return false;
        };

    const std::vector<std::string> orderedItemInspectLayoutIds = context.sortedHudLayoutIdsForScreen("ItemInspect");

    for (const std::string &layoutId : orderedItemInspectLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr
            || !pLayout->visible
            || pLayout->primaryAsset.empty()
            || pLayout->primaryAsset.starts_with("obsidian_frame_")
            || toLowerCopy(pLayout->id) == "iteminspectroot"
            || toLowerCopy(pLayout->id) == "iteminspectpreviewimage"
            || (showStatusOnly && toLowerCopy(pLayout->id) == "iteminspectvaluedivider")
            || !isItemInspectRootDescendant(*pLayout))
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
            resolveItemInspectLayout(layoutId);

        if (!texture || !resolved || resolved->width <= 0.0f || resolved->height <= 0.0f)
        {
            continue;
        }

        context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
    }

    const auto renderSingleLine =
        [&context, &resolveItemInspectLayout](const char *pLayoutId, const std::string &text)
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pLayoutId);
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                resolveItemInspectLayout(pLayoutId);

            if (pLayout == nullptr || !resolved)
            {
                return;
            }

            context.renderLayoutLabel(*pLayout, *resolved, text);
        };

    const std::optional<uint32_t> nameColor = itemRules.nameColor(resolvedItemState);

    if (const GameplayScreenRuntime::HudLayoutElement *pNameLayout = context.findHudLayoutElement("ItemInspectName");
        nameColor && pNameLayout != nullptr && !showStatusOnly)
    {
        GameplayScreenRuntime::HudLayoutElement coloredName = *pNameLayout;
        coloredName.textColorAbgr = 0xff000000u | ((*nameColor & 0xffu) << 16) | (*nameColor & 0xff00u)
            | ((*nameColor >> 16) & 0xffu);

        if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> nameRect =
                resolveItemInspectLayout("ItemInspectName"))
        {
            context.renderLayoutLabel(coloredName, *nameRect, itemName);
        }
    }
    else
    {
        renderSingleLine("ItemInspectName", itemName);
    }

    std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> previewRect =
        resolveItemInspectLayout("ItemInspectPreviewImage");

    if (previewRect && itemTexture && itemTexture->width > 0 && itemTexture->height > 0)
    {
        previewRect->x += (pPreviewLayout->width * popupScale - previewRect->width) * 0.5f;
        const float previewTop = rootRect.y + typeRectForSizing.y;
        const float previewBottom = rootRect.y + rootRect.height - ItemInspectBottomPadding * popupScale;
        previewRect->y =
            std::round(previewTop + (previewBottom - previewTop - previewRect->height - bookKnowledgeHeight) * 0.5f);
        context.submitHudTexturedQuad(*itemTexture, previewRect->x, previewRect->y, previewRect->width, previewRect->height);
        SpellbookKnowledgeMarkers::render(context, bookKnowledge, previewRect->x + previewRect->width * 0.5f,
            previewRect->y + previewRect->height + BookKnowledgeGap * popupScale, popupScale);
    }

    if (showStatusOnly)
    {
        // Centred under the title, in the same vertical band as the icon.
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> nameRect =
            resolveItemInspectLayout("ItemInspectName");

        if (!nameRect)
        {
            return;
        }

        const float statusTop = rootRect.y + typeRectForSizing.y;
        const float statusBottom = rootRect.y + rootRect.height - ItemInspectBottomPadding * popupScale;
        const GameplayScreenRuntime::ResolvedHudLayoutElement statusRect = {
            nameRect->x,
            std::round(statusTop + (statusBottom - statusTop - statusHeight) * 0.5f),
            nameRect->width,
            statusHeight,
            popupScale
        };

        context.renderLayoutLabel(statusLayout, statusRect, itemStatusText);
        return;
    }

    renderSingleLine("ItemInspectType", Engine::tr("Type: {type}", {{"type", itemType}}));

    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> typeRect =
        resolveItemInspectLayout("ItemInspectType");
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> detailRowBaseRect =
        resolveItemInspectLayout("ItemInspectDetailRow");
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> descriptionBaseRect =
        resolveItemInspectLayout("ItemInspectDescription");
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> valueBaseRect =
        resolveItemInspectLayout("ItemInspectValue");

    if (showDetail && typeRect && detailRowBaseRect)
    {
        GameplayScreenRuntime::ResolvedHudLayoutElement detailRowRect = *detailRowBaseRect;
        detailRowRect.y = std::round(typeRect->y + typeRect->height + ItemInspectTypeToDetailGap * popupScale);
        const GameplayScreenRuntime::ResolvedHudLayoutElement detailValueRect =
            GameplayHudCommon::resolveAttachedHudLayoutRect(
                pDetailValueLayout->attachTo,
                detailRowRect,
                pDetailValueLayout->width * popupScale,
                pDetailValueLayout->height * popupScale,
                pDetailValueLayout->gapX,
                pDetailValueLayout->gapY,
                popupScale);
        context.renderLayoutLabel(*pDetailValueLayout, detailValueRect, itemDetail);
    }

    if (showSpecialDetail && typeRect && detailRowBaseRect)
    {
        GameplayScreenRuntime::ResolvedHudLayoutElement specialRowRect = *detailRowBaseRect;
        specialRowRect.y = std::round(
            typeRect->y
            + typeRect->height
            + ItemInspectTypeToDetailGap * popupScale
            + (showDetail ? detailRowHeight + ItemInspectTypeToDetailGap * popupScale : 0.0f));
        specialRowRect.height = std::round(specialDetailHeight);
        const GameplayScreenRuntime::ResolvedHudLayoutElement specialValueRect =
            GameplayHudCommon::resolveAttachedHudLayoutRect(
                pDetailValueLayout->attachTo,
                specialRowRect,
                pDetailValueLayout->width * popupScale,
                specialRowRect.height,
                pDetailValueLayout->gapX,
                pDetailValueLayout->gapY,
                popupScale);

        if (pDetailFont != nullptr && !specialDetailLines.empty())
        {
            const float totalSpecialTextHeight =
                detailLineHeight * static_cast<float>(std::max<size_t>(1, specialDetailLines.size()));
            float textX = std::round(specialValueRect.x + pDetailValueLayout->textPadX * popupScale);
            float textY = specialValueRect.y + pDetailValueLayout->textPadY * popupScale;

            switch (pDetailValueLayout->textAlignY)
            {
                case UiLayoutManager::TextAlignY::Top:
                    break;

                case UiLayoutManager::TextAlignY::Middle:
                    textY =
                        specialValueRect.y
                        + (specialValueRect.height - totalSpecialTextHeight) * 0.5f
                        + pDetailValueLayout->textPadY * popupScale;
                    break;

                case UiLayoutManager::TextAlignY::Bottom:
                    textY =
                        specialValueRect.y
                        + specialValueRect.height
                        - totalSpecialTextHeight
                        + pDetailValueLayout->textPadY * popupScale;
                    break;
            }

            textY = std::round(textY);

            for (const SpecialDetailLine &detailLine : specialDetailLines)
            {
                context.renderHudFontLayer(
                    *pDetailFont, pDetailFont->shadowLayer(), detailLine.text, textX, textY, detailFontScale);

                // Drawn in parts: before the accent, the accent in its colour, after it.
                const std::array<std::pair<std::string, uint32_t>, 3> parts = {{
                    {detailLine.text.substr(0, detailLine.accentBegin), detailLine.colorAbgr},
                    {detailLine.text.substr(detailLine.accentBegin, detailLine.accentLength), detailLine.accentAbgr},
                    {detailLine.text.substr(detailLine.accentBegin + detailLine.accentLength), detailLine.colorAbgr}}};
                float partX = textX;

                for (const auto &[part, colorAbgr] : parts)
                {
                    if (!part.empty())
                    {
                        const GameplayHudFontLayer coloredMainLayer = context.hudFontMainLayer(*pDetailFont, colorAbgr);
                        context.renderHudFontLayer(*pDetailFont, coloredMainLayer, part, partX, textY, detailFontScale);
                        partX += context.measureHudTextWidth(*pDetailFont, part) * detailFontScale;
                    }
                }

                textY += detailLineHeight;
            }
        }
        else
        {
            context.renderLayoutLabel(*pDetailValueLayout, specialValueRect, itemSpecialDetail);
        }
    }

    const float dynamicDescriptionY = typeRect
        ? std::round(
            typeRect->y
            + typeRect->height
            + detailSectionHeight
            + (descriptionHeight > 0.0f ? ItemInspectDetailToDescriptionGap * popupScale : 0.0f))
        : 0.0f;
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedDescription =
        descriptionBaseRect
            ? std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>(GameplayScreenRuntime::ResolvedHudLayoutElement{
                descriptionBaseRect->x,
                dynamicDescriptionY,
                descriptionBaseRect->width,
                descriptionBaseRect->height,
                descriptionBaseRect->scale})
            : std::nullopt;

    if (!itemDescription.empty() && pBodyFont != nullptr && resolvedDescription)
    {
        const GameplayHudFontLayer main =
            context.hudFontMainLayer(*pBodyFont, pDescriptionLayout->textColorAbgr);
        const float footerTop = rootRect.y + rootRect.height - 46 * popupScale - durationHeight;
        const GameplayResolvedHudLayoutElement clip = {resolvedDescription->x, resolvedDescription->y,
            resolvedDescription->width, std::max(0.0f, footerTop - resolvedDescription->y), popupScale};
        GameplayOverlayInteractionState &interaction = context.interactionState();
        if (interaction.itemInspectScrollItem != overlay.objectDescriptionId)
        {
            interaction.itemInspectScrollItem = overlay.objectDescriptionId;
            interaction.itemInspectScrollLines = 0;
        }
        const GameplayInputFrame *pInput = context.currentGameplayInputFrame();
        if (pInput != nullptr)
        {
            interaction.itemInspectScrollLines -= static_cast<int>(pInput->mouseWheelDelta * 3);
        }
        const int visible = std::max(1, static_cast<int>(clip.height / bodyLineHeight));
        interaction.itemInspectScrollLines = std::clamp(interaction.itemInspectScrollLines, 0,
            std::max(0, static_cast<int>(descriptionLines.size()) - visible));
        for (int i = 0; i < visible && i + interaction.itemInspectScrollLines < descriptionLines.size(); ++i)
        {
            const float y = clip.y + i * bodyLineHeight;
            const std::string &line = descriptionLines[i + interaction.itemInspectScrollLines];
            context.renderHudFontLayer(*pBodyFont, pBodyFont->shadowLayer(), line,
                clip.x, y, popupScale, &clip);
            context.renderHudFontLayer(*pBodyFont, main, line, clip.x, y, popupScale, &clip);
        }
    }

    if (valueBaseRect)
    {
        GameplayScreenRuntime::ResolvedHudLayoutElement valueRect = *valueBaseRect;
        const float anchoredValueY =
            rootRect.y + rootRect.height - ItemInspectBottomPadding * popupScale - valueRect.height;
        valueRect.y = std::round(anchoredValueY);
        if (showDuration)
        {
            GameplayScreenRuntime::ResolvedHudLayoutElement durationRect = valueRect;
            durationRect.y = std::round(valueRect.y - durationHeight);
            context.renderLayoutLabel(*pValueLayout, durationRect, durationText);
        }

        const std::string valueText = Engine::tr("Value: {value}", {{"value", itemValue}});
        context.renderLayoutLabel(*pValueLayout, valueRect, valueText);

        if ((showStolen || showHardened) && valueFont)
        {
            const float valueTextWidth =
                context.measureHudTextWidth(pValueLayout->fontName, valueText) * valueFontScale;
            const float tagX =
                std::round(valueRect.x + pValueLayout->textPadX * popupScale + valueTextWidth + 32.0f * popupScale);
            const float tagY = std::round(
                valueRect.y
                + (valueRect.height - static_cast<float>(valueFont->fontHeight) * valueFontScale) * 0.5f
                + pValueLayout->textPadY * popupScale);
            context.renderHudTextLine(
                pValueLayout->fontName,
                0xff0000ffu,
                showStolen ? Engine::tr("Stolen") : Engine::tr("Hardened"),
                tagX,
                tagY,
                valueFontScale);
        }
    }
}

void GameplayPartyOverlayRenderer::renderCharacterInspectOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::CharacterInspectOverlayState &overlay = context.characterInspectOverlayReadOnly();

    if (!overlay.active
        || !context.hasHudRenderResources()
        || width <= 0
        || height <= 0)
    {
        return;
    }

    if (overlay.classInfo)
    {
        GameplayClassInfoView::render(context, width, height);
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("CharacterInspectRoot");
    const GameplayScreenRuntime::HudLayoutElement *pTitleLayout = context.findHudLayoutElement("CharacterInspectTitle");
    const GameplayScreenRuntime::HudLayoutElement *pBodyLayout = context.findHudLayoutElement("CharacterInspectBody");
    const GameplayScreenRuntime::HudLayoutElement *pNormalLayout = context.findHudLayoutElement("CharacterInspectNormal");
    const GameplayScreenRuntime::HudLayoutElement *pExpertLayout = context.findHudLayoutElement("CharacterInspectExpert");
    const GameplayScreenRuntime::HudLayoutElement *pMasterLayout = context.findHudLayoutElement("CharacterInspectMaster");
    const GameplayScreenRuntime::HudLayoutElement *pGrandmasterLayout =
        context.findHudLayoutElement("CharacterInspectGrandmaster");
    const GameplayScreenRuntime::HudLayoutElement *pSkillBonusLayout =
        context.findHudLayoutElement("CharacterInspectSkillBonus");

    if (pRootLayout == nullptr
        || pTitleLayout == nullptr
        || pBodyLayout == nullptr
        || pNormalLayout == nullptr
        || pExpertLayout == nullptr
        || pMasterLayout == nullptr
        || pGrandmasterLayout == nullptr
        || pSkillBonusLayout == nullptr)
    {
        return;
    }

    const GameplayUiViewportRect uiViewport = GameplayHudCommon::computeUiViewportRect(width, height);
    const float baseScale = std::min(uiViewport.width / HudReferenceWidth, uiViewport.height / HudReferenceHeight);
    const float popupScale = std::clamp(baseScale, pRootLayout->minScale, pRootLayout->maxScale);
    const GameplayScreenRuntime::ResolvedHudLayoutElement provisionalRoot = {
        0.0f,
        0.0f,
        pRootLayout->width * popupScale,
        pRootLayout->height * popupScale,
        popupScale
    };
    const std::optional<GameplayScreenRuntime::HudFontHandle> bodyFont = context.findHudFont("SMALLNUM");
    const GameplayScreenRuntime::HudFontHandle *pBodyFont = bodyFont ? &*bodyFont : nullptr;
    const float bodyLineHeight =
        pBodyFont != nullptr ? static_cast<float>(pBodyFont->fontHeight) * popupScale : 12.0f * popupScale;
    const GameplayScreenRuntime::ResolvedHudLayoutElement bodyRectForSizing = GameplayHudCommon::resolveAttachedHudLayoutRect(
        pBodyLayout->attachTo,
        provisionalRoot,
        pBodyLayout->width * popupScale,
        pBodyLayout->height * popupScale,
        pBodyLayout->gapX,
        pBodyLayout->gapY,
        popupScale);
    const float bodyWidthScaled =
        std::max(0.0f, bodyRectForSizing.width - std::abs(pBodyLayout->textPadX * popupScale) * 2.0f);
    const float bodyWidth = std::max(0.0f, bodyWidthScaled / std::max(1.0f, popupScale));
    const std::vector<std::string> bodyLines =
        pBodyFont != nullptr
            ? context.wrapHudTextToWidth(*pBodyFont, overlay.body, bodyWidth)
            : std::vector<std::string>{overlay.body};
    const float bodyHeight = bodyLines.empty() ? bodyLineHeight : bodyLineHeight * static_cast<float>(bodyLines.size());
    const bool showNormal = overlay.normal.visible && !overlay.normal.text.empty();
    const bool showExpert = overlay.expert.visible && !overlay.expert.text.empty();
    const bool showMaster = overlay.master.visible && !overlay.master.text.empty();
    const bool showGrandmaster = overlay.grandmaster.visible && !overlay.grandmaster.text.empty();
    const bool showSkillBonus = overlay.skillBonus > 0;
    // The rules' footer (MAW's trainer hint) closes the popup in the body's font, colour codes and all.
    const std::vector<std::string> footerLines = overlay.footer.empty()
        ? std::vector<std::string>{}
        : pBodyFont != nullptr ? context.wrapHudTextToWidth(*pBodyFont, overlay.footer, bodyWidth)
                               : std::vector<std::string>{overlay.footer};
    const float footerHeight = bodyLineHeight * static_cast<float>(footerLines.size());
    static constexpr float CharacterInspectBodyToRowsGap = 10.0f;
    static constexpr float CharacterInspectRowGap = 2.0f;
    static constexpr float CharacterInspectSkillBonusGap = 10.0f;
    static constexpr float CharacterInspectBottomPadding = 15.0f;

    const auto resolveWrappedMasteryLines =
        [&context, popupScale](const GameplayScreenRuntime::HudLayoutElement &layout, const std::string &text) -> std::vector<std::string>
        {
            const std::optional<GameplayScreenRuntime::HudFontHandle> font = context.findHudFont(layout.fontName);
            const GameplayScreenRuntime::HudFontHandle *pFont = font ? &*font : nullptr;

            if (pFont == nullptr)
            {
                return {text};
            }

            const float maxWidthScaled =
                std::max(0.0f, layout.width * popupScale - std::abs(layout.textPadX * popupScale) * 2.0f);
            const float maxWidth = std::max(0.0f, maxWidthScaled / std::max(1.0f, popupScale));
            return context.wrapHudTextToWidth(*pFont, text, maxWidth);
        };

    const auto masteryRowHeight =
        [&context, popupScale](const GameplayScreenRuntime::HudLayoutElement &layout, const std::vector<std::string> &lines) -> float
        {
            const std::optional<GameplayScreenRuntime::HudFontHandle> font = context.findHudFont(layout.fontName);
            const GameplayScreenRuntime::HudFontHandle *pFont = font ? &*font : nullptr;
            const float lineHeight =
                pFont != nullptr ? static_cast<float>(pFont->fontHeight) * popupScale : layout.height * popupScale;
            return std::max(lineHeight, lineHeight * static_cast<float>(std::max<size_t>(1, lines.size())));
        };

    const std::vector<std::string> normalLines =
        showNormal ? resolveWrappedMasteryLines(*pNormalLayout, overlay.normal.text) : std::vector<std::string>{};
    const std::vector<std::string> expertLines =
        showExpert ? resolveWrappedMasteryLines(*pExpertLayout, overlay.expert.text) : std::vector<std::string>{};
    const std::vector<std::string> masterLines =
        showMaster ? resolveWrappedMasteryLines(*pMasterLayout, overlay.master.text) : std::vector<std::string>{};
    const std::vector<std::string> grandmasterLines =
        showGrandmaster
            ? resolveWrappedMasteryLines(*pGrandmasterLayout, overlay.grandmaster.text)
            : std::vector<std::string>{};
    const std::string skillBonusText =
        showSkillBonus ? Engine::tr("Skill bonus: +{bonus}", {{"bonus", overlay.skillBonus}}) : "";
    const std::vector<std::string> skillBonusLines =
        showSkillBonus ? resolveWrappedMasteryLines(*pSkillBonusLayout, skillBonusText) : std::vector<std::string>{};
    float masteryHeight = 0.0f;
    bool hasAnyMasteryRows = false;

    for (const auto &[showRow, pLayout, pLines] : {
             std::tuple<bool, const GameplayScreenRuntime::HudLayoutElement *, const std::vector<std::string> *>{
                 showNormal, pNormalLayout, &normalLines},
             std::tuple<bool, const GameplayScreenRuntime::HudLayoutElement *, const std::vector<std::string> *>{
                 showExpert, pExpertLayout, &expertLines},
             std::tuple<bool, const GameplayScreenRuntime::HudLayoutElement *, const std::vector<std::string> *>{
                 showMaster, pMasterLayout, &masterLines},
             std::tuple<bool, const GameplayScreenRuntime::HudLayoutElement *, const std::vector<std::string> *>{
                 showGrandmaster, pGrandmasterLayout, &grandmasterLines},
             std::tuple<bool, const GameplayScreenRuntime::HudLayoutElement *, const std::vector<std::string> *>{
                 showSkillBonus, pSkillBonusLayout, &skillBonusLines}})
    {
        if (!showRow)
        {
            continue;
        }

        if (hasAnyMasteryRows)
        {
            masteryHeight += (pLayout == pSkillBonusLayout
                ? CharacterInspectSkillBonusGap
                : CharacterInspectRowGap) * popupScale;
        }

        masteryHeight += masteryRowHeight(*pLayout, *pLines);
        hasAnyMasteryRows = true;
    }

    const float rootWidth = provisionalRoot.width;
    const float rootHeight =
        bodyRectForSizing.y
        + bodyHeight
        + (hasAnyMasteryRows ? CharacterInspectBodyToRowsGap * popupScale + masteryHeight : 0.0f)
        + (footerLines.empty() ? 0.0f
                               : (hasAnyMasteryRows ? CharacterInspectSkillBonusGap : CharacterInspectBodyToRowsGap)
                    * popupScale
                + footerHeight)
        + CharacterInspectBottomPadding * popupScale;
    const float popupGap = 12.0f * popupScale;
    float rootX = overlay.sourceX + overlay.sourceWidth + popupGap;

    if (rootX + rootWidth > uiViewport.x + uiViewport.width)
    {
        rootX = overlay.sourceX - rootWidth - popupGap;
    }

    rootX = std::clamp(rootX, uiViewport.x, uiViewport.x + uiViewport.width - rootWidth);
    float rootY = overlay.sourceY + (overlay.sourceHeight - rootHeight) * 0.5f;
    rootY = std::clamp(rootY, uiViewport.y, uiViewport.y + uiViewport.height - rootHeight);
    const GameplayScreenRuntime::ResolvedHudLayoutElement rootRect = {
        std::round(rootX),
        std::round(rootY),
        std::round(rootWidth),
        std::round(rootHeight),
        popupScale
    };

    setupHudProjection(width, height);

    const std::optional<GameplayScreenRuntime::HudTextureHandle> backgroundTexture =
        context.gameplayUiRuntime().ensureHudTextureLoaded(pRootLayout->primaryAsset);
    const GameplayScreenRuntime::HudTextureHandle *pBackgroundTexture =
        backgroundTexture ? &*backgroundTexture : nullptr;

    if (pBackgroundTexture != nullptr)
    {
        GameplayUiSkin::renderPanel(context, rootRect);
    }

    std::function<std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>(const std::string &)> resolveLayout;
    resolveLayout =
        [&context, &rootRect, popupScale, &resolveLayout](
            const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            float resolvedWidth = pLayout->width * popupScale;
            float resolvedHeight = pLayout->height * popupScale;
            const std::string normalizedLayoutId = toLowerCopy(layoutId);

            if ((pLayout->width <= 0.0f || pLayout->height <= 0.0f) && !pLayout->primaryAsset.empty())
            {
                const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                    context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);
                const GameplayScreenRuntime::HudTextureHandle *pTexture = texture ? &*texture : nullptr;

                if (pTexture != nullptr)
                {
                    if (pLayout->width <= 0.0f)
                    {
                        resolvedWidth = static_cast<float>(pTexture->width) * popupScale;
                    }

                    if (pLayout->height <= 0.0f)
                    {
                        resolvedHeight = static_cast<float>(pTexture->height) * popupScale;
                    }
                }
            }

            if (normalizedLayoutId == "characterinspectcorner_topedge"
                || normalizedLayoutId == "characterinspectcorner_bottomedge")
            {
                resolvedWidth = rootRect.width;
            }

            if (normalizedLayoutId == "characterinspectcorner_leftedge"
                || normalizedLayoutId == "characterinspectcorner_rightedge")
            {
                resolvedHeight = rootRect.height;
            }

            GameplayScreenRuntime::ResolvedHudLayoutElement parent = rootRect;

            if (!pLayout->parentId.empty() && toLowerCopy(pLayout->parentId) != "characterinspectroot")
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedParent =
                    resolveLayout(pLayout->parentId);

                if (resolvedParent)
                {
                    parent = *resolvedParent;
                }
            }

            return GameplayHudCommon::resolveAttachedHudLayoutRect(
                pLayout->attachTo,
                parent,
                resolvedWidth,
                resolvedHeight,
                pLayout->gapX,
                pLayout->gapY,
                popupScale);
        };

    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("CharacterInspect");

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr
            || !pLayout->visible
            || pLayout->primaryAsset.empty()
            || pLayout->primaryAsset.starts_with("obsidian_frame_")
            || toLowerCopy(pLayout->id) == "characterinspectroot")
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);
        const GameplayScreenRuntime::HudTextureHandle *pTexture = texture ? &*texture : nullptr;
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(layoutId);

        if (pTexture == nullptr || !resolved)
        {
            continue;
        }

        context.submitHudTexturedQuad(*pTexture, resolved->x, resolved->y, resolved->width, resolved->height);
    }

    const auto renderSingleLine =
        [&context, &resolveLayout](const char *pLayoutId, const std::string &text)
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pLayoutId);
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(pLayoutId);

            if (pLayout == nullptr || !resolved || text.empty())
            {
                return;
            }

            context.renderLayoutLabel(*pLayout, *resolved, text);
        };

    renderSingleLine("CharacterInspectTitle", overlay.title);

    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> bodyBaseRect = resolveLayout("CharacterInspectBody");

    if (bodyBaseRect && pBodyFont != nullptr)
    {
        const GameplayHudFontLayer coloredMainLayer =
            context.hudFontMainLayer(*pBodyFont, pBodyLayout->textColorAbgr);


        float textX = std::round(bodyBaseRect->x + pBodyLayout->textPadX * popupScale);
        float textY = std::round(bodyBaseRect->y + pBodyLayout->textPadY * popupScale);

        for (const std::string &line : bodyLines)
        {
            context.renderHudFontLayer(*pBodyFont, pBodyFont->shadowLayer(), line, textX, textY, popupScale);
            context.renderHudFontLayer(*pBodyFont, coloredMainLayer, line, textX, textY, popupScale);
            textY += bodyLineHeight;
        }

        const auto masteryColorForAvailability =
            [](int availability) -> uint32_t
            {
                switch (availability)
                {
                    case 0:
                        return 0xffffffffu;

                    case 1:
                        return GameplayUiSkin::Low;

                    case 2:
                        return GameplayUiSkin::Penalty;

                    default:
                        return 0xffffffffu;
                }
            };

        float nextRowY = std::round(bodyBaseRect->y + bodyHeight + CharacterInspectBodyToRowsGap * popupScale);
        const auto renderMasteryRow =
            [&context, popupScale, &masteryColorForAvailability](
                const GameplayScreenRuntime::HudLayoutElement &baseLayout,
                const GameplayScreenRuntime::ResolvedHudLayoutElement &baseResolved,
                float rowY,
                const GameplayUiController::CharacterInspectMasteryLine &line,
                const std::vector<std::string> &wrappedLines) -> float
            {
                if (!line.visible || line.text.empty())
                {
                    return rowY;
                }

                const std::optional<GameplayScreenRuntime::HudFontHandle> font =
                    context.findHudFont(baseLayout.fontName);
                const GameplayScreenRuntime::HudFontHandle *pFont = font ? &*font : nullptr;

                if (pFont == nullptr)
                {
                    return rowY;
                }

                const GameplayHudFontLayer coloredMainLayer =
                    context.hudFontMainLayer(*pFont, masteryColorForAvailability(line.availability));


                const float lineHeight = static_cast<float>(pFont->fontHeight) * popupScale;
                float textX = std::round(baseResolved.x + baseLayout.textPadX * popupScale);
                float textY = std::round(rowY + baseLayout.textPadY * popupScale);

                for (const std::string &wrappedLine : wrappedLines)
                {
                    context.renderHudFontLayer(*pFont, pFont->shadowLayer(), wrappedLine, textX, textY, popupScale);
                    context.renderHudFontLayer(*pFont, coloredMainLayer, wrappedLine, textX, textY, popupScale);
                    textY += lineHeight;
                }

                return rowY + lineHeight * static_cast<float>(std::max<size_t>(1, wrappedLines.size()));
            };

        const auto renderSkillBonusRow =
            [&context, popupScale](
                const GameplayScreenRuntime::HudLayoutElement &baseLayout,
                const GameplayScreenRuntime::ResolvedHudLayoutElement &baseResolved,
                float rowY,
                int skillBonus)
            {
                if (skillBonus <= 0)
                {
                    return;
                }

                const std::optional<GameplayScreenRuntime::HudFontHandle> font =
                    context.findHudFont(baseLayout.fontName);
                const GameplayScreenRuntime::HudFontHandle *pFont = font ? &*font : nullptr;

                if (pFont == nullptr)
                {
                    return;
                }

                const GameplayHudFontLayer labelLayer =
                    context.hudFontMainLayer(*pFont, baseLayout.textColorAbgr);
                const GameplayHudFontLayer bonusLayer =
                    context.hudFontMainLayer(*pFont, GameplayUiSkin::Bonus);



                // The label and the bonus are drawn in their own colours.
                const std::string label = Engine::tr("Skill bonus:") + " ";
                const std::string value = "+" + std::to_string(skillBonus);
                const float labelX = std::round(baseResolved.x + baseLayout.textPadX * popupScale);
                const float valueX = labelX + context.measureHudTextWidth(*pFont, label) * popupScale;
                const float textY = std::round(rowY + baseLayout.textPadY * popupScale);

                context.renderHudFontLayer(*pFont, pFont->shadowLayer(), label, labelX, textY, popupScale);
                context.renderHudFontLayer(*pFont, labelLayer, label, labelX, textY, popupScale);
                context.renderHudFontLayer(*pFont, pFont->shadowLayer(), value, valueX, textY, popupScale);
                context.renderHudFontLayer(*pFont, bonusLayer, value, valueX, textY, popupScale);
            };

        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> normalRect = resolveLayout("CharacterInspectNormal");
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> expertRect = resolveLayout("CharacterInspectExpert");
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> masterRect = resolveLayout("CharacterInspectMaster");
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> grandmasterRect =
            resolveLayout("CharacterInspectGrandmaster");
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> skillBonusRect =
            resolveLayout("CharacterInspectSkillBonus");

        if (normalRect)
        {
            nextRowY = renderMasteryRow(
                *pNormalLayout,
                *normalRect,
                nextRowY,
                overlay.normal,
                normalLines);

            if (showNormal && (showExpert || showMaster || showGrandmaster))
            {
                nextRowY += CharacterInspectRowGap * popupScale;
            }
        }

        if (expertRect)
        {
            nextRowY = renderMasteryRow(
                *pExpertLayout,
                *expertRect,
                nextRowY,
                overlay.expert,
                expertLines);

            if (showExpert && (showMaster || showGrandmaster))
            {
                nextRowY += CharacterInspectRowGap * popupScale;
            }
        }

        if (masterRect)
        {
            nextRowY = renderMasteryRow(
                *pMasterLayout,
                *masterRect,
                nextRowY,
                overlay.master,
                masterLines);

            if (showMaster && showGrandmaster)
            {
                nextRowY += CharacterInspectRowGap * popupScale;
            }
        }

        if (grandmasterRect)
        {
            nextRowY = renderMasteryRow(
                *pGrandmasterLayout,
                *grandmasterRect,
                nextRowY,
                overlay.grandmaster,
                grandmasterLines);
        }

        if (showSkillBonus && (showNormal || showExpert || showMaster || showGrandmaster))
        {
            nextRowY += CharacterInspectSkillBonusGap * popupScale;
        }

        if (skillBonusRect && showSkillBonus)
        {
            renderSkillBonusRow(*pSkillBonusLayout, *skillBonusRect, nextRowY, overlay.skillBonus);
        }

        if (!footerLines.empty())
        {
            if (showSkillBonus)
            {
                nextRowY += masteryRowHeight(*pSkillBonusLayout, skillBonusLines);
            }

            nextRowY += (hasAnyMasteryRows ? CharacterInspectSkillBonusGap : 0.0f) * popupScale;
            float footerY = std::round(nextRowY + pBodyLayout->textPadY * popupScale);

            for (const std::string &line : footerLines)
            {
                context.renderHudFontLayer(*pBodyFont, pBodyFont->shadowLayer(), line, textX, footerY, popupScale);
                context.renderHudFontLayer(*pBodyFont, coloredMainLayer, line, textX, footerY, popupScale);
                footerY += bodyLineHeight;
            }
        }
    }
}

void GameplayPartyOverlayRenderer::renderSpellInspectOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::SpellInspectOverlayState &overlay = context.spellInspectOverlayReadOnly();

    if (!overlay.active
        || !context.hasHudRenderResources()
        || width <= 0
        || height <= 0)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("SpellInspectRoot");
    const GameplayScreenRuntime::HudLayoutElement *pTitleLayout = context.findHudLayoutElement("SpellInspectTitle");
    const GameplayScreenRuntime::HudLayoutElement *pBodyLayout = context.findHudLayoutElement("SpellInspectBody");
    const GameplayScreenRuntime::HudLayoutElement *pNormalLayout = context.findHudLayoutElement("SpellInspectNormal");
    const GameplayScreenRuntime::HudLayoutElement *pExpertLayout = context.findHudLayoutElement("SpellInspectExpert");
    const GameplayScreenRuntime::HudLayoutElement *pMasterLayout = context.findHudLayoutElement("SpellInspectMaster");
    const GameplayScreenRuntime::HudLayoutElement *pGrandmasterLayout = context.findHudLayoutElement("SpellInspectGrandmaster");
    // The caster's damage, between the description and the mastery rows.
    const GameplayScreenRuntime::HudLayoutElement *pDamageLayout = context.findHudLayoutElement("SpellInspectDamage");

    if (pRootLayout == nullptr
        || pTitleLayout == nullptr
        || pBodyLayout == nullptr
        || pNormalLayout == nullptr
        || pExpertLayout == nullptr
        || pMasterLayout == nullptr
        || pGrandmasterLayout == nullptr)
    {
        return;
    }

    const GameplayUiViewportRect uiViewport = GameplayHudCommon::computeUiViewportRect(width, height);
    const float baseScale = std::min(uiViewport.width / HudReferenceWidth, uiViewport.height / HudReferenceHeight);
    const float popupScale = std::clamp(baseScale, pRootLayout->minScale, pRootLayout->maxScale);
    const GameplayScreenRuntime::ResolvedHudLayoutElement provisionalRoot = {
        0.0f,
        0.0f,
        pRootLayout->width * popupScale,
        pRootLayout->height * popupScale,
        popupScale
    };
    const std::optional<GameplayScreenRuntime::HudFontHandle> bodyFont = context.findHudFont("SMALLNUM");
    const GameplayScreenRuntime::HudFontHandle *pBodyFont = bodyFont ? &*bodyFont : nullptr;
    const float bodyLineHeight =
        pBodyFont != nullptr ? static_cast<float>(pBodyFont->fontHeight) * popupScale : 12.0f * popupScale;
    const GameplayScreenRuntime::ResolvedHudLayoutElement bodyRectForSizing = GameplayHudCommon::resolveAttachedHudLayoutRect(
        pBodyLayout->attachTo,
        provisionalRoot,
        pBodyLayout->width * popupScale,
        pBodyLayout->height * popupScale,
        pBodyLayout->gapX,
        pBodyLayout->gapY,
        popupScale);
    const float bodyWidthScaled =
        std::max(0.0f, bodyRectForSizing.width - std::abs(pBodyLayout->textPadX * popupScale) * 2.0f);
    const float bodyWidth = std::max(0.0f, bodyWidthScaled / std::max(1.0f, popupScale));
    const std::vector<std::string> bodyLines =
        pBodyFont != nullptr
            ? context.wrapHudTextToWidth(*pBodyFont, overlay.body, bodyWidth)
            : std::vector<std::string>{overlay.body};
    const float bodyHeight = bodyLines.empty() ? bodyLineHeight : bodyLineHeight * static_cast<float>(bodyLines.size());
    static constexpr float SpellInspectBodyToRowsGap = 10.0f;
    static constexpr float SpellInspectRowGap = 2.0f;
    static constexpr float SpellInspectDamageToRowsGap = 8.0f;
    static constexpr float SpellInspectBottomPadding = 15.0f;

    const auto resolveWrappedLines =
        [&context, popupScale](const GameplayScreenRuntime::HudLayoutElement &layout, const std::string &text) -> std::vector<std::string>
        {
            const std::optional<GameplayScreenRuntime::HudFontHandle> font = context.findHudFont(layout.fontName);
            const GameplayScreenRuntime::HudFontHandle *pFont = font ? &*font : nullptr;

            if (pFont == nullptr)
            {
                return {text};
            }

            const float maxWidthScaled =
                std::max(0.0f, layout.width * popupScale - std::abs(layout.textPadX * popupScale) * 2.0f);
            const float maxWidth = std::max(0.0f, maxWidthScaled / std::max(1.0f, popupScale));
            return context.wrapHudTextToWidth(*pFont, text, maxWidth);
        };

    const auto rowHeight =
        [&context, popupScale](const GameplayScreenRuntime::HudLayoutElement &layout, const std::vector<std::string> &lines) -> float
        {
            const std::optional<GameplayScreenRuntime::HudFontHandle> font = context.findHudFont(layout.fontName);
            const GameplayScreenRuntime::HudFontHandle *pFont = font ? &*font : nullptr;
            const float lineHeight =
                pFont != nullptr ? static_cast<float>(pFont->fontHeight) * popupScale : layout.height * popupScale;
            return std::max(lineHeight, lineHeight * static_cast<float>(std::max<size_t>(1, lines.size())));
        };

    const bool showNormal = !overlay.normal.empty();
    const bool showExpert = !overlay.expert.empty();
    const bool showMaster = !overlay.master.empty();
    const bool showGrandmaster = !overlay.grandmaster.empty();
    const std::vector<std::string> normalLines =
        showNormal ? resolveWrappedLines(*pNormalLayout, overlay.normal) : std::vector<std::string>{};
    const std::vector<std::string> expertLines =
        showExpert ? resolveWrappedLines(*pExpertLayout, overlay.expert) : std::vector<std::string>{};
    const std::vector<std::string> masterLines =
        showMaster ? resolveWrappedLines(*pMasterLayout, overlay.master) : std::vector<std::string>{};
    const std::vector<std::string> grandmasterLines =
        showGrandmaster ? resolveWrappedLines(*pGrandmasterLayout, overlay.grandmaster) : std::vector<std::string>{};
    // A spell with its own cooldown (spells.txt, SpellCooldowns.h) names it under the damage, and while it runs the
    // active member's seconds left, read each frame so they count down with the popup open.
    std::string cooldownText;
    const SpellEntry *pInspectedSpell =
        context.spellTable() != nullptr ? context.spellTable()->findById(int(overlay.spellId)) : nullptr;

    if (pInspectedSpell != nullptr && pInspectedSpell->cooldownSeconds > 0.0f)
    {
        const Party *pInspectParty = context.partyReadOnly();
        const Character *pInspectMember = pInspectParty != nullptr ? pInspectParty->activeMember() : nullptr;
        const float left = pInspectMember != nullptr ? spellCooldownRemaining(*pInspectMember, overlay.spellId) : 0.0f;
        const int64_t seconds = int64_t(std::lround(pInspectedSpell->cooldownSeconds));
        cooldownText = left > 0.0f
            ? Engine::tr("Cooldown: {seconds} s (ready again in {left} s)",
                  {{"seconds", seconds}, {"left", int64_t(std::ceil(left))}})
            : Engine::tr("Cooldown: {seconds} s", {{"seconds", seconds}});
    }

    const bool showDamage = pDamageLayout != nullptr && (!overlay.damage.empty() || !cooldownText.empty());
    std::vector<std::string> damageLines = showDamage && !overlay.damage.empty()
        ? resolveWrappedLines(*pDamageLayout, overlay.damage) : std::vector<std::string>{};

    if (showDamage && !cooldownText.empty())
    {
        for (const std::string &line : resolveWrappedLines(*pDamageLayout, cooldownText))
        {
            damageLines.push_back(line);
        }
    }
    float rowsHeight = showDamage ? rowHeight(*pDamageLayout, damageLines) : 0.0f;
    bool hasRows = showDamage;
    bool hasMasteryRows = false;

    for (const auto &[showRow, pLayout, pLines] : {
             std::tuple<bool, const GameplayScreenRuntime::HudLayoutElement *, const std::vector<std::string> *>{
                 showNormal, pNormalLayout, &normalLines},
             std::tuple<bool, const GameplayScreenRuntime::HudLayoutElement *, const std::vector<std::string> *>{
                 showExpert, pExpertLayout, &expertLines},
             std::tuple<bool, const GameplayScreenRuntime::HudLayoutElement *, const std::vector<std::string> *>{
                 showMaster, pMasterLayout, &masterLines},
             std::tuple<bool, const GameplayScreenRuntime::HudLayoutElement *, const std::vector<std::string> *>{
                 showGrandmaster, pGrandmasterLayout, &grandmasterLines}})
    {
        if (!showRow)
        {
            continue;
        }

        if (hasRows)
        {
            rowsHeight += (showDamage && !hasMasteryRows ? SpellInspectDamageToRowsGap : SpellInspectRowGap)
                * popupScale;
        }

        rowsHeight += rowHeight(*pLayout, *pLines);
        hasRows = true;
        hasMasteryRows = true;
    }

    const float rootWidth = provisionalRoot.width;
    const float rootHeight =
        bodyRectForSizing.y
        + bodyHeight
        + (hasRows ? SpellInspectBodyToRowsGap * popupScale + rowsHeight : 0.0f)
        + SpellInspectBottomPadding * popupScale;
    const float popupGap = 12.0f * popupScale;
    float rootX = overlay.sourceX + overlay.sourceWidth + popupGap;

    if (rootX + rootWidth > uiViewport.x + uiViewport.width)
    {
        rootX = overlay.sourceX - rootWidth - popupGap;
    }

    rootX = std::clamp(rootX, uiViewport.x, uiViewport.x + uiViewport.width - rootWidth);
    float rootY = overlay.sourceY + (overlay.sourceHeight - rootHeight) * 0.5f;
    rootY = std::clamp(rootY, uiViewport.y, uiViewport.y + uiViewport.height - rootHeight);
    const GameplayScreenRuntime::ResolvedHudLayoutElement rootRect = {
        std::round(rootX),
        std::round(rootY),
        std::round(rootWidth),
        std::round(rootHeight),
        popupScale
    };

    setupHudProjection(width, height);

    const std::optional<GameplayScreenRuntime::HudTextureHandle> backgroundTexture =
        context.gameplayUiRuntime().ensureHudTextureLoaded(pRootLayout->primaryAsset);
    const GameplayScreenRuntime::HudTextureHandle *pBackgroundTexture =
        backgroundTexture ? &*backgroundTexture : nullptr;

    if (pBackgroundTexture != nullptr)
    {
        GameplayUiSkin::renderPanel(context, rootRect);
    }

    std::function<std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>(const std::string &)> resolveLayout;
    resolveLayout =
        [&context, &rootRect, popupScale, &resolveLayout](
            const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            float resolvedWidth = pLayout->width * popupScale;
            float resolvedHeight = pLayout->height * popupScale;
            const std::string normalizedLayoutId = toLowerCopy(layoutId);

            if ((pLayout->width <= 0.0f || pLayout->height <= 0.0f) && !pLayout->primaryAsset.empty())
            {
                const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                    context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);
                const GameplayScreenRuntime::HudTextureHandle *pTexture = texture ? &*texture : nullptr;

                if (pTexture != nullptr)
                {
                    if (pLayout->width <= 0.0f)
                    {
                        resolvedWidth = static_cast<float>(pTexture->width) * popupScale;
                    }

                    if (pLayout->height <= 0.0f)
                    {
                        resolvedHeight = static_cast<float>(pTexture->height) * popupScale;
                    }
                }
            }

            if (normalizedLayoutId == "spellinspectcorner_topedge"
                || normalizedLayoutId == "spellinspectcorner_bottomedge")
            {
                resolvedWidth = rootRect.width;
            }

            if (normalizedLayoutId == "spellinspectcorner_leftedge"
                || normalizedLayoutId == "spellinspectcorner_rightedge")
            {
                resolvedHeight = rootRect.height;
            }

            GameplayScreenRuntime::ResolvedHudLayoutElement parent = rootRect;

            if (!pLayout->parentId.empty() && toLowerCopy(pLayout->parentId) != "spellinspectroot")
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedParent =
                    resolveLayout(pLayout->parentId);

                if (resolvedParent)
                {
                    parent = *resolvedParent;
                }
            }

            return GameplayHudCommon::resolveAttachedHudLayoutRect(
                pLayout->attachTo,
                parent,
                resolvedWidth,
                resolvedHeight,
                pLayout->gapX,
                pLayout->gapY,
                popupScale);
        };

    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("SpellInspect");

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr
            || !pLayout->visible
            || pLayout->primaryAsset.empty()
            || pLayout->primaryAsset.starts_with("obsidian_frame_")
            || toLowerCopy(pLayout->id) == "spellinspectroot")
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);
        const GameplayScreenRuntime::HudTextureHandle *pTexture = texture ? &*texture : nullptr;
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(layoutId);

        if (pTexture == nullptr || !resolved)
        {
            continue;
        }

        context.submitHudTexturedQuad(*pTexture, resolved->x, resolved->y, resolved->width, resolved->height);
    }

    const auto renderSingleLine =
        [&context, &resolveLayout](const char *pLayoutId, const std::string &text)
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pLayoutId);
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(pLayoutId);

            if (pLayout == nullptr || !resolved || text.empty())
            {
                return;
            }

            context.renderLayoutLabel(*pLayout, *resolved, text);
        };

    renderSingleLine("SpellInspectTitle", overlay.title);
    renderSingleLine("SpellInspectSchool", overlay.school);
    renderSingleLine("SpellInspectSpCostLabel", !overlay.hasManaCost ? ""
        : !overlay.costLabel.empty() ? overlay.costLabel : Engine::tr("SP Cost"));
    renderSingleLine("SpellInspectSpCostValue", !overlay.hasManaCost ? ""
        : !overlay.costText.empty() ? overlay.costText : std::to_string(overlay.manaCost));

    if (pBodyFont != nullptr)
    {
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> bodyBaseRect = resolveLayout("SpellInspectBody");

        if (bodyBaseRect)
        {
            const GameplayHudFontLayer coloredMainLayer =
                context.hudFontMainLayer(*pBodyFont, pBodyLayout->textColorAbgr);


            float textX = std::round(bodyBaseRect->x + pBodyLayout->textPadX * popupScale);
            float textY = std::round(bodyBaseRect->y + pBodyLayout->textPadY * popupScale);

            for (const std::string &line : bodyLines)
            {
                context.renderHudFontLayer(*pBodyFont, pBodyFont->shadowLayer(), line, textX, textY, popupScale);
                context.renderHudFontLayer(*pBodyFont, coloredMainLayer, line, textX, textY, popupScale);
                textY += bodyLineHeight;
            }

            const auto renderWrappedRow =
                [&context, popupScale](
                    const GameplayScreenRuntime::HudLayoutElement &layout,
                    const GameplayScreenRuntime::ResolvedHudLayoutElement &baseResolved,
                    float rowY,
                    const std::vector<std::string> &wrappedLines) -> float
                {
                    if (wrappedLines.empty())
                    {
                        return rowY;
                    }

                    const std::optional<GameplayScreenRuntime::HudFontHandle> font = context.findHudFont(layout.fontName);
                    const GameplayScreenRuntime::HudFontHandle *pFont = font ? &*font : nullptr;

                    if (pFont == nullptr)
                    {
                        return rowY;
                    }

                    const GameplayHudFontLayer coloredMainLayer =
                        context.hudFontMainLayer(*pFont, layout.textColorAbgr);


                    const float lineHeight = static_cast<float>(pFont->fontHeight) * popupScale;
                    float textX = std::round(baseResolved.x + layout.textPadX * popupScale);
                    float textY = std::round(rowY + layout.textPadY * popupScale);

                    for (const std::string &wrappedLine : wrappedLines)
                    {
                        context.renderHudFontLayer(*pFont, pFont->shadowLayer(), wrappedLine, textX, textY, popupScale);
                        context.renderHudFontLayer(*pFont, coloredMainLayer, wrappedLine, textX, textY, popupScale);
                        textY += lineHeight;
                    }

                    return rowY + lineHeight * static_cast<float>(std::max<size_t>(1, wrappedLines.size()));
                };

            float nextRowY = std::round(bodyBaseRect->y + bodyHeight + SpellInspectBodyToRowsGap * popupScale);

            if (showDamage)
            {
                if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> damageRect =
                        resolveLayout("SpellInspectDamage"))
                {
                    nextRowY = renderWrappedRow(*pDamageLayout, *damageRect, nextRowY, damageLines)
                        + SpellInspectDamageToRowsGap * popupScale;
                }
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> normalRect = resolveLayout("SpellInspectNormal");
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> expertRect = resolveLayout("SpellInspectExpert");
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> masterRect = resolveLayout("SpellInspectMaster");
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> grandmasterRect =
                resolveLayout("SpellInspectGrandmaster");

            if (normalRect)
            {
                nextRowY = renderWrappedRow(*pNormalLayout, *normalRect, nextRowY, normalLines);

                if (showNormal)
                {
                    nextRowY += SpellInspectRowGap * popupScale;
                }
            }

            if (expertRect)
            {
                nextRowY = renderWrappedRow(*pExpertLayout, *expertRect, nextRowY, expertLines);

                if (showExpert)
                {
                    nextRowY += SpellInspectRowGap * popupScale;
                }
            }

            if (masterRect)
            {
                nextRowY = renderWrappedRow(*pMasterLayout, *masterRect, nextRowY, masterLines);

                if (showMaster)
                {
                    nextRowY += SpellInspectRowGap * popupScale;
                }
            }

            if (grandmasterRect)
            {
                renderWrappedRow(*pGrandmasterLayout, *grandmasterRect, nextRowY, grandmasterLines);
            }
        }
    }
}

void GameplayPartyOverlayRenderer::renderReadableScrollOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::ReadableScrollOverlayState &overlay = context.readableScrollOverlayReadOnly();

    if (!overlay.active
        || !context.hasHudRenderResources()
        || width <= 0
        || height <= 0)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("SpellInspectRoot");
    const GameplayScreenRuntime::HudLayoutElement *pTitleLayout = context.findHudLayoutElement("ReadableScrollTitle");
    const GameplayScreenRuntime::HudLayoutElement *pBodyLayout = context.findHudLayoutElement("ReadableScrollBody");

    if (pRootLayout == nullptr || pTitleLayout == nullptr || pBodyLayout == nullptr)
    {
        return;
    }

    const GameplayUiViewportRect uiViewport = GameplayHudCommon::computeUiViewportRect(width, height);
    const float baseScale = std::min(uiViewport.width / HudReferenceWidth, uiViewport.height / HudReferenceHeight);
    const float popupScale = std::clamp(baseScale, pRootLayout->minScale, pRootLayout->maxScale);
    const GameplayScreenRuntime::ResolvedHudLayoutElement provisionalRoot = {
        0.0f,
        0.0f,
        pRootLayout->width * popupScale,
        pRootLayout->height * popupScale,
        popupScale
    };
    const std::optional<GameplayScreenRuntime::HudFontHandle> bodyFont = context.findHudFont(pBodyLayout->fontName);
    const GameplayScreenRuntime::HudFontHandle *pBodyFont = bodyFont ? &*bodyFont : nullptr;
    const GameplayScreenRuntime::ResolvedHudLayoutElement bodyRectForSizing = GameplayHudCommon::resolveAttachedHudLayoutRect(
        pBodyLayout->attachTo,
        provisionalRoot,
        pBodyLayout->width * popupScale,
        pBodyLayout->height * popupScale,
        pBodyLayout->gapX,
        pBodyLayout->gapY,
        popupScale);
    const float bodyWidthScaled =
        std::max(0.0f, bodyRectForSizing.width - std::abs(pBodyLayout->textPadX * popupScale) * 2.0f);
    static constexpr float ReadableScrollBottomPadding = 15.0f;
    static constexpr float ReadableScrollMinimumFontScaleFactor = 0.6f;
    const float maxRootHeight = uiViewport.height - 8.0f * popupScale;
    float bodyFontScale = resolvedLayoutFontScale(*pBodyLayout, popupScale);
    float bodyLineHeight = 0.0f;
    std::vector<std::string> bodyLines;

    // Long letters shrink their text until the popup fits on screen, down to a readable minimum.
    while (true)
    {
        bodyLineHeight = pBodyFont != nullptr
            ? static_cast<float>(pBodyFont->fontHeight) * bodyFontScale
            : 12.0f * bodyFontScale;
        bodyLines = pBodyFont != nullptr
            ? context.wrapHudTextToWidth(*pBodyFont, overlay.body, bodyWidthScaled / std::max(0.1f, bodyFontScale))
            : std::vector<std::string>{overlay.body};
        const float contentHeight = bodyRectForSizing.y
            + bodyLineHeight * static_cast<float>(std::max<size_t>(1, bodyLines.size()))
            + ReadableScrollBottomPadding * popupScale;
        const float shrunkFontScale = bodyFontScale * 0.9f;

        if (contentHeight <= maxRootHeight
            || shrunkFontScale < ReadableScrollMinimumFontScaleFactor * popupScale)
        {
            break;
        }

        bodyFontScale = shrunkFontScale;
    }

    const float bodyHeight = bodyLineHeight * static_cast<float>(std::max<size_t>(1, bodyLines.size()));
    const float rootWidth = provisionalRoot.width;
    const float rootHeight =
        std::min(maxRootHeight, bodyRectForSizing.y + bodyHeight + ReadableScrollBottomPadding * popupScale);
    const float rootX = std::round(uiViewport.x + (uiViewport.width - rootWidth) * 0.5f);
    const float rootY = std::round(uiViewport.y + (uiViewport.height - rootHeight) * 0.5f);
    const GameplayScreenRuntime::ResolvedHudLayoutElement rootRect = {rootX, rootY, rootWidth, rootHeight, popupScale};

    setupHudProjection(width, height);

    const std::optional<GameplayScreenRuntime::HudTextureHandle> backgroundTexture =
        context.gameplayUiRuntime().ensureHudTextureLoaded(pRootLayout->primaryAsset);

    if (backgroundTexture)
    {
        GameplayUiSkin::renderPanel(context, rootRect);
    }

    std::function<std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>(const std::string &)> resolveLayout;
    resolveLayout =
        [&context, &rootRect, popupScale, &resolveLayout](
            const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            float resolvedWidth = pLayout->width * popupScale;
            float resolvedHeight = pLayout->height * popupScale;
            const std::string normalizedLayoutId = toLowerCopy(layoutId);

            if ((pLayout->width <= 0.0f || pLayout->height <= 0.0f) && !pLayout->primaryAsset.empty())
            {
                const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                    context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);

                if (texture)
                {
                    if (pLayout->width <= 0.0f)
                    {
                        resolvedWidth = static_cast<float>(texture->width) * popupScale;
                    }

                    if (pLayout->height <= 0.0f)
                    {
                        resolvedHeight = static_cast<float>(texture->height) * popupScale;
                    }
                }
            }

            if (normalizedLayoutId == "spellinspectcorner_topedge"
                || normalizedLayoutId == "spellinspectcorner_bottomedge")
            {
                resolvedWidth = rootRect.width;
            }

            if (normalizedLayoutId == "spellinspectcorner_leftedge"
                || normalizedLayoutId == "spellinspectcorner_rightedge")
            {
                resolvedHeight = rootRect.height;
            }

            GameplayScreenRuntime::ResolvedHudLayoutElement parent = rootRect;

            if (!pLayout->parentId.empty() && toLowerCopy(pLayout->parentId) != "spellinspectroot")
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedParent =
                    resolveLayout(pLayout->parentId);

                if (resolvedParent)
                {
                    parent = *resolvedParent;
                }
            }

            return GameplayHudCommon::resolveAttachedHudLayoutRect(
                pLayout->attachTo,
                parent,
                resolvedWidth,
                resolvedHeight,
                pLayout->gapX,
                pLayout->gapY,
                popupScale);
        };

    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("SpellInspect");

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr
            || !pLayout->visible
            || pLayout->primaryAsset.empty()
            || pLayout->primaryAsset.starts_with("obsidian_frame_")
            || toLowerCopy(pLayout->id) == "spellinspectroot")
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(layoutId);

        if (!texture || !resolved)
        {
            continue;
        }

        context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
    }

    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> titleRect = resolveLayout("ReadableScrollTitle");

    if (titleRect)
    {
        context.renderLayoutLabel(*pTitleLayout, *titleRect, overlay.title);
    }

    if (pBodyFont == nullptr)
    {
        return;
    }

    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> bodyBaseRect = resolveLayout("ReadableScrollBody");

    if (!bodyBaseRect)
    {
        return;
    }

    const GameplayHudFontLayer coloredMainLayer =
        context.hudFontMainLayer(*pBodyFont, pBodyLayout->textColorAbgr);

    const float textX = std::round(bodyBaseRect->x + pBodyLayout->textPadX * popupScale);
    float textY = std::round(bodyBaseRect->y + pBodyLayout->textPadY * popupScale);
    const float textBottom = rootRect.y + rootRect.height - ReadableScrollBottomPadding * popupScale;

    for (const std::string &line : bodyLines)
    {
        if (textY + bodyLineHeight > textBottom + 0.5f * bodyLineHeight)
        {
            break;
        }

        context.renderHudFontLayer(*pBodyFont, pBodyFont->shadowLayer(), line, textX, textY, bodyFontScale);
        context.renderHudFontLayer(*pBodyFont, coloredMainLayer, line, textX, textY, bodyFontScale);
        textY += bodyLineHeight;
    }
}

namespace
{
// The buff inspect popup's frame, title and wrapped body; with a meter (a world object's hit points), a health bar
// under the body.
void renderTitledInspectPopup(GameplayScreenRuntime &context, int width, int height,
    const GameplayUiController::BuffInspectOverlayState &overlay, std::optional<float> meterFraction)
{
    if (!overlay.active
        || !context.hasHudRenderResources()
        || width <= 0
        || height <= 0)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("BuffInspectRoot");
    const GameplayScreenRuntime::HudLayoutElement *pTitleLayout = context.findHudLayoutElement("BuffInspectTitle");
    const GameplayScreenRuntime::HudLayoutElement *pBodyLayout = context.findHudLayoutElement("BuffInspectBody");

    if (pRootLayout == nullptr || pTitleLayout == nullptr || pBodyLayout == nullptr)
    {
        return;
    }

    const GameplayUiViewportRect uiViewport = GameplayHudCommon::computeUiViewportRect(width, height);
    const float baseScale = std::min(uiViewport.width / HudReferenceWidth, uiViewport.height / HudReferenceHeight);
    const float popupScale = std::clamp(baseScale, pRootLayout->minScale, pRootLayout->maxScale);
    const GameplayScreenRuntime::ResolvedHudLayoutElement provisionalRoot = {
        0.0f,
        0.0f,
        pRootLayout->width * popupScale,
        pRootLayout->height * popupScale,
        popupScale
    };
    const std::optional<GameplayScreenRuntime::HudFontHandle> bodyFont = context.findHudFont("SMALLNUM");
    const GameplayScreenRuntime::HudFontHandle *pBodyFont = bodyFont ? &*bodyFont : nullptr;
    const float bodyLineHeight =
        pBodyFont != nullptr ? static_cast<float>(pBodyFont->fontHeight) * popupScale : 12.0f * popupScale;
    const GameplayScreenRuntime::ResolvedHudLayoutElement bodyRectForSizing = GameplayHudCommon::resolveAttachedHudLayoutRect(
        pBodyLayout->attachTo,
        provisionalRoot,
        pBodyLayout->width * popupScale,
        pBodyLayout->height * popupScale,
        pBodyLayout->gapX,
        pBodyLayout->gapY,
        popupScale);
    const float bodyWidthScaled =
        std::max(0.0f, bodyRectForSizing.width - std::abs(pBodyLayout->textPadX * popupScale) * 2.0f);
    const float bodyWidth = std::max(0.0f, bodyWidthScaled / std::max(1.0f, popupScale));
    const std::vector<std::string> bodyLines =
        pBodyFont != nullptr
            ? context.wrapHudTextToWidth(*pBodyFont, overlay.body, bodyWidth)
            : std::vector<std::string>{overlay.body};
    const float bodyHeight = bodyLines.empty() ? bodyLineHeight : bodyLineHeight * static_cast<float>(bodyLines.size());
    static constexpr float BuffInspectBottomPadding = 14.0f;
    static constexpr float MeterGap = 6.0f;
    static constexpr float MeterHeight = 10.0f;
    const float meterSpace = meterFraction ? (MeterGap + MeterHeight) * popupScale : 0.0f;
    const float rootWidth = provisionalRoot.width;
    const float rootHeight = std::max(
        provisionalRoot.height,
        bodyRectForSizing.y + bodyHeight + meterSpace + BuffInspectBottomPadding * popupScale);
    const float popupGap = 10.0f * popupScale;
    float rootX = overlay.sourceX + overlay.sourceWidth + popupGap;

    if (overlay.above)
    {
        rootX = overlay.sourceX + overlay.sourceWidth - rootWidth;
    }
    else if (rootX + rootWidth > uiViewport.x + uiViewport.width)
    {
        rootX = overlay.sourceX - rootWidth - popupGap;
    }

    rootX = std::clamp(rootX, uiViewport.x, uiViewport.x + uiViewport.width - rootWidth);
    float rootY = overlay.above ? overlay.sourceY - rootHeight - popupGap
        : overlay.sourceY + (overlay.sourceHeight - rootHeight) * 0.5f;
    rootY = std::clamp(rootY, uiViewport.y, uiViewport.y + uiViewport.height - rootHeight);
    const GameplayScreenRuntime::ResolvedHudLayoutElement rootRect = {
        std::round(rootX),
        std::round(rootY),
        std::round(rootWidth),
        std::round(rootHeight),
        popupScale
    };

    setupHudProjection(width, height);

    const std::optional<GameplayScreenRuntime::HudTextureHandle> backgroundTexture =
        context.gameplayUiRuntime().ensureHudTextureLoaded(pRootLayout->primaryAsset);

    if (backgroundTexture)
    {
        GameplayUiSkin::renderPanel(context, rootRect);
    }

    std::function<std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>(const std::string &)> resolveLayout;
    resolveLayout =
        [&context, &rootRect, popupScale, &resolveLayout](
            const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            float resolvedWidth = pLayout->width * popupScale;
            float resolvedHeight = pLayout->height * popupScale;
            const std::string normalizedLayoutId = toLowerCopy(layoutId);

            if (normalizedLayoutId == "buffinspectcorner_topedge"
                || normalizedLayoutId == "buffinspectcorner_bottomedge")
            {
                resolvedWidth = rootRect.width;
            }

            if (normalizedLayoutId == "buffinspectcorner_leftedge"
                || normalizedLayoutId == "buffinspectcorner_rightedge")
            {
                resolvedHeight = rootRect.height;
            }

            GameplayScreenRuntime::ResolvedHudLayoutElement parent = rootRect;

            if (!pLayout->parentId.empty() && toLowerCopy(pLayout->parentId) != "buffinspectroot")
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedParent =
                    resolveLayout(pLayout->parentId);

                if (resolvedParent)
                {
                    parent = *resolvedParent;
                }
            }

            return GameplayHudCommon::resolveAttachedHudLayoutRect(
                pLayout->attachTo,
                parent,
                resolvedWidth,
                resolvedHeight,
                pLayout->gapX,
                pLayout->gapY,
                popupScale);
        };

    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("BuffInspect");

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr
            || !pLayout->visible
            || pLayout->primaryAsset.empty()
            || pLayout->primaryAsset.starts_with("obsidian_frame_")
            || toLowerCopy(pLayout->id) == "buffinspectroot")
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(layoutId);

        if (!texture || !resolved)
        {
            continue;
        }

        context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
    }

    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> titleRect = resolveLayout("BuffInspectTitle");

    if (titleRect)
    {
        context.renderLayoutLabel(*pTitleLayout, *titleRect, overlay.title);
    }

    if (pBodyFont == nullptr)
    {
        return;
    }

    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> bodyBaseRect = resolveLayout("BuffInspectBody");

    if (!bodyBaseRect)
    {
        return;
    }

    const GameplayHudFontLayer coloredMainLayer =
        context.hudFontMainLayer(*pBodyFont, pBodyLayout->textColorAbgr);


    float textX = std::round(bodyBaseRect->x + pBodyLayout->textPadX * popupScale);
    float textY = std::round(bodyBaseRect->y + pBodyLayout->textPadY * popupScale);

    for (const std::string &line : bodyLines)
    {
        context.renderHudFontLayer(*pBodyFont, pBodyFont->shadowLayer(), line, textX, textY, popupScale);
        context.renderHudFontLayer(*pBodyFont, coloredMainLayer, line, textX, textY, popupScale);
        textY += bodyLineHeight;
    }

    if (!meterFraction)
    {
        return;
    }

    // The bar: a bronze rim, a dark trough and the health gradient for what is left.
    const auto submitSolidQuad = [&context](float x, float y, float quadWidth, float quadHeight, uint32_t abgr)
    {
        const std::optional<GameplayScreenRuntime::HudTextureHandle> solidTexture =
            context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__inspect_meter_" + std::to_string(abgr), abgr);

        if (solidTexture && quadWidth > 0.0f && quadHeight > 0.0f)
        {
            context.submitHudTexturedQuad(*solidTexture, x, y, quadWidth, quadHeight);
        }
    };
    const float inset = std::max(1.0f, std::round(popupScale));
    const float meterX = textX;
    const float meterY = std::round(textY + MeterGap * popupScale);
    const float meterWidth = std::round(bodyWidthScaled);
    const float meterHeight = std::round(MeterHeight * popupScale);
    const float fraction = std::clamp(*meterFraction, 0.0f, 1.0f);
    submitSolidQuad(meterX - inset, meterY - inset, meterWidth + 2 * inset, meterHeight + 2 * inset,
        makeAbgrColor(107, 90, 62, 255));
    submitSolidQuad(meterX, meterY, meterWidth, meterHeight, makeAbgrColor(20, 14, 12, 240));
    const std::optional<GameplayScreenRuntime::HudTextureHandle> fill = GameplayUiSkin::healthMeterTexture(context,
        fraction);

    if (fill && fraction > 0.0f)
    {
        context.submitHudTexturedQuad(*fill, meterX, meterY, std::max(1.0f, std::round(meterWidth * fraction)),
            meterHeight);
    }
}
}

void GameplayPartyOverlayRenderer::renderBuffInspectOverlay(GameplayScreenRuntime &context, int width, int height)
{
    renderTitledInspectPopup(context, width, height, context.buffInspectOverlayReadOnly(), std::nullopt);
}

void GameplayPartyOverlayRenderer::renderCharacterDetailOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::CharacterDetailOverlayState &overlay = context.characterDetailOverlayReadOnly();

    if (!overlay.active
        || !context.hasHudRenderResources()
        || width <= 0
        || height <= 0)
    {
        return;
    }

    const GameplayScreenRuntime::HudLayoutElement *pRootLayout = context.findHudLayoutElement("CharacterDetailRoot");
    const GameplayScreenRuntime::HudLayoutElement *pTitleLayout = context.findHudLayoutElement("CharacterDetailTitle");
    const GameplayScreenRuntime::HudLayoutElement *pBodyLayout = context.findHudLayoutElement("CharacterDetailBody");

    if (pRootLayout == nullptr || pTitleLayout == nullptr || pBodyLayout == nullptr)
    {
        return;
    }

    const GameplayUiViewportRect uiViewport = GameplayHudCommon::computeUiViewportRect(width, height);
    const float baseScale = std::min(uiViewport.width / HudReferenceWidth, uiViewport.height / HudReferenceHeight);
    const float popupScale = std::clamp(baseScale, pRootLayout->minScale, pRootLayout->maxScale);
    const std::optional<GameplayScreenRuntime::HudFontHandle> titleFont = context.findHudFont("Create");
    const std::optional<GameplayScreenRuntime::HudFontHandle> bodyFont =
        context.findHudFont(pBodyLayout->fontName.empty() ? "Create" : pBodyLayout->fontName);
    const std::optional<GameplayScreenRuntime::HudFontHandle> spellValueFont = context.findHudFont("SMALLNUM");
    const GameplayScreenRuntime::HudFontHandle *pTitleFont = titleFont ? &*titleFont : nullptr;
    const GameplayScreenRuntime::HudFontHandle *pBodyFont = bodyFont ? &*bodyFont : nullptr;
    const GameplayScreenRuntime::HudFontHandle *pSpellValueFont = spellValueFont ? &*spellValueFont : nullptr;

    if (pTitleFont == nullptr || pBodyFont == nullptr || pSpellValueFont == nullptr)
    {
        return;
    }

    const float titleFontScale = popupScale;
    const float bodyFontScale = popupScale;
    const float spellValueFontScale = popupScale;
    const float titleLineHeight = static_cast<float>(pTitleFont->fontHeight) * titleFontScale;
    const float bodyLineHeight = static_cast<float>(pBodyFont->fontHeight) * bodyFontScale;
    const float spellValueLineHeight = static_cast<float>(pSpellValueFont->fontHeight) * spellValueFontScale;
    const size_t activeSpellRows = std::max<size_t>(1, overlay.activeSpells.size());
    const float spellRowsHeight = spellValueLineHeight * static_cast<float>(activeSpellRows);
    const float rootWidth = std::max(425.0f * popupScale, pRootLayout->width * popupScale);
    // An MM9 hireling's rows (statLines) may run past the members' four: the active spells move down with them.
    const float statRowsExtent = 15.0f * float(overlay.statLines.empty() ? 4 : overlay.statLines.size());
    const float rowsShift = std::max(0.0f, 35.0f + statRowsExtent + 5.0f - 100.0f) * popupScale;
    const float rootHeight = std::max(200.0f * popupScale,
        112.0f * popupScale + spellRowsHeight + 14.0f * popupScale + rowsShift);
    const float popupGap = 12.0f * popupScale;
    float rootX = overlay.sourceX + overlay.sourceWidth + popupGap;

    if (rootX + rootWidth > uiViewport.x + uiViewport.width)
    {
        rootX = overlay.sourceX - rootWidth - popupGap;
    }

    rootX = std::clamp(rootX, uiViewport.x, uiViewport.x + uiViewport.width - rootWidth);
    float rootY = overlay.sourceY + (overlay.sourceHeight - rootHeight) * 0.5f;
    rootY = std::clamp(rootY, uiViewport.y, uiViewport.y + uiViewport.height - rootHeight);
    const GameplayScreenRuntime::ResolvedHudLayoutElement rootRect = {
        std::round(rootX),
        std::round(rootY),
        std::round(rootWidth),
        std::round(rootHeight),
        popupScale
    };

    setupHudProjection(width, height);

    const std::optional<GameplayScreenRuntime::HudTextureHandle> backgroundTexture =
        context.gameplayUiRuntime().ensureHudTextureLoaded(pRootLayout->primaryAsset);

    if (backgroundTexture)
    {
        GameplayUiSkin::renderPanel(context, rootRect);
    }

    std::function<std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>(const std::string &)> resolveLayout;
    resolveLayout =
        [&context, &rootRect, popupScale, &resolveLayout](
            const std::string &layoutId) -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            float resolvedWidth = pLayout->width * popupScale;
            float resolvedHeight = pLayout->height * popupScale;
            const std::string normalizedLayoutId = toLowerCopy(layoutId);

            if (normalizedLayoutId == "characterdetailcorner_topedge"
                || normalizedLayoutId == "characterdetailcorner_bottomedge")
            {
                resolvedWidth = rootRect.width;
            }

            if (normalizedLayoutId == "characterdetailcorner_leftedge"
                || normalizedLayoutId == "characterdetailcorner_rightedge")
            {
                resolvedHeight = rootRect.height;
            }

            GameplayScreenRuntime::ResolvedHudLayoutElement parent = rootRect;

            if (!pLayout->parentId.empty() && toLowerCopy(pLayout->parentId) != "characterdetailroot")
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedParent =
                    resolveLayout(pLayout->parentId);

                if (resolvedParent)
                {
                    parent = *resolvedParent;
                }
            }

            return GameplayHudCommon::resolveAttachedHudLayoutRect(
                pLayout->attachTo,
                parent,
                resolvedWidth,
                resolvedHeight,
                pLayout->gapX,
                pLayout->gapY,
                popupScale);
        };

    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("CharacterDetail");

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr
            || !pLayout->visible
            || pLayout->primaryAsset.empty()
            || pLayout->primaryAsset.starts_with("obsidian_frame_")
            || toLowerCopy(pLayout->id) == "characterdetailroot")
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved = resolveLayout(layoutId);

        if (!texture || !resolved)
        {
            continue;
        }

        context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
    }

    const auto renderHudText =
        [&context](
            const GameplayScreenRuntime::HudFontHandle &font,
            const std::string &text,
            float textX,
            float textY,
            float fontScale,
            uint32_t colorAbgr)
        {
            if (text.empty())
            {
                return;
            }

            const GameplayHudFontLayer coloredMainLayer =
                context.hudFontMainLayer(font, colorAbgr);


            context.renderHudFontLayer(font, font.shadowLayer(), text, textX, textY, fontScale);
            context.renderHudFontLayer(font, coloredMainLayer, text, textX, textY, fontScale);
        };
    const auto submitSolidQuad =
        [&context](float x, float y, float quadWidth, float quadHeight, uint32_t abgr)
        {
            if (quadWidth <= 0.0f || quadHeight <= 0.0f)
            {
                return;
            }

            const std::string textureName = "__character_detail_solid_" + std::to_string(abgr);
            const std::optional<GameplayScreenRuntime::HudTextureHandle> solidTexture =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded(textureName, abgr);

            if (!solidTexture)
            {
                return;
            }

            context.submitHudTexturedQuad(*solidTexture, x, y, quadWidth, quadHeight);
        };

    const float portraitFrameX = std::round(rootRect.x + 20.0f * popupScale);
    const float portraitFrameY = std::round(rootRect.y + 18.0f * popupScale);
    const float portraitFrameWidth = std::round(50.0f * popupScale);
    const float portraitFrameHeight = std::round(64.0f * popupScale);
    const float portraitBorderThickness = std::max(1.0f, std::round(popupScale));

    submitSolidQuad(
        portraitFrameX - portraitBorderThickness,
        portraitFrameY - portraitBorderThickness,
        portraitFrameWidth + portraitBorderThickness * 2.0f,
        portraitFrameHeight + portraitBorderThickness * 2.0f,
        CharacterDetailGoldColorAbgr);
    submitSolidQuad(
        portraitFrameX,
        portraitFrameY,
        portraitFrameWidth,
        portraitFrameHeight,
        makeAbgrColor(0, 0, 0));

    const std::optional<GameplayScreenRuntime::HudTextureHandle> portraitTexture =
        context.gameplayUiRuntime().ensureHudTextureLoaded(overlay.portraitTextureName);

    if (portraitTexture && portraitTexture->width > 0 && portraitTexture->height > 0)
    {
        const float portraitScale = std::min(
            portraitFrameWidth / static_cast<float>(portraitTexture->width),
            portraitFrameHeight / static_cast<float>(portraitTexture->height));
        const float portraitWidth = static_cast<float>(portraitTexture->width) * portraitScale;
        const float portraitHeight = static_cast<float>(portraitTexture->height) * portraitScale;
        const float portraitX = std::round(portraitFrameX + (portraitFrameWidth - portraitWidth) * 0.5f);
        const float portraitY = std::round(portraitFrameY + (portraitFrameHeight - portraitHeight) * 0.5f);
        context.submitHudTexturedQuad(*portraitTexture, portraitX, portraitY, portraitWidth, portraitHeight);
    }

    const float infoX = std::round(rootRect.x + 102.0f * popupScale);
    const float titleY = std::round(rootRect.y + 18.0f * popupScale);
    const float titleAvailableWidth = std::max(0.0f, rootRect.width - (infoX - rootRect.x) - 12.0f * popupScale);
    std::string titleText = overlay.title;
    const float maxTitleWidth = titleAvailableWidth / std::max(0.1f, titleFontScale);

    if (context.measureHudTextWidth(*pTitleFont, titleText) > maxTitleWidth)
    {
        titleText.clear();

        // Whole characters, so a translated title is never cut inside one.
        for (size_t offset = 0; offset < overlay.title.size();)
        {
            const size_t start = offset;
            Engine::Utf8::next(overlay.title, offset);
            const std::string candidateText = titleText + overlay.title.substr(start, offset - start);

            if (context.measureHudTextWidth(*pTitleFont, candidateText) > maxTitleWidth)
            {
                break;
            }

            titleText = candidateText;
        }
    }

    if (titleText.empty())
    {
        titleText = overlay.title;
    }

    renderHudText(*pTitleFont, titleText, infoX, titleY, titleFontScale, CharacterDetailGoldColorAbgr);

    const float statsX = infoX;
    const float statsLineAdvance = std::round(15.0f * popupScale);
    float statsY = std::round(rootRect.y + 35.0f * popupScale);
    // A member's four rows, or an MM9 hireling's own.
    const std::vector<std::string> statLines = !overlay.statLines.empty() ? overlay.statLines
        : std::vector<std::string>{
            Engine::tr("Hit Points : {value}", {{"value", overlay.hitPointsText}}),
            overlay.spellPointsLabel.empty()
                ? Engine::tr("Spell Points : {value}", {{"value", overlay.spellPointsText}})
                : Engine::tr("{bar} : {value}", {{"bar", overlay.spellPointsLabel}, {"value", overlay.spellPointsText}}),
            Engine::tr("Condition: {condition}", {{"condition", overlay.conditionText}}),
            Engine::tr("Quick Spell: {spell}", {{"spell", overlay.quickSpellText}})};
    for (const std::string &line : statLines)
    {
        renderHudText(*pBodyFont, line, statsX, statsY, bodyFontScale, pBodyLayout->textColorAbgr);
        statsY += statsLineAdvance;
    }

    const float activeSpellsHeaderX = std::round(rootRect.x + 12.0f * popupScale);
    const float activeSpellsHeaderY = std::round(rootRect.y + 100.0f * popupScale + rowsShift);
    renderHudText(
        *pBodyFont,
        Engine::tr("Active Spells:"),
        activeSpellsHeaderX,
        activeSpellsHeaderY,
        bodyFontScale,
        pBodyLayout->textColorAbgr);

    const float spellNameX = std::round(rootRect.x + 31.0f * popupScale);
    const float spellDurationRightX = std::round(rootRect.x + rootRect.width - 27.0f * popupScale);
    float spellRowY = std::round(rootRect.y + 121.0f * popupScale + rowsShift);

    if (overlay.activeSpells.empty())
    {
        renderHudText(
            *pSpellValueFont,
            Engine::tr("None"),
            spellNameX,
            spellRowY,
            spellValueFontScale,
            pBodyLayout->textColorAbgr);
        return;
    }

    for (const GameplayUiController::CharacterDetailOverlayState::ActiveSpellLine &spellLine : overlay.activeSpells)
    {
        renderHudText(
            *pSpellValueFont,
            spellLine.name,
            spellNameX,
            spellRowY,
            spellValueFontScale,
            pBodyLayout->textColorAbgr);
        const float durationWidth =
            context.measureHudTextWidth(*pSpellValueFont, spellLine.duration) * spellValueFontScale;
        const float durationX = std::round(spellDurationRightX - durationWidth);
        renderHudText(
            *pSpellValueFont,
            spellLine.duration,
            durationX,
            spellRowY,
            spellValueFontScale,
            pBodyLayout->textColorAbgr);
        spellRowY += spellValueLineHeight;
    }
}

// Hesper's implants overlay (devdocs/hesper/IMPLANTS_SPEC.md 3.2), drawn as the jewelry one: the reading surface, the
// body schematic, then each socket as a round brass rim: a closed socket sealed by an iris, the skill that opens it
// named below; an open one plain, with a fitted implant's icon in its opening (no colour circles: the user, DECISIONS
// H-91; the stage shows in the name and the inspect popup).
// The rim's opening is the socket's layout rect (the hit area); the rim is drawn larger, centred on it. A fitted
// implant is inspectable like any item.
void renderImplantsOverlay(GameplayScreenRuntime &context, const GameplayResolvedHudLayoutElement &panel,
    const Character &character, int width, int height)
{
    GameplayUiSkin::renderPanel(context, panel, false, 0.45f, 134);
    GameplayUiRuntime &runtime = context.gameplayUiRuntime();

    if (const std::optional<GameplayResolvedHudLayoutElement> body =
            context.resolveHudLayoutElement("CharacterDollImplantsBody", width, height, 0, 0))
    {
        const UiLayoutManager::LayoutElement *pBodyLayout = context.findHudLayoutElement("CharacterDollImplantsBody");
        const std::optional<GameplayHudTextureHandle> texture = pBodyLayout != nullptr
            ? runtime.ensureHudTextureLoaded(pBodyLayout->primaryAsset)
            : std::nullopt;

        if (texture)
        {
            context.submitHudTexturedQuad(*texture, body->x, body->y, body->width, body->height);
        }
    }

    const std::optional<GameplayHudTextureHandle> rims[] = {
        runtime.ensureHudTextureLoaded("obsidian_implant_socket_locked"),
        runtime.ensureHudTextureLoaded("obsidian_implant_socket_open")};
    constexpr float RimScale = 1.5f;
    constexpr float IconScale = 0.85f;

    struct SocketView
    {
        GameplayResolvedHudLayoutElement rect;
        bool open = false;
        const ItemDefinition *pImplant = nullptr;
        std::optional<GameplayHudTextureHandle> icon;
        const InventoryItem *pFitted = nullptr;
    };

    std::array<std::optional<SocketView>, ImplantSocketCount> sockets;

    for (size_t socket = 0; socket < ImplantSocketCount; ++socket)
    {
        const std::optional<GameplayResolvedHudLayoutElement> slot = context.resolveHudLayoutElement(
            "CharacterDollImplant" + std::string(ImplantSocketDisplayNames[socket]) + "Slot", width, height, 0, 0);

        if (!slot)
        {
            continue;
        }

        SocketView view;
        view.rect = *slot;
        view.open = character.implantSocketOpen(ImplantSocket(socket));
        const uint32_t itemId = character.implants[socket].objectDescriptionId;
        view.pImplant = itemId != 0 && context.itemTable() != nullptr ? context.itemTable()->get(itemId) : nullptr;
        view.icon = view.pImplant != nullptr ? runtime.ensureItemIconTextureLoaded(view.pImplant->iconName)
                                             : std::nullopt;
        view.pFitted = &character.implants[socket];
        sockets[socket] = view;
    }

    const auto centred = [](const GameplayResolvedHudLayoutElement &rect, float scale, bgfx::TextureHandle texture)
    {
        GameplayHudBatchQuad quad;
        quad.textureHandle = texture;
        quad.width = rect.width * scale;
        quad.height = rect.height * scale;
        quad.x = rect.x + (rect.width - quad.width) * 0.5f;
        quad.y = rect.y + (rect.height - quad.height) * 0.5f;
        return quad;
    };

    // Passes, so each texture's quads draw together: the rims, the implants, the labels.
    std::vector<GameplayHudBatchQuad> quads;

    for (const std::optional<SocketView> &view : sockets)
    {
        const std::optional<GameplayHudTextureHandle> &rim = view ? rims[view->open ? 1 : 0] : rims[0];

        if (view && rim)
        {
            quads.push_back(centred(view->rect, RimScale, rim->textureHandle));
        }
    }

    runtime.submitHudQuadBatch(quads);

    for (const std::optional<SocketView> &view : sockets)
    {
        if (!view || !view->icon || view->icon->width <= 0 || view->icon->height <= 0)
        {
            continue;
        }

        const GameplayResolvedHudLayoutElement &slot = view->rect;
        const float fit = std::min(slot.width * IconScale / float(view->icon->width),
            slot.height * IconScale / float(view->icon->height));
        const float iconWidth = float(view->icon->width) * fit;
        const float iconHeight = float(view->icon->height) * fit;
        const float iconX = slot.x + (slot.width - iconWidth) * 0.5f;
        const float iconY = slot.y + (slot.height - iconHeight) * 0.5f;
        context.submitHudTexturedQuad(*view->icon, iconX, iconY, iconWidth, iconHeight);
        // Right-click inspects it like any item.
        GameplayRenderedInspectableHudItem inspectable = {};
        inspectable.objectDescriptionId = view->pImplant->itemId;
        // The fitted item itself, so the inspect popup reads its kills and stage.
        inspectable.hasItemState = true;
        inspectable.itemState = *view->pFitted;
        inspectable.textureName = view->icon->textureName;
        inspectable.textureUsesItemIconTransparency = true;
        inspectable.x = iconX;
        inspectable.y = iconY;
        inspectable.width = iconWidth;
        inspectable.height = iconHeight;
        context.addRenderedInspectableHudItem(inspectable);
    }

    for (size_t socket = 0; socket < ImplantSocketCount; ++socket)
    {
        const std::optional<SocketView> &view = sockets[socket];

        if (!view || view->open || view->icon)
        {
            continue;
        }

        // A sealed socket (an implant fitted, the skill not known) names the skill that opens it, in small ivory just
        // below its rim (H-87, H-91): a 72-unit line centred on the socket, moved inside the panel's frame at the
        // edges; a longer translation shrinks to fit, never clipped.
        const GameplayResolvedHudLayoutElement &slot = view->rect;
        constexpr float LabelWidth = 72.0f;
        constexpr float LabelHeight = 9.0f;
        constexpr float FrameInset = 7.0f;
        UiLayoutManager::LayoutElement label;
        label.fontName = "Arrus";
        label.textColorAbgr = 0xffc8dde6u;
        label.textAlignX = UiLayoutManager::TextAlignX::Center;
        label.textAlignY = UiLayoutManager::TextAlignY::Middle;
        const std::string labelText = Engine::tr("Implants");
        const float naturalWidth = context.measureHudTextWidth(label.fontName, labelText);
        GameplayResolvedHudLayoutElement labelRect = slot;
        labelRect.width = LabelWidth * slot.scale;
        labelRect.height = LabelHeight * slot.scale;
        labelRect.x = std::clamp(slot.x + (slot.width - labelRect.width) * 0.5f, panel.x + FrameInset * slot.scale,
            panel.x + panel.width - FrameInset * slot.scale - labelRect.width);
        labelRect.y = slot.y + slot.height * (RimScale + 1.0f) * 0.5f - 2.0f * slot.scale;
        label.textScale = std::clamp(LabelWidth / std::max(1.0f, naturalWidth), 0.3f, 0.6f);
        context.renderLayoutLabel(label, labelRect, labelText, false);
    }
}

struct CharacterOverlayFrameData
{
    const Character *pCharacter = nullptr;
    GameplayUiController::CharacterPage page = GameplayUiController::CharacterPage::Stats;
    CharacterSheetSummary summary;
    std::array<std::optional<CharacterStatRowText>, 4> statRows;
    std::array<std::optional<CharacterResistanceCut>, 6> resistanceCuts;
    // The Shoot and ranged damage values as the rules show them (MAW: "Bow off" with its Bow preference off).
    std::optional<CharacterStatRowText> shootRow;
    std::optional<CharacterStatRowText> rangedDamageRow;
    size_t awardCount = 0;
    CharacterSkillUiData skillUiData;
};

void GameplayPartyOverlayRenderer::renderCharacterOverlay(
    GameplayScreenRuntime &context,
    int width,
    int height,
    bool renderAboveHud,
    std::shared_ptr<CharacterOverlayFrameData> &frameData)
{
    if (context.currentHudScreenState() != GameplayHudScreenState::Character
        || context.partyReadOnly() == nullptr
        || !context.hasHudRenderResources()
        || width <= 0
        || height <= 0)
    {
        return;
    }

    context.prepareHudView(width, height);
    renderViewportParchmentSidePanels(context, width, height);

    const GameplayUiViewportRect uiViewport = GameplayHudCommon::computeUiViewportRect(width, height);
    const float baseScale = std::min(
        std::min(uiViewport.width / HudReferenceWidth, uiViewport.height / HudReferenceHeight),
        MaxUiScale);
    const PointerRenderInput pointerInput = pointerRenderInput(context);
    const float characterMouseX = pointerInput.mouseX;
    const float characterMouseY = pointerInput.mouseY;
    const bool isLeftMousePressed = pointerInput.isLeftMousePressed;

    const auto submitSolidHudQuad =
        [&context](const std::string &textureName, float x, float y, float quadWidth, float quadHeight, uint32_t abgr)
        {
            if (quadWidth <= 0.0f || quadHeight <= 0.0f)
            {
                return;
            }

            const std::optional<GameplayHudTextureHandle> solidTexture =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded(textureName, abgr);

            if (!solidTexture.has_value())
            {
                return;
            }

            context.submitHudTexturedQuad(*solidTexture, x, y, quadWidth, quadHeight);
        };
    const auto renderInventoryTargetCrosshair =
        [&submitSolidHudQuad](float centerX, float centerY, float overlayScale, uint32_t crosshairColor, uint32_t shadowColor)
        {
            const float armLength = std::round(10.0f * overlayScale);
            const float armGap = std::round(4.0f * overlayScale);
            const float stroke = std::max(1.0f, std::round(2.0f * overlayScale));
            const auto submitCrosshairLine =
                [&submitSolidHudQuad, crosshairColor, shadowColor](float x, float y, float quadWidth, float quadHeight)
                {
                    submitSolidHudQuad(
                        "__inventory_target_crosshair_shadow__",
                        x + 1.0f,
                        y + 1.0f,
                        quadWidth,
                        quadHeight,
                        shadowColor);
                    submitSolidHudQuad(
                        "__inventory_target_crosshair__",
                        x,
                        y,
                        quadWidth,
                        quadHeight,
                        crosshairColor);
                };

            submitCrosshairLine(centerX - armGap - armLength, centerY - stroke * 0.5f, armLength, stroke);
            submitCrosshairLine(centerX + armGap, centerY - stroke * 0.5f, armLength, stroke);
            submitCrosshairLine(centerX - stroke * 0.5f, centerY - armGap - armLength, stroke, armLength);
            submitCrosshairLine(centerX - stroke * 0.5f, centerY + armGap, stroke, armLength);
        };
    const auto renderInventoryTargetFrame =
        [&submitSolidHudQuad](float x, float y, float rectWidth, float rectHeight, float overlayScale, uint32_t frameColor, uint32_t shadowColor)
        {
            const float thickness = std::max(1.0f, std::round(2.0f * overlayScale));
            const auto submitFrameQuad =
                [&submitSolidHudQuad, frameColor, shadowColor](
                    float quadX,
                    float quadY,
                    float quadWidth,
                    float quadHeight)
                {
                    submitSolidHudQuad(
                        "__inventory_target_frame_shadow__",
                        quadX + 1.0f,
                        quadY + 1.0f,
                        quadWidth,
                        quadHeight,
                        shadowColor);
                    submitSolidHudQuad(
                        "__inventory_target_frame__",
                        quadX,
                        quadY,
                        quadWidth,
                        quadHeight,
                        frameColor);
                };

            submitFrameQuad(x - thickness, y - thickness, rectWidth + thickness * 2.0f, thickness);
            submitFrameQuad(x - thickness, y + rectHeight, rectWidth + thickness * 2.0f, thickness);
            submitFrameQuad(x - thickness, y, thickness, rectHeight);
            submitFrameQuad(x + rectWidth, y, thickness, rectHeight);
        };

    const GameplayUiController::CharacterScreenState &characterScreen = context.characterScreenReadOnly();
    const std::string activePageRootId =
        characterScreen.page == GameplayUiController::CharacterPage::Stats
            ? "characterstatspage"
            : (characterScreen.page == GameplayUiController::CharacterPage::Skills
                ? "characterskillspage"
                : (characterScreen.page == GameplayUiController::CharacterPage::Inventory
                    ? "characterinventorypage"
                    : "characterawardspage"));
    std::unordered_map<std::string, bool> visibleCharacterAncestorCache;
    const Character *pSheetCharacter = context.selectedCharacterScreenCharacter();
    const bool showTechnologySkills = pSheetCharacter != nullptr && pSheetCharacter->hasTechnologySkill();
    std::function<bool(const UiLayoutManager::LayoutElement &)> hasVisibleCharacterAncestors;
    hasVisibleCharacterAncestors =
        [&context, &activePageRootId, &visibleCharacterAncestorCache, &hasVisibleCharacterAncestors,
            showTechnologySkills](
            const UiLayoutManager::LayoutElement &layout) -> bool
        {
            const std::string normalizedId = toLowerCopy(layout.id);
            const auto cachedIterator = visibleCharacterAncestorCache.find(normalizedId);

            if (cachedIterator != visibleCharacterAncestorCache.end())
            {
                return cachedIterator->second;
            }

            bool result = layout.visible && toLowerCopy(layout.screen) == "character";

            if (result
                && (normalizedId == "characterstatspage"
                    || normalizedId == "characterskillspage"
                    || normalizedId == "characterinventorypage"
                    || normalizedId == "characterawardspage"))
            {
                result = normalizedId == activePageRootId;
            }

            if (result && normalizedId == "characterskillstechheader")
            {
                result = showTechnologySkills;
            }

            if (result && !layout.parentId.empty())
            {
                const UiLayoutManager::LayoutElement *pParent = context.findHudLayoutElement(layout.parentId);
                result = pParent != nullptr && hasVisibleCharacterAncestors(*pParent);
            }

            visibleCharacterAncestorCache[normalizedId] = result;
            return result;
        };

    const Party &party = *context.partyReadOnly();
    const Character *pCharacter = context.selectedCharacterScreenCharacter();
    const bool isAdventurersInnRoster = context.isAdventurersInnScreenActive();
    const std::vector<std::string> orderedCharacterLayoutIds = context.sortedHudLayoutIdsForScreen("Character");
    const int hudZThreshold = context.defaultHudLayoutZIndexForScreen("OutdoorHud");
    const auto shouldRenderInCurrentPass =
        [renderAboveHud, hudZThreshold](int zIndex) -> bool
        {
            return renderAboveHud ? zIndex >= hudZThreshold : zIndex < hudZThreshold;
        };
    const size_t characterSourceIndex = context.selectedCharacterScreenSourceIndex();
    const bool inspectedCharacterCanAct = pCharacter != nullptr && GameMechanics::canAct(*pCharacter);

    CharacterSheetSummary summary = {};
    std::string mightValue = "0 / 0";
    std::string intellectValue = "0 / 0";
    std::string personalityValue = "0 / 0";
    std::string enduranceValue = "0 / 0";
    std::string accuracyValue = "0 / 0";
    std::string speedValue = "0 / 0";
    std::string luckValue = "0 / 0";
    std::string hitPointsValue = "0 / 0";
    std::string spellPointsValue = "0 / 0";
    std::string armorClassValue = "0 / 0";
    std::string conditionValue = "-";
    std::string quickSpellValue = "-";
    // Rows the rules relabel (MAW: Melee Power in the Condition row, Ranged Power in the Quick Spell row) and the two
    // they add (MAW: Spell Power and Vitality); with compactStatPowerRows the four go in tighter rows of their own.
    std::optional<CharacterStatRowText> conditionRow;
    std::optional<CharacterStatRowText> quickSpellRow;
    std::optional<CharacterStatRowText> spellPowerRow;
    std::optional<CharacterStatRowText> vitalityRow;
    const bool powerRows = gameRulesFor(&party).skills.compactStatPowerRows();
    // The share of hits each resistance row takes off, by its value's layout id (MAW).
    std::unordered_map<std::string, CharacterResistanceCut> resistanceCuts;
    // Their labels' colours, by the label's layout id (MAW: each element's).
    std::unordered_map<std::string, uint32_t> statLabelColors;
    std::string ageValue = "-";
    std::string levelValue = "0 / 0";
    std::string experienceValue = "-";
    std::string attackValue = "-";
    std::string meleeDamageValue = "-";
    std::string shootValue = "-";
    std::string rangedDamageValue = "-";
    std::string fireResistanceValue = "0 / 0";
    std::string airResistanceValue = "0 / 0";
    std::string waterResistanceValue = "0 / 0";
    std::string earthResistanceValue = "0 / 0";
    std::string mindResistanceValue = "0 / 0";
    std::string bodyResistanceValue = "0 / 0";
    std::string awards;
    std::string inventoryInfo;
    std::string adventurersInnBlurb;
    bool canTrainToNextLevel = false;

    // The first pass of the frame works the character out; the second reads it.
    if (frameData == nullptr || frameData->pCharacter != pCharacter || frameData->page != characterScreen.page)
    {
        frameData = std::make_shared<CharacterOverlayFrameData>();
        frameData->pCharacter = pCharacter;
        frameData->page = characterScreen.page;
        const GameRules &rules = gameRulesFor(context.partyReadOnly());
        frameData->skillUiData = buildCharacterSkillUiData(pCharacter, rules.skills, rules.spells);

        if (pCharacter != nullptr)
        {
            frameData->summary = GameMechanics::buildCharacterSheetSummary(
                *pCharacter,
                context.itemTable(),
                context.standardItemEnchantTable(),
                context.specialItemEnchantTable(),
                characterAttackTuningFromSettings(context.settingsSnapshot()),
                gameRulesFor(context.partyReadOnly()).experience);

            // The rules' rows and resistance cuts are costly (MAW builds its power report) and only the stats page
            // shows them.
            if (characterScreen.page == GameplayUiController::CharacterPage::Stats)
            {
                frameData->statRows = gameRulesFor(&party).skills.statRows(party, *pCharacter);
                frameData->resistanceCuts = gameRulesFor(&party).skills.resistanceCuts(party, *pCharacter);
                frameData->shootRow = gameRulesFor(&party).skills.statRowText(party, *pCharacter, "Shoot");
                frameData->rangedDamageRow =
                    gameRulesFor(&party).skills.statRowText(party, *pCharacter, "RangedDamage");
            }

            const AwardTable *pAwardTable = context.awardTable();
            frameData->awardCount = pAwardTable != nullptr
                ? visibleAwardCount(
                      *pAwardTable,
                      *pCharacter,
                      party,
                      [&context](uint32_t autonoteId)
                      {
                          return context.isAutonoteUnlocked(autonoteId);
                      })
                : pCharacter->awards.size();
        }
    }

    if (pCharacter != nullptr)
    {
        summary = frameData->summary;

        const auto formatPair = [](int actualValue, int baseValue) -> std::string
        {
            return std::to_string(actualValue) + " / " + std::to_string(baseValue);
        };
        const auto formatSheetValue = [&formatPair](const CharacterSheetValue &value) -> std::string
        {
            if (value.infinite)
            {
                return Engine::tr("INF");
            }

            return formatPair(value.actual, value.base);
        };

        mightValue = formatSheetValue(summary.might);
        intellectValue = formatSheetValue(summary.intellect);
        personalityValue = formatSheetValue(summary.personality);
        enduranceValue = formatSheetValue(summary.endurance);
        accuracyValue = formatSheetValue(summary.accuracy);
        speedValue = formatSheetValue(summary.speed);
        luckValue = formatSheetValue(summary.luck);
        // The rules may shorten big numbers so they fit (MAW: 3 digits and K/M/B).
        const SkillRules &statRules = gameRulesFor(&party).skills;
        hitPointsValue = statRules.statValueText(
            std::to_string(summary.health.current) + " / " + std::to_string(summary.health.maximum));
        spellPointsValue = statRules.statValueText(
            std::to_string(summary.spellPoints.current) + " / " + std::to_string(summary.spellPoints.maximum));

        // A class whose bar replaces spell points (ClassResources.h): the bar on the SP line, named and coloured.
        if (const ClassResourceDefinition *pClassBar = classResourceOf(*pCharacter))
        {
            spellPointsValue = std::to_string(int(pCharacter->classResource)) + " / "
                + std::to_string(int(pClassBar->maximum));
            const uint32_t rgb = pClassBar->colors[0];
            statLabelColors["characterstatspellpointslabel"] =
                0xff000000u | (rgb & 0xffu) << 16 | (rgb & 0xff00u) | (rgb >> 16 & 0xffu);
        }
        armorClassValue = statRules.statValueText(formatSheetValue(summary.armorClass));
        conditionValue = Engine::localizeKnown(summary.conditionText);
        quickSpellValue = Engine::localizeKnown(summary.quickSpellText);
        conditionRow = frameData->statRows[0];
        quickSpellRow = frameData->statRows[1];
        spellPowerRow = frameData->statRows[2];
        vitalityRow = frameData->statRows[3];
        const std::array<std::optional<CharacterResistanceCut>, 6> &cuts = frameData->resistanceCuts;
        const std::array<const char *, 6> resistances = {"Fire", "Air", "Water", "Earth", "Mind", "Body"};
        const std::array<const char *, 10> colouredStats = {
            "Might", "Intellect", "Personality", "Endurance", "Accuracy", "Speed", "Luck", "HitPoints", "SpellPoints",
            "ArmorClass"};

        // The rules may colour the stat names (MAW's coloured stats menu) as they do the resistance labels.
        for (const char *pStat : colouredStats)
        {
            if (const std::optional<uint32_t> rgb = gameRulesFor(&party).skills.statLabelRgb(pStat))
            {
                statLabelColors[toLowerCopy("CharacterStat" + std::string(pStat) + "Label")] =
                    0xff000000u | (*rgb & 0xffu) << 16 | (*rgb & 0xff00u) | (*rgb >> 16 & 0xffu);
            }
        }

        for (size_t resistanceIndex = 0; resistanceIndex < resistances.size(); ++resistanceIndex)
        {
            const char *pResistance = resistances[resistanceIndex];

            if (const std::optional<CharacterResistanceCut> &cut = cuts[resistanceIndex])
            {
                resistanceCuts[toLowerCopy("CharacterStat" + std::string(pResistance) + "ResistanceValue")] = *cut;

                if (cut->labelRgb != 0)
                {
                    // 0xRRGGBB to the HUD's ABGR.
                    const std::string labelId =
                        toLowerCopy("CharacterStat" + std::string(pResistance) + "ResistanceLabel");
                    statLabelColors[labelId] = 0xff000000u | (cut->labelRgb & 0xffu) << 16
                        | (cut->labelRgb & 0xff00u) | (cut->labelRgb >> 16 & 0xffu);
                }
            }
        }
        conditionValue = conditionRow ? Engine::localizeKnown(conditionRow->value) : conditionValue;
        quickSpellValue = quickSpellRow ? Engine::localizeKnown(quickSpellRow->value) : quickSpellValue;
        ageValue = summary.ageText;
        levelValue = formatSheetValue(summary.level);
        experienceValue = summary.experienceText;
        canTrainToNextLevel = summary.canTrainToNextLevel;
        attackValue = std::to_string(summary.combat.attack);
        meleeDamageValue = statRules.statValueText(summary.combat.meleeDamageText);
        shootValue = frameData->shootRow ? frameData->shootRow->value
            : summary.combat.shoot          ? std::to_string(*summary.combat.shoot)
                                            : Engine::tr("N/A");
        rangedDamageValue = frameData->rangedDamageRow ? frameData->rangedDamageRow->value
                                                       : statRules.statValueText(summary.combat.rangedDamageText);
        fireResistanceValue = formatSheetValue(summary.fireResistance);
        airResistanceValue = formatSheetValue(summary.airResistance);
        waterResistanceValue = formatSheetValue(summary.waterResistance);
        earthResistanceValue = formatSheetValue(summary.earthResistance);
        mindResistanceValue = formatSheetValue(summary.mindResistance);
        bodyResistanceValue = formatSheetValue(summary.bodyResistance);
        awards = Engine::tr("Awards earned: {count}", {{"count", frameData->awardCount}});

        // A generated mercenary borrows a class's template row, whose blurb is placeholder text: it shows none (OY-181).
        if (context.rosterTable() != nullptr && pCharacter->rosterId != 0
            && generatedMercenaryNpcIdForRosterId(pCharacter->rosterId) == 0)
        {
            const RosterEntry *pRosterEntry = context.rosterTable()->get(pCharacter->rosterId);
            adventurersInnBlurb = pRosterEntry != nullptr ? Engine::localize(pRosterEntry->blurb) : "";
        }
    }

    const CharacterSkillUiData &skillUiData = frameData->skillUiData;
    const float skillRowHeight = context.characterSkillRowHeight();
    context.clearHudLayoutRuntimeHeightOverrides();
    if (pCharacter != nullptr)
    {
        for (const char *pId : {"CharacterStatsNameLabel", "CharacterSkillsNameLabel", "CharacterAwardsNameLabel"})
        {
            const UiLayoutManager::LayoutElement *pName = context.findHudLayoutElement(pId);
            if (pName != nullptr)
            {
                context.setHudLayoutRuntimeWidthOverride(pId,
                    std::min(250.0f, context.measureHudTextWidth(pName->fontName, pCharacter->name) * pName->textScale + 4));
            }
        }
    }
    context.setHudLayoutRuntimeHeightOverride(
        "CharacterSkillsWeaponsListRegion",
        skillRowHeight * static_cast<float>(std::max<size_t>(1, skillUiData.weaponRows.size())));
    context.setHudLayoutRuntimeHeightOverride(
        "CharacterSkillsMagicListRegion",
        skillRowHeight * static_cast<float>(std::max<size_t>(1, skillUiData.magicRows.size())));
    context.setHudLayoutRuntimeHeightOverride(
        "CharacterSkillsArmorListRegion",
        skillRowHeight * static_cast<float>(std::max<size_t>(1, skillUiData.armorRows.size())));
    context.setHudLayoutRuntimeHeightOverride(
        "CharacterSkillsMiscListRegion",
        skillRowHeight * static_cast<float>(std::max<size_t>(1, skillUiData.miscRows.size())));
    context.setHudLayoutRuntimeHeightOverride(
        "CharacterSkillsTechListRegion",
        skillRowHeight * static_cast<float>(std::max<size_t>(1, skillUiData.techRows.size())));

    const uint32_t skillPointsValueColorAbgr =
        pCharacter != nullptr && pCharacter->skillPoints > 0
            ? GameplayUiSkin::Bonus
            : GameplayUiSkin::Ivory;
    const uint32_t experienceValueColorAbgr =
        canTrainToNextLevel ? GameplayUiSkin::Bonus : GameplayUiSkin::Ivory;
    const CharacterDollEntry *pCharacterDollEntry =
        resolveCharacterDollEntry(context.characterDollTable(), pCharacter);
    const CharacterDollTypeEntry *pCharacterDollType =
        pCharacterDollEntry != nullptr && context.characterDollTable() != nullptr
            ? context.characterDollTable()->getDollType(pCharacterDollEntry->dollTypeId)
            : nullptr;
    const ItemDefinition *pMainHandItem =
        pCharacter != nullptr && pCharacter->equipment.mainHand != 0 && context.itemTable() != nullptr
            ? context.itemTable()->get(pCharacter->equipment.mainHand)
            : nullptr;
    const ItemDefinition *pOffHandItem =
        pCharacter != nullptr && pCharacter->equipment.offHand != 0 && context.itemTable() != nullptr
            ? context.itemTable()->get(pCharacter->equipment.offHand)
            : nullptr;
    SkillMastery spearMastery = SkillMastery::None;

    if (pCharacter != nullptr)
    {
        const CharacterSkill *pSpearSkill = pCharacter->findSkill("Spear");

        if (pSpearSkill != nullptr)
        {
            spearMastery = pSpearSkill->mastery;
        }
    }

    // The left hand grips a two-handed main weapon only while the off hand is empty: rulesets such as MAW let some
    // classes hold a two-handed sword in one hand beside a shield.
    const bool leftHandDisabled =
        pMainHandItem != nullptr
        && pOffHandItem == nullptr
        && (pMainHandItem->equipStat == "Weapon2"
            || (canonicalSkillName(pMainHandItem->skillGroup) == "Spear" && spearMastery < SkillMastery::Master));
    const bool offHandWeaponGripAbove =
        pOffHandItem != nullptr && pOffHandItem->equipStat != "Shield";
    std::optional<NativePaperdollComposite> nativePaperdollComposite;
    std::optional<GameplayResolvedHudLayoutElement> nativePaperdollResolved;
    std::optional<GameplayHudTextureHandle> cachedPaperdollTexture;
    const std::string paperdollTextureName =
        "character_paperdoll_composite_" + std::to_string(characterSourceIndex);
    std::string paperdollContentSignature;
    // Hesper's implants overlay covers the paperdoll as the jewelry one does (only for a character it shows for).
    const bool implantsOverlayShown =
        characterScreen.dollImplantsOverlayOpen && pCharacter != nullptr && pCharacter->showsImplantSockets();
    const bool dollOverlayOpen = characterScreen.dollJewelryOverlayOpen || implantsOverlayShown;
    const bool useNativePaperdollComposite =
        !isAdventurersInnRoster
        && !dollOverlayOpen
        && pCharacter != nullptr
        && pCharacterDollEntry != nullptr
        && pCharacterDollType != nullptr;

    if (useNativePaperdollComposite)
    {
        const UiLayoutManager::LayoutElement *pBackgroundLayout =
            context.findHudLayoutElement("CharacterDollBackground");

        if (pBackgroundLayout != nullptr && shouldRenderInCurrentPass(pBackgroundLayout->zIndex))
        {
            const auto appendSignatureNumber = [&paperdollContentSignature](uint64_t value)
            {
                paperdollContentSignature.append(std::to_string(value));
                paperdollContentSignature.push_back('|');
            };
            const auto appendSignatureText = [&paperdollContentSignature](const std::string &value)
            {
                paperdollContentSignature.append(value);
                paperdollContentSignature.push_back('|');
            };

            paperdollContentSignature.reserve(256);
            appendSignatureNumber(static_cast<uint64_t>(characterScreen.source));
            appendSignatureNumber(characterSourceIndex);
            appendSignatureNumber(static_cast<uint64_t>(width));
            appendSignatureNumber(static_cast<uint64_t>(height));
            appendSignatureNumber(pCharacterDollEntry->id);
            appendSignatureNumber(pCharacterDollEntry->dollTypeId);
            appendSignatureNumber(static_cast<uint64_t>(spearMastery));
            appendSignatureText(pCharacterDollEntry->backgroundAsset);
            appendSignatureText(pCharacterDollEntry->bodyAsset);
            appendSignatureText(pCharacterDollEntry->leftHandClosedAsset);
            appendSignatureText(pCharacterDollEntry->leftHandHoldAsset);
            appendSignatureText(pCharacterDollEntry->leftHandOpenAsset);
            appendSignatureText(pCharacterDollEntry->rightHandFingersAsset);
            appendSignatureText(pCharacterDollEntry->rightHandOpenAsset);
            appendSignatureText(pCharacterDollEntry->rightHandHoldAsset);

            const std::array<uint32_t, 9> visibleEquipmentIds = {
                pCharacter->equipment.offHand,
                pCharacter->equipment.mainHand,
                pCharacter->equipment.bow,
                pCharacter->equipment.armor,
                pCharacter->equipment.helm,
                pCharacter->equipment.belt,
                pCharacter->equipment.cloak,
                pCharacter->equipment.gauntlets,
                pCharacter->equipment.boots,
            };
            const std::array<bool, 9> visibleEquipmentBrokenStates = {
                pCharacter->equipmentRuntime.offHand.broken,
                pCharacter->equipmentRuntime.mainHand.broken,
                pCharacter->equipmentRuntime.bow.broken,
                pCharacter->equipmentRuntime.armor.broken,
                pCharacter->equipmentRuntime.helm.broken,
                pCharacter->equipmentRuntime.belt.broken,
                pCharacter->equipmentRuntime.cloak.broken,
                pCharacter->equipmentRuntime.gauntlets.broken,
                pCharacter->equipmentRuntime.boots.broken,
            };

            for (size_t equipmentIndex = 0; equipmentIndex < visibleEquipmentIds.size(); ++equipmentIndex)
            {
                appendSignatureNumber(visibleEquipmentIds[equipmentIndex]);
                appendSignatureNumber(visibleEquipmentBrokenStates[equipmentIndex] ? 1 : 0);
            }

            std::string backgroundAssetName = pBackgroundLayout->primaryAsset;

            if (!pCharacterDollEntry->backgroundAsset.empty() && pCharacterDollEntry->backgroundAsset != "none")
            {
                backgroundAssetName = pCharacterDollEntry->backgroundAsset;
            }

            const std::optional<GameplayHudTextureHandle> backgroundTexture =
                context.gameplayUiRuntime().ensureHudTextureLoaded(backgroundAssetName);
            const std::optional<GameplayResolvedHudLayoutElement> resolvedBackground =
                context.resolveHudLayoutElement(
                    pBackgroundLayout->id,
                    width,
                    height,
                    pBackgroundLayout->width,
                    pBackgroundLayout->height);

            const bool canUsePaperdollBackground =
                backgroundTexture.has_value()
                && resolvedBackground.has_value()
                && backgroundTexture->width > 0
                && backgroundTexture->height > 0;

            if (canUsePaperdollBackground)
            {
                appendSignatureText(backgroundAssetName);
                cachedPaperdollTexture = context.gameplayUiRuntime().findCachedDynamicHudTexture(
                    paperdollTextureName,
                    paperdollContentSignature);
                nativePaperdollResolved = *resolvedBackground;
            }

            const std::optional<NativeBgraLayer> backgroundLayer =
                canUsePaperdollBackground && !cachedPaperdollTexture.has_value()
                    ? loadHudNativeBgraLayer(context, backgroundAssetName, false)
                    : std::nullopt;

            if (backgroundLayer.has_value())
            {
                const Engine::AssetFileSystem *pAssetFileSystem = context.gameplayUiRuntime().assetFileSystem();
                const int compositeScale = std::max(
                    Engine::assetScaleTierFactor(backgroundLayer->assetScaleTier),
                    pAssetFileSystem != nullptr
                        ? Engine::assetScaleTierFactor(
                            pAssetFileSystem->getAssetScaleTier(Engine::AssetScaleCategory::Icons)) : 1);
                const int compositeWidth = backgroundTexture->width * compositeScale;
                const int compositeHeight = backgroundTexture->height * compositeScale;
                nativePaperdollComposite = NativePaperdollComposite{
                    compositeWidth,
                    compositeHeight,
                    backgroundTexture->width,
                    backgroundTexture->height,
                    Engine::scalePixelsNearestBgra(backgroundLayer->pixels, backgroundLayer->width,
                        backgroundLayer->height, compositeWidth, compositeHeight)};
                const float physicalScaleX = static_cast<float>(nativePaperdollComposite->physicalWidth)
                    / static_cast<float>(std::max(1, nativePaperdollComposite->logicalWidth));
                const float physicalScaleY = static_cast<float>(nativePaperdollComposite->physicalHeight)
                    / static_cast<float>(std::max(1, nativePaperdollComposite->logicalHeight));
                const auto logicalToPhysicalX =
                    [physicalScaleX](int logicalX)
                    {
                        return static_cast<int>(std::lround(static_cast<float>(logicalX) * physicalScaleX));
                    };
                const auto logicalToPhysicalY =
                    [physicalScaleY](int logicalY)
                    {
                        return static_cast<int>(std::lround(static_cast<float>(logicalY) * physicalScaleY));
                    };
                const auto screenToLogicalX =
                    [&resolvedBackground](float screenX)
                    {
                        return static_cast<int>(
                            std::lround((screenX - resolvedBackground->x) / resolvedBackground->scale));
                    };
                const auto screenToLogicalY =
                    [&resolvedBackground](float screenY)
                    {
                        return static_cast<int>(
                            std::lround((screenY - resolvedBackground->y) / resolvedBackground->scale));
                    };
                const auto compositeHudLayer =
                    [&context, &nativePaperdollComposite, &logicalToPhysicalX, &logicalToPhysicalY](
                        const std::string &assetName,
                        int logicalX,
                        int logicalY)
                    {
                        if (!nativePaperdollComposite.has_value())
                        {
                            return;
                        }

                        const std::optional<NativeBgraLayer> layer = loadHudNativeBgraLayer(context, assetName, false);

                        if (layer.has_value())
                        {
                            compositeNativeBgraLayer(
                                *nativePaperdollComposite,
                                *layer,
                                logicalToPhysicalX(logicalX),
                                logicalToPhysicalY(logicalY));
                        }
                    };

                for (const std::string &layoutId : orderedCharacterLayoutIds)
                {
                    const UiLayoutManager::LayoutElement *pLayout = context.findHudLayoutElement(layoutId);

                    if (pLayout == nullptr
                        || !hasVisibleCharacterAncestors(*pLayout)
                        || !shouldRenderInCurrentPass(pLayout->zIndex))
                    {
                        continue;
                    }

                    const std::string normalizedLayoutId = toLowerCopy(pLayout->id);

                    if (normalizedLayoutId == "characterdollbody")
                    {
                        compositeHudLayer(
                            pCharacterDollEntry->bodyAsset,
                            pCharacterDollEntry->bodyOffsetX,
                            pCharacterDollEntry->bodyOffsetY);
                        continue;
                    }

                    if (normalizedLayoutId == "characterdollrighthand")
                    {
                        compositeHudLayer(
                            pMainHandItem != nullptr
                                ? pCharacterDollEntry->rightHandHoldAsset
                                : pCharacterDollEntry->rightHandOpenAsset,
                            pMainHandItem != nullptr
                                ? pCharacterDollType->rightHandClosedX
                                : pCharacterDollType->rightHandOpenX,
                            pMainHandItem != nullptr
                                ? pCharacterDollType->rightHandClosedY
                                : pCharacterDollType->rightHandOpenY);
                        continue;
                    }

                    if (normalizedLayoutId == "characterdolllefthand")
                    {
                        if (pOffHandItem != nullptr)
                        {
                            if (pOffHandItem->equipStat == "Shield")
                            {
                                compositeHudLayer(
                                    pCharacterDollEntry->leftHandClosedAsset,
                                    pCharacterDollType->leftHandClosedX,
                                    pCharacterDollType->leftHandClosedY);
                            }
                        }
                        else if (!leftHandDisabled)
                        {
                            compositeHudLayer(
                                pCharacterDollEntry->leftHandOpenAsset,
                                pCharacterDollType->leftHandFingersX,
                                pCharacterDollType->leftHandFingersY);
                        }

                        continue;
                    }

                    if (normalizedLayoutId == "characterdollrighthandfingers")
                    {
                        if (pMainHandItem != nullptr)
                        {
                            compositeHudLayer(
                                pCharacterDollEntry->rightHandFingersAsset,
                                pCharacterDollType->rightHandFingersX,
                                pCharacterDollType->rightHandFingersY);
                        }

                        if (leftHandDisabled || offHandWeaponGripAbove)
                        {
                            compositeHudLayer(
                                pCharacterDollEntry->leftHandHoldAsset,
                                pCharacterDollType->leftHandOpenX,
                                pCharacterDollType->leftHandOpenY);
                        }

                        continue;
                    }

                    const std::optional<EquipmentSlot> slot = characterEquipmentSlotForLayoutId(pLayout->id);

                    if (!slot.has_value() || !isVisibleInCharacterDollOverlay(*slot, false))
                    {
                        continue;
                    }

                    const uint32_t equippedId = equippedItemId(pCharacter->equipment, *slot);
                    const ItemDefinition *pItemDefinition =
                        equippedId != 0 && context.itemTable() != nullptr
                            ? context.itemTable()->get(equippedId)
                            : nullptr;

                    if (pItemDefinition == nullptr || pItemDefinition->iconName.empty())
                    {
                        continue;
                    }

                    const bool hasRightHandWeapon = pCharacter->equipment.mainHand != 0;
                    const uint32_t dollTypeId = pCharacterDollType->id;
                    const std::string textureName =
                        context.resolveEquippedItemHudTextureName(
                            *pItemDefinition,
                            dollTypeId,
                            hasRightHandWeapon,
                            *slot);
                    const std::optional<GameplayHudTextureHandle> itemTexture =
                        context.gameplayUiRuntime().ensureItemIconTextureLoaded(textureName);

                    if (!itemTexture.has_value())
                    {
                        continue;
                    }

                    const std::optional<GameplayResolvedHudLayoutElement> iconRect =
                        context.resolveCharacterEquipmentRenderRect(
                            *pLayout,
                            *pItemDefinition,
                            *itemTexture,
                            pCharacterDollEntry,
                            pCharacterDollType,
                            *slot,
                            width,
                            height);

                    if (!iconRect.has_value())
                    {
                        continue;
                    }

                    const std::optional<NativeBgraLayer> itemLayer =
                        loadHudNativeBgraLayer(context, textureName, true);

                    if (!itemLayer.has_value())
                    {
                        continue;
                    }

                    const bool rotatedCounterClockwise =
                        *slot == EquipmentSlot::OffHand && pItemDefinition->equipStat != "Shield";
                    const int physicalX = logicalToPhysicalX(screenToLogicalX(iconRect->x));
                    const int physicalY = logicalToPhysicalY(screenToLogicalY(iconRect->y));
                    compositeNativeBgraLayer(
                        *nativePaperdollComposite,
                        *itemLayer,
                        physicalX,
                        physicalY,
                        rotatedCounterClockwise);

                    const std::optional<InventoryItem> equippedItemState =
                        party.equippedItem(characterSourceIndex, *slot);
                    const uint32_t tintColor = itemTintColorAbgr(
                        equippedItemState ? &*equippedItemState : nullptr,
                        pItemDefinition,
                        characterScreenTintContext(context));

                    if (tintColor != 0xffffffffu)
                    {
                        compositeNativeBgraLayer(
                            *nativePaperdollComposite,
                            *itemLayer,
                            physicalX,
                            physicalY,
                            rotatedCounterClockwise,
                            tintColor);
                    }
                }
            }
        }
    }
    const auto submitCharacterDollLayer =
        [&context](
            const UiLayoutManager::LayoutElement &layout,
            const GameplayResolvedHudLayoutElement &resolvedAnchor,
            const std::string &assetName,
            int offsetX,
            int offsetY)
        {
            if (assetName.empty() || assetName == "none")
            {
                return;
            }

            const std::optional<GameplayHudTextureHandle> texture = context.gameplayUiRuntime().ensureHudTextureLoaded(assetName);

            if (!texture.has_value() || texture->width <= 0 || texture->height <= 0)
            {
                return;
            }

            float anchorX = resolvedAnchor.x + resolvedAnchor.width * 0.5f;
            float anchorY = resolvedAnchor.y + resolvedAnchor.height * 0.5f;
            const auto setAnchorPoint = [&](float normalizedX, float normalizedY)
            {
                anchorX = resolvedAnchor.x + resolvedAnchor.width * normalizedX;
                anchorY = resolvedAnchor.y + resolvedAnchor.height * normalizedY;
            };

            if (!layout.parentId.empty())
            {
                switch (layout.attachTo)
                {
                    case UiLayoutManager::LayoutAttachMode::None:
                    case UiLayoutManager::LayoutAttachMode::CenterIn:
                        setAnchorPoint(0.5f, 0.5f);
                        break;
                    case UiLayoutManager::LayoutAttachMode::RightOf:
                    case UiLayoutManager::LayoutAttachMode::Below:
                    case UiLayoutManager::LayoutAttachMode::InsideTopLeft:
                        setAnchorPoint(0.0f, 0.0f);
                        break;
                    case UiLayoutManager::LayoutAttachMode::LeftOf:
                    case UiLayoutManager::LayoutAttachMode::InsideTopRight:
                        setAnchorPoint(1.0f, 0.0f);
                        break;
                    case UiLayoutManager::LayoutAttachMode::Above:
                        setAnchorPoint(0.0f, 1.0f);
                        break;
                    case UiLayoutManager::LayoutAttachMode::CenterAbove:
                    case UiLayoutManager::LayoutAttachMode::InsideBottomCenter:
                        setAnchorPoint(0.5f, 1.0f);
                        break;
                    case UiLayoutManager::LayoutAttachMode::CenterBelow:
                    case UiLayoutManager::LayoutAttachMode::InsideTopCenter:
                        setAnchorPoint(0.5f, 0.0f);
                        break;
                    case UiLayoutManager::LayoutAttachMode::InsideLeft:
                        setAnchorPoint(0.0f, 0.5f);
                        break;
                    case UiLayoutManager::LayoutAttachMode::InsideRight:
                        setAnchorPoint(1.0f, 0.5f);
                        break;
                    case UiLayoutManager::LayoutAttachMode::InsideBottomLeft:
                        setAnchorPoint(0.0f, 1.0f);
                        break;
                    case UiLayoutManager::LayoutAttachMode::InsideBottomRight:
                        setAnchorPoint(1.0f, 1.0f);
                        break;
                }
            }
            else
            {
                switch (layout.anchor)
                {
                    case UiLayoutManager::LayoutAnchor::TopLeft:
                        setAnchorPoint(0.0f, 0.0f);
                        break;
                    case UiLayoutManager::LayoutAnchor::TopCenter:
                        setAnchorPoint(0.5f, 0.0f);
                        break;
                    case UiLayoutManager::LayoutAnchor::TopRight:
                        setAnchorPoint(1.0f, 0.0f);
                        break;
                    case UiLayoutManager::LayoutAnchor::Left:
                        setAnchorPoint(0.0f, 0.5f);
                        break;
                    case UiLayoutManager::LayoutAnchor::Center:
                        setAnchorPoint(0.5f, 0.5f);
                        break;
                    case UiLayoutManager::LayoutAnchor::Right:
                        setAnchorPoint(1.0f, 0.5f);
                        break;
                    case UiLayoutManager::LayoutAnchor::BottomLeft:
                        setAnchorPoint(0.0f, 1.0f);
                        break;
                    case UiLayoutManager::LayoutAnchor::BottomCenter:
                        setAnchorPoint(0.5f, 1.0f);
                        break;
                    case UiLayoutManager::LayoutAnchor::BottomRight:
                        setAnchorPoint(1.0f, 1.0f);
                        break;
                }
            }

            anchorX += static_cast<float>(offsetX) * resolvedAnchor.scale;
            anchorY += static_cast<float>(offsetY) * resolvedAnchor.scale;
            const float layerWidth = static_cast<float>(texture->width) * resolvedAnchor.scale;
            const float layerHeight = static_cast<float>(texture->height) * resolvedAnchor.scale;
            float layerX = std::round(anchorX - layerWidth * 0.5f);
            float layerY = std::round(anchorY - layerHeight * 0.5f);

            if (!layout.parentId.empty())
            {
                switch (layout.attachTo)
                {
                    case UiLayoutManager::LayoutAttachMode::RightOf:
                    case UiLayoutManager::LayoutAttachMode::Below:
                    case UiLayoutManager::LayoutAttachMode::InsideTopLeft:
                        layerX = std::round(anchorX);
                        layerY = std::round(anchorY);
                        break;
                    case UiLayoutManager::LayoutAttachMode::LeftOf:
                    case UiLayoutManager::LayoutAttachMode::InsideTopRight:
                        layerX = std::round(anchorX - layerWidth);
                        layerY = std::round(anchorY);
                        break;
                    case UiLayoutManager::LayoutAttachMode::Above:
                        layerX = std::round(anchorX);
                        layerY = std::round(anchorY - layerHeight);
                        break;
                    case UiLayoutManager::LayoutAttachMode::CenterAbove:
                        layerY = std::round(anchorY - layerHeight);
                        break;
                    case UiLayoutManager::LayoutAttachMode::CenterBelow:
                    case UiLayoutManager::LayoutAttachMode::InsideTopCenter:
                        layerY = std::round(anchorY);
                        break;
                    case UiLayoutManager::LayoutAttachMode::InsideLeft:
                        layerX = std::round(anchorX);
                        break;
                    case UiLayoutManager::LayoutAttachMode::InsideRight:
                        layerX = std::round(anchorX - layerWidth);
                        break;
                    case UiLayoutManager::LayoutAttachMode::InsideBottomLeft:
                        layerX = std::round(anchorX);
                        layerY = std::round(anchorY - layerHeight);
                        break;
                    case UiLayoutManager::LayoutAttachMode::InsideBottomCenter:
                        layerY = std::round(anchorY - layerHeight);
                        break;
                    case UiLayoutManager::LayoutAttachMode::InsideBottomRight:
                        layerX = std::round(anchorX - layerWidth);
                        layerY = std::round(anchorY - layerHeight);
                        break;
                    case UiLayoutManager::LayoutAttachMode::None:
                    case UiLayoutManager::LayoutAttachMode::CenterIn:
                        break;
                }
            }
            else
            {
                switch (layout.anchor)
                {
                    case UiLayoutManager::LayoutAnchor::TopLeft:
                        layerX = std::round(anchorX);
                        layerY = std::round(anchorY);
                        break;
                    case UiLayoutManager::LayoutAnchor::TopCenter:
                        layerY = std::round(anchorY);
                        break;
                    case UiLayoutManager::LayoutAnchor::TopRight:
                        layerX = std::round(anchorX - layerWidth);
                        layerY = std::round(anchorY);
                        break;
                    case UiLayoutManager::LayoutAnchor::Left:
                        layerX = std::round(anchorX);
                        break;
                    case UiLayoutManager::LayoutAnchor::Center:
                        break;
                    case UiLayoutManager::LayoutAnchor::Right:
                        layerX = std::round(anchorX - layerWidth);
                        break;
                    case UiLayoutManager::LayoutAnchor::BottomLeft:
                        layerX = std::round(anchorX);
                        layerY = std::round(anchorY - layerHeight);
                        break;
                    case UiLayoutManager::LayoutAnchor::BottomCenter:
                        layerY = std::round(anchorY - layerHeight);
                        break;
                    case UiLayoutManager::LayoutAnchor::BottomRight:
                        layerX = std::round(anchorX - layerWidth);
                        layerY = std::round(anchorY - layerHeight);
                        break;
                }
            }

            context.submitHudTexturedQuad(*texture, layerX, layerY, layerWidth, layerHeight);
        };
    const auto renderSplitCharacterStatLabel =
        [&context](
            const UiLayoutManager::LayoutElement &layout,
            const GameplayResolvedHudLayoutElement &resolved,
            const SplitCharacterStatValue &value)
        {
            const std::optional<GameplayHudFontHandle> font = context.findHudFont(layout.fontName);

            if (!font.has_value())
            {
                return;
            }

            float fontScale = resolved.scale * std::max(0.1f, layout.textScale);

            if (fontScale >= 1.0f)
            {
                fontScale = snappedHudFontScale(fontScale);
            }
            else
            {
                fontScale = std::max(0.5f, fontScale);
            }

            const bool showBase = value.prefixText.empty();
            const std::string separatorText = showBase ? " / " : "";
            const std::string baseText = showBase ? value.baseText : "";
            const float prefixWidth = showBase ? 0.0f : context.measureHudTextWidth(*font, value.prefixText) * fontScale;
            const float actualWidth = context.measureHudTextWidth(*font, value.actualText) * fontScale;
            const float separatorWidth = context.measureHudTextWidth(*font, separatorText) * fontScale;
            const float baseWidth = context.measureHudTextWidth(*font, baseText) * fontScale;
            const float totalWidth = prefixWidth + actualWidth + separatorWidth + baseWidth;
            const float labelHeightPixels = static_cast<float>(font->fontHeight) * fontScale;
            float textX = resolved.x + layout.textPadX * resolved.scale;
            float textY = resolved.y + layout.textPadY * resolved.scale;

            switch (layout.textAlignX)
            {
                case UiLayoutManager::TextAlignX::Left:
                    break;
                case UiLayoutManager::TextAlignX::Center:
                    textX = resolved.x + (resolved.width - totalWidth) * 0.5f + layout.textPadX * resolved.scale;
                    break;
                case UiLayoutManager::TextAlignX::Right:
                    textX = resolved.x + resolved.width - totalWidth + layout.textPadX * resolved.scale;
                    break;
            }

            switch (layout.textAlignY)
            {
                case UiLayoutManager::TextAlignY::Top:
                    break;
                case UiLayoutManager::TextAlignY::Middle:
                    textY = resolved.y + (resolved.height - labelHeightPixels) * 0.5f + layout.textPadY * resolved.scale;
                    break;
                case UiLayoutManager::TextAlignY::Bottom:
                    textY = resolved.y + resolved.height - labelHeightPixels + layout.textPadY * resolved.scale;
                    break;
            }

            textX = std::round(textX);
            textY = std::round(textY);
            const GameplayHudFontLayer actualLayer = context.hudFontMainLayer(*font, value.actualColorAbgr);
            const GameplayHudFontLayer baseLayer = context.hudFontMainLayer(*font, layout.textColorAbgr);

            if (!showBase)
            {
                context.renderHudFontLayer(*font, font->shadowLayer(), value.prefixText, textX, textY, fontScale);
                context.renderHudFontLayer(*font, baseLayer, value.prefixText, textX, textY, fontScale);
                textX += prefixWidth;
            }

            context.renderHudFontLayer(*font, font->shadowLayer(), value.actualText, textX, textY, fontScale);
            context.renderHudFontLayer(*font, actualLayer, value.actualText, textX, textY, fontScale);

            if (showBase)
            {
                textX += actualWidth;
                context.renderHudFontLayer(*font, font->shadowLayer(), separatorText, textX, textY, fontScale);
                context.renderHudFontLayer(*font, baseLayer, separatorText, textX, textY, fontScale);
                textX += separatorWidth;
                context.renderHudFontLayer(*font, font->shadowLayer(), baseText, textX, textY, fontScale);
                context.renderHudFontLayer(*font, baseLayer, baseText, textX, textY, fontScale);
            }
        };

    const std::optional<GameplayResolvedHudLayoutElement> skillViewport =
        context.resolveHudLayoutElement("CharacterSkillsViewport", width, height, 0, 0);

    for (const std::string &layoutId : orderedCharacterLayoutIds)
    {
        const UiLayoutManager::LayoutElement *pLayout = context.findHudLayoutElement(layoutId);
        const std::optional<EquipmentSlot> candidateSlot =
            pLayout != nullptr ? characterEquipmentSlotForLayoutId(pLayout->id) : std::nullopt;

        if (pLayout == nullptr
            || !hasVisibleCharacterAncestors(*pLayout)
            || !shouldRenderInCurrentPass(pLayout->zIndex))
        {
            continue;
        }

        const std::optional<GameplayResolvedHudLayoutElement> resolved =
            context.resolveHudLayoutElement(layoutId, width, height, pLayout->width, pLayout->height);

        if (!resolved.has_value())
        {
            continue;
        }

        const std::string normalizedLayoutId = toLowerCopy(pLayout->id);

        if (isAdventurersInnRoster)
        {
            if (!shouldRenderCharacterLayoutInAdventurersInn(normalizedLayoutId))
            {
                continue;
            }
        }
        else if (normalizedLayoutId.starts_with("adventurersinn"))
        {
            continue;
        }

        if (normalizedLayoutId == "adventurersinndetailspanel")
        {
            GameplayUiSkin::renderSurface(context, *resolved);
            const float line = resolved->scale * 0.75f;
            for (const GameplayResolvedHudLayoutElement &edge : {
                GameplayResolvedHudLayoutElement{resolved->x, resolved->y, resolved->width, line, resolved->scale},
                {resolved->x, resolved->y + resolved->height - line, resolved->width, line, resolved->scale},
                {resolved->x, resolved->y, line, resolved->height, resolved->scale},
                {resolved->x + resolved->width - line, resolved->y, line, resolved->height, resolved->scale}})
            {
                submitSolidHudQuad("__obsidian_guild_rule__", edge.x, edge.y, edge.width, edge.height, 0xb07d9aabu);
            }
            submitSolidHudQuad("__obsidian_guild_rule__", resolved->x + 14 * resolved->scale,
                uiViewport.y + 200 * baseScale, 230 * resolved->scale, line, 0xb07d9aabu);
            continue;
        }

        if (isAdventurersInnRoster && normalizedLayoutId.starts_with("adventurersinn") && pLayout->interactive)
        {
            if (normalizedLayoutId == "adventurersinnhirebutton" && party.recruitmentLocked())
            {
                continue;
            }

            const size_t innCount = party.adventurersInnMembers().size();
            const size_t maximumOffset =
                innCount > AdventurersInnVisibleCount ? innCount - AdventurersInnVisibleCount : 0;
            const size_t offset = std::min(characterScreen.adventurersInnScrollOffset, maximumOffset);
            const bool enabled = normalizedLayoutId == "adventurersinnhirebutton"
                ? !party.isFull() && pCharacter != nullptr
                : normalizedLayoutId == "adventurersinnscrollupbutton" ? offset > 0
                : normalizedLayoutId == "adventurersinnscrolldownbutton" ? offset < maximumOffset : true;
            GameplayUiSkin::renderButton(context, pLayout->id, width, height, false, enabled);
            continue;
        }

        if (normalizedLayoutId == "characterdismissbutton"
            && (context.isAdventurersInnCharacterSourceActive() || party.activeMemberIndex() == 0))
        {
            continue;
        }

        if (normalizedLayoutId == "characteralchemyicon" || normalizedLayoutId == "characteralchemybutton")
        {
            if (context.isAdventurersInnCharacterSourceActive())
            {
                continue;
            }

            if (normalizedLayoutId == "characteralchemybutton")
            {
                // Rules with crafting call the alchemy bench the Workbench.
                const std::string label =
                    gameRulesFor(&party).crafting.hasCrafting() ? Engine::tr("Workbench") : pLayout->labelText;
                GameplayUiSkin::renderButton(
                    context, pLayout->id, width, height, characterScreen.alchemyBench.active, true, &label);
                continue;
            }
        }

        if (normalizedLayoutId == "characterinventorysortbutton")
        {
            if (!context.isAdventurersInnCharacterSourceActive())
            {
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
                // Touch drops the held item from here (GameplayCharacterPointerTargetType::InventoryDropButton).
                const std::string dropLabel = Engine::tr("Drop");
                const std::string *pLabel = context.heldInventoryItem().active ? &dropLabel : nullptr;
#else
                const std::string *pLabel = nullptr;
#endif
                GameplayUiSkin::renderButton(context, pLayout->id, width, height, false, true, pLabel);
            }

            continue;
        }

        // A party of one's tabs (MAW): selected while the open bag is in that tab.
        if (normalizedLayoutId.starts_with("characterinventorytab"))
        {
            const int tab = normalizedLayoutId.back() - '1';

            if (pCharacter != nullptr && GameplayHudOverlaySupport::inventoryTabsShown(context)
                && tab < InventoryBags::tabCount(gameRulesFor(&party).items.bagCount(party)))
            {
                GameplayUiSkin::renderButton(context, pLayout->id, width, height,
                    pCharacter->rulesetState.currentBag / InventoryBags::TabBags == tab, true);
            }

            continue;
        }

        // The item search's field (ItemSearch, rules with inventorySearch), after the tab buttons while they show; the
        // inventory dims what it leaves out.
        if (normalizedLayoutId == "characterinventorysearch")
        {
            const std::optional<GameplayResolvedHudLayoutElement> box =
                GameplayHudOverlaySupport::inventorySearchBox(context, width, height);

            if (!context.isAdventurersInnCharacterSourceActive() && gameRulesFor(&party).items.inventorySearch() && box)
            {
                renderSearchField(context, *pLayout, *box, characterScreen.inventorySearch,
                    characterScreen.inventorySearchActive,
                    GameplayHudOverlaySupport::inventoryTabsShown(context)
                        ? Engine::tr("Search items")
                        : Engine::tr("Search items (ring might luck|speed)"));
            }

            continue;
        }

        // The bag overview's button (desktop, several bags): selected while the overview shows, with its two by two
        // icon.
        if (normalizedLayoutId == "characterinventorybagoverview")
        {
#if !defined(__ANDROID__)
            if (!context.isAdventurersInnCharacterSourceActive() && gameRulesFor(&party).items.bagCount(party) > 1)
            {
                GameplayUiSkin::renderButton(context, pLayout->id, width, height,
                    GameplayHudOverlaySupport::bagOverviewActive(context), true);
                const std::optional<GameplayHudTextureHandle> cell =
                    context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__bag_overview_icon__", 0xffa4d1e8u);

                if (cell)
                {
                    const float unit = std::max(1.0f, std::round(4.0f * resolved->scale));
                    const float gap = std::max(1.0f, std::round(resolved->scale));
                    const float left = std::round(resolved->x + (resolved->width - 2 * unit - gap) * 0.5f);
                    const float top = std::round(resolved->y + (resolved->height - 2 * unit - gap) * 0.5f);

                    for (int index = 0; index < InventoryBagOverview::Bags; ++index)
                    {
                        context.submitHudTexturedQuad(*cell, left + float(index % 2) * (unit + gap),
                            top + float(index / 2) * (unit + gap), unit, unit);
                    }
                }
            }
#endif

            continue;
        }

        // The pouch slots (new loot, crafting materials, potions and reagents, quest items, as the party has them):
        // selected while the inventory shows that pouch's tab, with the pouch's icon.
        if (normalizedLayoutId.starts_with("characterinventorypouch"))
        {
            const size_t slot = size_t(normalizedLayoutId.back() - '1');
            const std::optional<ItemPouch> pouch =
                slot < 4 ? GameplayHudOverlaySupport::pouchButtons(party)[slot] : std::nullopt;

            if (!context.isAdventurersInnCharacterSourceActive() && pCharacter != nullptr && pouch)
            {
                GameplayHudOverlaySupport::renderPouchButton(context, pLayout->id, width, height, *pouch,
                    GameplayHudOverlaySupport::inventoryPouchShown(context) == pouch);
            }

            continue;
        }

        // MAW's multibag: a button per bag of the open bag's tab, selected while that bag fills the grid (Android
        // always shows one).
        if (normalizedLayoutId.starts_with("characterinventorybag"))
        {
            const int bagCount = gameRulesFor(&party).items.bagCount(party);
            const int bag = pCharacter != nullptr
                ? InventoryBagOverview::firstBag(*pCharacter) + normalizedLayoutId.back() - '1'
                : 0;

            if (!context.isAdventurersInnCharacterSourceActive() && pCharacter != nullptr && bagCount > 1
                && bag < bagCount)
            {
                GameplayUiSkin::renderButton(context, pLayout->id, width, height,
                    !GameplayHudOverlaySupport::bagOverviewActive(context)
                        && !GameplayHudOverlaySupport::inventoryPouchShown(context)
                        && pCharacter->rulesetState.currentBag == bag,
                    true);
            }

            continue;
        }

        if (normalizedLayoutId == "characterawardsscrollthumb")
        {
            continue;
        }

        if (normalizedLayoutId == "characterdolljewelryoverlaypanel" && !characterScreen.dollJewelryOverlayOpen)
        {
            continue;
        }
        // The rows of powers replace Condition and Quick Spell in a box one row taller (MAW).
        if (powerRows
            && (normalizedLayoutId.starts_with("characterstatcondition")
                || normalizedLayoutId.starts_with("characterstatquickspell")))
        {
            continue;
        }
        if (!powerRows
            && (normalizedLayoutId == "characterstatsextrarowframe"
                || normalizedLayoutId.starts_with("characterstatpowerrow")))
        {
            continue;
        }
        if (normalizedLayoutId == "characterdolljewelryoverlaypanel")
        {
            // Match the previous jewelry backdrop's alpha while keeping its frame and equipment slots opaque.
            GameplayUiSkin::renderPanel(context, *resolved, false, 0.45f, 134);
            const std::optional<GameplayHudTextureHandle> slotBorder =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__obsidian_jewelry_edge__", 0xff536977u);
            const std::optional<GameplayHudTextureHandle> slotFill =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded("__obsidian_jewelry_slot__", 0xff17211bu);
            for (const char *pSlotId : {"CharacterDollGauntletsSlot", "CharacterDollAmuletSlot",
                "CharacterDollRing1Slot", "CharacterDollRing2Slot", "CharacterDollRing3Slot",
                "CharacterDollRing4Slot", "CharacterDollRing5Slot", "CharacterDollRing6Slot"})
            {
                const std::optional<GameplayResolvedHudLayoutElement> slot =
                    context.resolveHudLayoutElement(pSlotId, width, height, 0, 0);
                if (slot && slotBorder && slotFill)
                {
                    context.submitHudTexturedQuad(*slotBorder, slot->x - slot->scale, slot->y - slot->scale,
                        slot->width + 2 * slot->scale, slot->height + 2 * slot->scale);
                    context.submitHudTexturedQuad(*slotFill, slot->x, slot->y, slot->width, slot->height);
                }
            }
            continue;
        }
        if (normalizedLayoutId == "charactermagnifybutton")
        {
            const bool hover = context.isPointerInsideResolvedElement(*resolved, characterMouseX, characterMouseY);
            GameplayUiSkin::renderIconButton(context, *resolved, pLayout->primaryAsset, hover,
                hover && isLeftMousePressed, characterScreen.dollJewelryOverlayOpen);
            continue;
        }
        // Hesper's implants overlay and its button: nothing at all for a character without the skill or an implant,
        // so other worlds' character screens are unchanged.
        if (normalizedLayoutId == "characterimplantsbutton")
        {
            if (pCharacter != nullptr && pCharacter->showsImplantSockets())
            {
                const bool hover = context.isPointerInsideResolvedElement(*resolved, characterMouseX, characterMouseY);
                GameplayUiSkin::renderIconButton(context, *resolved, pLayout->primaryAsset, hover,
                    hover && isLeftMousePressed, implantsOverlayShown);
            }

            continue;
        }
        if (normalizedLayoutId == "characterdollimplantsbody")
        {
            continue;
        }
        if (normalizedLayoutId == "characterdollimplantsoverlaypanel")
        {
            if (implantsOverlayShown)
            {
                renderImplantsOverlay(context, *resolved, *pCharacter, width, height);
            }

            continue;
        }

        if (normalizedLayoutId == "characterdollbackground")
        {
            if (nativePaperdollResolved.has_value()
                && (cachedPaperdollTexture.has_value() || nativePaperdollComposite.has_value()))
            {
                std::optional<GameplayHudTextureHandle> compositeTexture = cachedPaperdollTexture;

                if (!compositeTexture.has_value())
                {
                    compositeTexture = context.gameplayUiRuntime().ensureDynamicHudTexture(
                        paperdollTextureName,
                        nativePaperdollComposite->physicalWidth,
                        nativePaperdollComposite->physicalHeight,
                        nativePaperdollComposite->pixels);

                    if (compositeTexture.has_value())
                    {
                        context.gameplayUiRuntime().setDynamicHudTextureContentSignature(
                            paperdollTextureName,
                            paperdollContentSignature);
                    }
                }

                if (compositeTexture.has_value())
                {
                    context.submitHudTexturedQuad(
                        *compositeTexture,
                        nativePaperdollResolved->x,
                        nativePaperdollResolved->y,
                        nativePaperdollResolved->width,
                        nativePaperdollResolved->height);
                }

                continue;
            }

            std::string assetName = pLayout->primaryAsset;

            if (pCharacterDollEntry != nullptr
                && !pCharacterDollEntry->backgroundAsset.empty()
                && pCharacterDollEntry->backgroundAsset != "none")
            {
                assetName = pCharacterDollEntry->backgroundAsset;
            }

            if (!assetName.empty())
            {
                const std::optional<GameplayHudTextureHandle> texture = context.gameplayUiRuntime().ensureHudTextureLoaded(assetName);

                if (texture.has_value())
                {
                    context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
                }
            }

            continue;
        }

        if (normalizedLayoutId == "characterdollbody" && pCharacterDollEntry != nullptr)
        {
            if (nativePaperdollComposite.has_value())
            {
                continue;
            }

            submitCharacterDollLayer(
                *pLayout,
                *resolved,
                pCharacterDollEntry->bodyAsset,
                pCharacterDollEntry->bodyOffsetX,
                pCharacterDollEntry->bodyOffsetY);
            continue;
        }

        if (normalizedLayoutId == "characterdollrighthand"
            && !dollOverlayOpen
            && pCharacterDollEntry != nullptr
            && pCharacterDollType != nullptr)
        {
            if (nativePaperdollComposite.has_value())
            {
                continue;
            }

            submitCharacterDollLayer(
                *pLayout,
                *resolved,
                pMainHandItem != nullptr ? pCharacterDollEntry->rightHandHoldAsset : pCharacterDollEntry->rightHandOpenAsset,
                pMainHandItem != nullptr ? pCharacterDollType->rightHandClosedX : pCharacterDollType->rightHandOpenX,
                pMainHandItem != nullptr ? pCharacterDollType->rightHandClosedY : pCharacterDollType->rightHandOpenY);
            continue;
        }

        if (normalizedLayoutId == "characterdolllefthand"
            && !dollOverlayOpen
            && pCharacterDollEntry != nullptr
            && pCharacterDollType != nullptr)
        {
            if (nativePaperdollComposite.has_value())
            {
                continue;
            }

            if (pOffHandItem != nullptr)
            {
                if (pOffHandItem->equipStat == "Shield")
                {
                    submitCharacterDollLayer(
                        *pLayout,
                        *resolved,
                        pCharacterDollEntry->leftHandClosedAsset,
                        pCharacterDollType->leftHandClosedX,
                        pCharacterDollType->leftHandClosedY);
                }
            }
            else if (leftHandDisabled)
            {
                continue;
            }
            else
            {
                submitCharacterDollLayer(
                    *pLayout,
                    *resolved,
                    pCharacterDollEntry->leftHandOpenAsset,
                    pCharacterDollType->leftHandFingersX,
                    pCharacterDollType->leftHandFingersY);
            }

            continue;
        }

        if (normalizedLayoutId == "characterdollrighthandfingers"
            && !dollOverlayOpen
            && pCharacterDollEntry != nullptr
            && pCharacterDollType != nullptr
            && (pMainHandItem != nullptr || offHandWeaponGripAbove))
        {
            if (nativePaperdollComposite.has_value())
            {
                continue;
            }

            if (pMainHandItem != nullptr)
            {
                submitCharacterDollLayer(
                    *pLayout,
                    *resolved,
                    pCharacterDollEntry->rightHandFingersAsset,
                    pCharacterDollType->rightHandFingersX,
                    pCharacterDollType->rightHandFingersY);
            }

            if (leftHandDisabled || offHandWeaponGripAbove)
            {
                submitCharacterDollLayer(
                    *pLayout,
                    *resolved,
                    pCharacterDollEntry->leftHandHoldAsset,
                    pCharacterDollType->leftHandOpenX,
                    pCharacterDollType->leftHandOpenY);
            }

            continue;
        }

        if (!pLayout->primaryAsset.empty())
        {
            std::optional<GameplayHudTextureHandle> texture = context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);

            if (pLayout->interactive)
            {
                const std::string *pInteractiveAsset = context.resolveInteractiveAssetName(
                    *pLayout,
                    *resolved,
                    characterMouseX,
                    characterMouseY,
                    isLeftMousePressed);

                if (normalizedLayoutId == "characterinventorybutton"
                    && characterScreen.page == GameplayUiController::CharacterPage::Inventory
                    && !pLayout->pressedAsset.empty())
                {
                    texture = context.gameplayUiRuntime().ensureHudTextureLoaded(
                        pLayout->selectedAsset.empty() ? pLayout->pressedAsset : pLayout->selectedAsset);
                }
                else if (normalizedLayoutId == "characterstatsbutton"
                    && characterScreen.page == GameplayUiController::CharacterPage::Stats
                    && !pLayout->pressedAsset.empty())
                {
                    texture = context.gameplayUiRuntime().ensureHudTextureLoaded(
                        pLayout->selectedAsset.empty() ? pLayout->pressedAsset : pLayout->selectedAsset);
                }
                else if (normalizedLayoutId == "characterskillsbutton"
                    && characterScreen.page == GameplayUiController::CharacterPage::Skills
                    && !pLayout->pressedAsset.empty())
                {
                    texture = context.gameplayUiRuntime().ensureHudTextureLoaded(
                        pLayout->selectedAsset.empty() ? pLayout->pressedAsset : pLayout->selectedAsset);
                }
                else if (normalizedLayoutId == "characterawardsbutton"
                    && characterScreen.page == GameplayUiController::CharacterPage::Awards
                    && !pLayout->pressedAsset.empty())
                {
                    texture = context.gameplayUiRuntime().ensureHudTextureLoaded(
                        pLayout->selectedAsset.empty() ? pLayout->pressedAsset : pLayout->selectedAsset);
                }
                else if (pInteractiveAsset != nullptr)
                {
                    texture = context.gameplayUiRuntime().ensureHudTextureLoaded(*pInteractiveAsset);
                }
            }

            if (texture.has_value())
            {
                context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
            }
        }

        const std::optional<EquipmentSlot> slot = candidateSlot;

        if (slot.has_value() && pCharacter != nullptr && isVisibleInCharacterDollOverlay(*slot, characterScreen.dollJewelryOverlayOpen))
        {
            const uint32_t equippedId = equippedItemId(pCharacter->equipment, *slot);
            const ItemDefinition *pItemDefinition =
                equippedId != 0 && context.itemTable() != nullptr ? context.itemTable()->get(equippedId) : nullptr;

            if (pItemDefinition != nullptr && !pItemDefinition->iconName.empty())
            {
                const bool hasRightHandWeapon = pCharacter->equipment.mainHand != 0;
                const uint32_t dollTypeId = pCharacterDollType != nullptr ? pCharacterDollType->id : 0;
                const std::string textureName =
                    context.resolveEquippedItemHudTextureName(*pItemDefinition, dollTypeId, hasRightHandWeapon, *slot);
                const std::optional<GameplayHudTextureHandle> itemTexture =
                    context.gameplayUiRuntime().ensureItemIconTextureLoaded(textureName);

                if (itemTexture.has_value())
                {
                    const std::optional<GameplayResolvedHudLayoutElement> iconRect =
                        context.resolveCharacterEquipmentRenderRect(
                            *pLayout,
                            *pItemDefinition,
                            *itemTexture,
                            pCharacterDollEntry,
                            pCharacterDollType,
                            *slot,
                            width,
                            height);

                    if (iconRect.has_value())
                    {
                        const std::optional<InventoryItem> equippedItemState =
                            context.partyReadOnly() != nullptr
                                ? context.partyReadOnly()->equippedItem(characterSourceIndex, *slot)
                                : std::nullopt;
                        const bool rotatedCounterClockwise =
                            *slot == EquipmentSlot::OffHand && pItemDefinition->equipStat != "Shield";

                        if (!nativePaperdollComposite.has_value())
                        {
                            if (rotatedCounterClockwise)
                            {
                                context.submitHudTexturedQuadRotatedCounterClockwise(
                                    *itemTexture,
                                    iconRect->x,
                                    iconRect->y,
                                    iconRect->width,
                                    iconRect->height);
                            }
                            else
                            {
                                context.submitHudTexturedQuad(
                                    *itemTexture,
                                    iconRect->x,
                                    iconRect->y,
                                    iconRect->width,
                                    iconRect->height);
                            }

                            submitItemTintOverlay(
                                context,
                                *itemTexture,
                                iconRect->x,
                                iconRect->y,
                                iconRect->width,
                                iconRect->height,
                                rotatedCounterClockwise,
                                itemTintColorAbgr(
                                    equippedItemState ? &*equippedItemState : nullptr,
                                    pItemDefinition,
                                    characterScreenTintContext(context)));
                        }

                        const bool equipmentSlotInteractive =
                            !characterScreen.dollJewelryOverlayOpen || isJewelryOverlayEquipmentSlot(*slot);

                        if (equipmentSlotInteractive && inspectedCharacterCanAct)
                        {
                            GameplayRenderedInspectableHudItem inspectableItem = {};
                            inspectableItem.objectDescriptionId = pItemDefinition->itemId;
                            inspectableItem.hasItemState = true;

                            if (equippedItemState.has_value())
                            {
                                inspectableItem.itemState = *equippedItemState;
                            }

                            inspectableItem.sourceType = GameplayUiController::ItemInspectSourceType::Equipment;
                            inspectableItem.sourceMemberIndex = characterSourceIndex;
                            inspectableItem.equipmentSlot = *slot;
                            inspectableItem.textureName = textureName;
                            inspectableItem.textureUsesItemIconTransparency = true;
                            inspectableItem.x = iconRect->x;
                            inspectableItem.y = iconRect->y;
                            inspectableItem.width = iconRect->width;
                            inspectableItem.height = iconRect->height;
                            inspectableItem.rotatedCounterClockwise = rotatedCounterClockwise;
                            context.addRenderedInspectableHudItem(inspectableItem);
                        }
                    }
                }
            }
        }

        if (!pLayout->labelText.empty() && normalizedLayoutId != "characterawardslist")
        {
            UiLayoutManager::LayoutElement layoutForRender = *pLayout;

            if (normalizedLayoutId == "characterstatsskillpointsvalue"
                || normalizedLayoutId == "characterskillsskillpointsvalue")
            {
                layoutForRender.textColorAbgr = skillPointsValueColorAbgr;
            }
            else if (normalizedLayoutId == "characterskillstechpointsvalue")
            {
                layoutForRender.textColorAbgr = pCharacter != nullptr && pCharacter->techPoints > 0
                    ? GameplayUiSkin::Bonus
                    : GameplayUiSkin::Ivory;
            }
            else if (normalizedLayoutId == "characterstatexperiencevalue")
            {
                layoutForRender.textColorAbgr = experienceValueColorAbgr;
            }
            else if (const auto labelColor = statLabelColors.find(normalizedLayoutId);
                labelColor != statLabelColors.end())
            {
                layoutForRender.textColorAbgr = labelColor->second;
            }

            std::string label = pLayout->labelText;

            if (normalizedLayoutId == "characterstatconditionlabel" && conditionRow)
            {
                label = Engine::localizeKnown(conditionRow->label);
            }
            else if (normalizedLayoutId == "characterstatquickspelllabel" && quickSpellRow)
            {
                label = Engine::localizeKnown(quickSpellRow->label);
            }
            else if (normalizedLayoutId == "characterstatspellpointslabel" && pCharacter != nullptr)
            {
                if (const ClassResourceDefinition *pClassBar = classResourceOf(*pCharacter))
                {
                    label = Engine::localize(pClassBar->name);
                }
            }

            label = replaceAllText(label, "{gold}", std::to_string(party.gold()));
            label = replaceAllText(label, "{food}", std::to_string(party.food()));
            // The inventory page's item search takes the right of the bar from the death count.
            if (label.find("{run_deaths}") != std::string::npos)
            {
                const std::optional<int> deaths = characterScreen.page == GameplayUiController::CharacterPage::Inventory
                        && !context.isAdventurersInnCharacterSourceActive()
                    ? std::nullopt
                    : party.rules().experience.runDeaths();
                label = replaceAllText(label, "{run_deaths}",
                    deaths ? Engine::tr("Death Count: {count}", {{"count", *deaths}}) : std::string());
            }
            label = replaceAllText(label, "{character_name}", pCharacter != nullptr ? pCharacter->name : "");
            label = replaceAllText(label, "{character_class}", pCharacter != nullptr
                ? Engine::tr("the {class}", {{"class", party.rules().classes.displayName(party, *pCharacter)}})
                : "");
            label = replaceAllText(
                label,
                "{stats_skill_points}",
                Engine::tr("Skill Points: {points}",
                    {{"points", pCharacter != nullptr ? pCharacter->skillPoints : 0u}}));
            label = replaceAllText(
                label,
                "{stats_skill_points_value}",
                pCharacter != nullptr ? std::to_string(pCharacter->skillPoints) : "0");
            label = replaceAllText(
                label,
                "{tech_points_value}",
                pCharacter != nullptr ? std::to_string(pCharacter->techPoints) : "0");
            label = replaceAllText(
                label,
                "{character_class_race}",
                pCharacter != nullptr ? party.rules().classes.displayName(party, *pCharacter) : "");
            const ClassResourceDefinition *pQuickClassBar =
                pCharacter != nullptr ? classResourceOf(*pCharacter) : nullptr;
            label = replaceAllText(
                label,
                "{quick_stats}",
                pQuickClassBar != nullptr
                    ? Engine::tr("HP {health}/{maximumHealth}\n{bar} {amount}/{maximum}",
                        {{"health", pCharacter->health}, {"maximumHealth", pCharacter->maxHealth},
                            {"bar", Engine::localize(pQuickClassBar->name)},
                            {"amount", int(pCharacter->classResource)}, {"maximum", int(pQuickClassBar->maximum)}})
                : pCharacter != nullptr
                    ? Engine::tr("HP {health}/{maximumHealth}\nSP {spellPoints}/{maximumSpellPoints}",
                        {{"health", pCharacter->health}, {"maximumHealth", pCharacter->maxHealth},
                            {"spellPoints", pCharacter->spellPoints},
                            {"maximumSpellPoints", pCharacter->maxSpellPoints}})
                    : "");
            label = replaceAllText(label, "{might_value}", mightValue);
            label = replaceAllText(label, "{intellect_value}", intellectValue);
            label = replaceAllText(label, "{personality_value}", personalityValue);
            label = replaceAllText(label, "{endurance_value}", enduranceValue);
            label = replaceAllText(label, "{accuracy_value}", accuracyValue);
            label = replaceAllText(label, "{speed_value}", speedValue);
            label = replaceAllText(label, "{luck_value}", luckValue);
            label = replaceAllText(label, "{hit_points_value}", hitPointsValue);
            label = replaceAllText(label, "{spell_points_value}", spellPointsValue);
            label = replaceAllText(label, "{armor_class_value}", armorClassValue);
            label = replaceAllText(label, "{condition_value}", conditionValue);
            label = replaceAllText(label, "{quick_spell_value}", quickSpellValue);
            const std::array<const std::optional<CharacterStatRowText> *, 4> powerRowTexts = {
                &conditionRow, &quickSpellRow, &spellPowerRow, &vitalityRow};

            for (size_t index = 0; index < powerRowTexts.size(); ++index)
            {
                const std::optional<CharacterStatRowText> &row = *powerRowTexts[index];
                const std::string number = std::to_string(index + 1);
                label = replaceAllText(label, "{power_row_" + number + "_label}",
                    row ? Engine::localizeKnown(row->label) : std::string());
                label = replaceAllText(label, "{power_row_" + number + "_value}",
                    row ? Engine::localizeKnown(row->value) : std::string());
            }
            label = replaceAllText(label, "{age_value}", ageValue);
            label = replaceAllText(label, "{level_value}", levelValue);
            label = replaceAllText(label, "{experience_value}", experienceValue);
            label = replaceAllText(label, "{attack_value}", attackValue);
            label = replaceAllText(label, "{melee_damage_value}", meleeDamageValue);
            label = replaceAllText(label, "{shoot_value}", shootValue);
            label = replaceAllText(label, "{ranged_damage_value}", rangedDamageValue);
            label = replaceAllText(label, "{fire_resistance_value}", fireResistanceValue);
            label = replaceAllText(label, "{air_resistance_value}", airResistanceValue);
            label = replaceAllText(label, "{water_resistance_value}", waterResistanceValue);
            label = replaceAllText(label, "{earth_resistance_value}", earthResistanceValue);
            label = replaceAllText(label, "{mind_resistance_value}", mindResistanceValue);
            label = replaceAllText(label, "{body_resistance_value}", bodyResistanceValue);
            label = replaceAllText(label, "{awards}", awards);
            label = replaceAllText(label, "{award_detail}", "");
            label = replaceAllText(label, "{inventory_info}", inventoryInfo);

            if (label.find('{') != std::string::npos)
            {
                label.clear();
            }

            // A long class name ("the Elder Priest of the Light", MAW's classes) shrinks to its label rather than
            // run under the skill points (audit STD2-U4); clear of a bitmap font's snap up to a whole scale.
            if (normalizedLayoutId == "characterstatsclasslabel" || normalizedLayoutId == "characterskillsclasslabel")
            {
                const float naturalWidth =
                    context.measureHudTextWidth(layoutForRender.fontName, label) * layoutForRender.textScale;
                const float available = resolved->width / resolved->scale - 2;

                if (naturalWidth > available)
                {
                    layoutForRender.textScale *= std::max(0.5f, available / naturalWidth);
                    const float fontScale = resolved->scale * layoutForRender.textScale;

                    if (fontScale >= 1.0f && std::round(fontScale) > fontScale
                        && std::round(fontScale) - fontScale <= 0.1f)
                    {
                        layoutForRender.textScale = (std::round(fontScale) - 0.11f) / resolved->scale;
                    }
                }
            }

            SplitCharacterStatValue splitValue = {};

            if (tryGetSplitCharacterStatValue(normalizedLayoutId, summary, splitValue))
            {
                splitValue.actualText = gameRulesFor(&party).skills.statValueText(splitValue.actualText);
                splitValue.baseText = gameRulesFor(&party).skills.statValueText(splitValue.baseText);

                if (const auto cut = resistanceCuts.find(normalizedLayoutId); cut != resistanceCuts.end())
                {
                    char percent[16] = {};
                    std::snprintf(percent, sizeof(percent), "%.1f%%  ", cut->second.percent);
                    splitValue.prefixText = percent;
                    // MAW shows the value green when an item's enchantment raises it (zzMaw-Stats.lua:884-890).
                    splitValue.actualColorAbgr =
                        cut->second.raisedByItem ? GameplayUiSkin::Bonus : layoutForRender.textColorAbgr;
                }
                renderSplitCharacterStatLabel(layoutForRender, *resolved, splitValue);
            }
            else
            {
                const bool skillGroup = normalizedLayoutId.starts_with("characterskills")
                    && (normalizedLayoutId.find("weapons") != std::string::npos
                        || normalizedLayoutId.find("magic") != std::string::npos
                        || normalizedLayoutId.find("armor") != std::string::npos
                        || normalizedLayoutId.find("misc") != std::string::npos);
                context.renderLayoutLabel(layoutForRender, *resolved, label, true,
                    skillGroup && skillViewport ? &*skillViewport : nullptr);
            }
        }
    }

    if (!renderAboveHud && (characterScreen.page == GameplayUiController::CharacterPage::Awards
        || characterScreen.page == GameplayUiController::CharacterPage::Skills))
    {
        const std::optional<GameplayResolvedHudLayoutElement> page = context.resolveHudLayoutElement(
            characterScreen.page == GameplayUiController::CharacterPage::Awards
                ? "CharacterAwardsPage" : "CharacterSkillsPage", width, height, 0, 0);
        if (page)
        {
            const float unit = page->scale;
            submitSolidHudQuad("__obsidian_section_rule__", page->x + 18 * unit, page->y + 36 * unit,
                432 * unit, unit, 0x907d9aabu);
            if (characterScreen.page == GameplayUiController::CharacterPage::Awards)
            {
                const float x = page->x + 18 * unit;
                const float y = page->y + 42 * unit;
                const float w = 426 * unit;
                const float h = 264 * unit;
                for (const GameplayResolvedHudLayoutElement &edge : {
                    GameplayResolvedHudLayoutElement{x, y, w, unit, unit}, {x, y + h, w, unit, unit},
                    {x, y, unit, h, unit}, {x + w, y, unit, h, unit}})
                {
                    submitSolidHudQuad("__obsidian_section_rule__", edge.x, edge.y, edge.width, edge.height, 0x907d9aabu);
                }
            }
        }
    }

    if (characterScreen.page == GameplayUiController::CharacterPage::Awards
        && !isAdventurersInnRoster)
    {
        const UiLayoutManager::LayoutElement *pAwardsListLayout =
            context.findHudLayoutElement("CharacterAwardsList");

        if (pAwardsListLayout != nullptr && shouldRenderInCurrentPass(pAwardsListLayout->zIndex))
        {
            renderCharacterAwardsList(context, pCharacter, &party, width, height);
        }
    }

    if (characterScreen.page == GameplayUiController::CharacterPage::Inventory
        && pCharacter != nullptr
        && context.itemTable() != nullptr
        && !isAdventurersInnRoster)
    {
        const UiLayoutManager::LayoutElement *pInventoryGridLayout = context.findHudLayoutElement("CharacterInventoryGrid");

        if (pInventoryGridLayout != nullptr && shouldRenderInCurrentPass(pInventoryGridLayout->zIndex))
        {
            const std::optional<GameplayResolvedHudLayoutElement> resolvedInventoryGrid =
                context.resolveHudLayoutElement(
                    "CharacterInventoryGrid",
                    width,
                    height,
                    pInventoryGridLayout->width,
                    pInventoryGridLayout->height);

            // The item search dims the items it leaves out, in every bag.
            const std::optional<ItemSearch::Query> searchQuery =
                GameplayHudOverlaySupport::inventorySearchQuery(context);
            // One bag's items on its grid, each inspected with its actions in the bag it lies in. A scrolling grid
            // (a pouch's tab) names the rows it shows as `clipTop` and `clipBottom` on screen: items outside them are
            // left out and one across an edge is cut there.
            const auto renderBagItems =
                [&context, &searchQuery, pCharacter, characterSourceIndex, inspectedCharacterCanAct, width](
                    const std::vector<InventoryItem> &items,
                    const InventoryGridMetrics &gridMetrics,
                    uint8_t bag,
                    std::optional<float> clipTop = std::nullopt,
                    std::optional<float> clipBottom = std::nullopt)
                {
                    for (const InventoryItem &item : items)
                    {
                        const ItemDefinition *pItemDefinition = context.itemTable()->get(item.objectDescriptionId);

                        if (pItemDefinition == nullptr || pItemDefinition->iconName.empty())
                        {
                            continue;
                        }

                        // The item's cells on screen, cut to the rows shown.
                        float cellsTop = gridMetrics.y + float(item.gridY) * gridMetrics.cellHeight;
                        float cellsBottom = cellsTop + float(item.height) * gridMetrics.cellHeight;

                        if (clipTop && clipBottom)
                        {
                            cellsTop = std::max(cellsTop, *clipTop);
                            cellsBottom = std::min(cellsBottom, *clipBottom);

                            if (cellsBottom - cellsTop < 0.5f)
                            {
                                continue;
                            }
                        }

                        const std::optional<GameplayHudTextureHandle> itemTexture =
                            context.gameplayUiRuntime().ensureItemIconTextureLoaded(pItemDefinition->iconName);

                        if (!itemTexture.has_value())
                        {
                            continue;
                        }

                        const float itemWidth =
                            static_cast<float>(itemTexture->width) * gridMetrics.scale
                                * pItemDefinition->inventoryDrawScale;
                        const float itemHeight =
                            static_cast<float>(itemTexture->height) * gridMetrics.scale
                                * pItemDefinition->inventoryDrawScale;
                        const InventoryItemScreenRect itemRect =
                            computeInventoryItemScreenRect(gridMetrics, item, itemWidth, itemHeight);
                        // An icon reaching past the rows shown (a tall icon, one overhanging its cells at the
                        // top or bottom row) draws with its glow and tint like any other, cut at them by a scissor.
                        GameplayResolvedHudLayoutElement rowsShown = {};
                        const GameplayResolvedHudLayoutElement *pClip = nullptr;

                        if (clipTop && clipBottom
                            && (itemRect.y < *clipTop || itemRect.y + itemRect.height > *clipBottom))
                        {
                            rowsShown.width = float(width);
                            rowsShown.y = *clipTop;
                            rowsShown.height = *clipBottom - *clipTop;
                            pClip = &rowsShown;
                        }

                        if (searchQuery
                            && !ItemSearch::matches(*searchQuery,
                                GameplayHudOverlaySupport::itemSearchText(context, item, pCharacter)))
                        {
                            GameplayHudOverlaySupport::renderSearchDimmedItem(
                                context, *itemTexture, itemRect.x, itemRect.y, itemRect.width, itemRect.height, pClip);
                        }
                        else
                        {
                            GameplayHudOverlaySupport::renderItemRarityGlow(context, item, *itemTexture, itemRect.x,
                                itemRect.y, itemRect.width, itemRect.height, gridMetrics.scale, pClip);
                            GameplayHudBatchQuad icon;
                            icon.textureHandle = itemTexture->textureHandle;
                            icon.x = itemRect.x;
                            icon.y = itemRect.y;
                            icon.width = itemRect.width;
                            icon.height = itemRect.height;
                            GameplayHudOverlaySupport::clipHudQuad(icon, pClip);
                            context.gameplayUiRuntime().submitHudQuadBatch(
                                std::span<const GameplayHudBatchQuad>(&icon, 1));
                            submitItemTintOverlay(
                                context,
                                *itemTexture,
                                itemRect.x,
                                itemRect.y,
                                itemRect.width,
                                itemRect.height,
                                false,
                                itemTintColorAbgr(&item, pItemDefinition, characterScreenTintContext(context)),
                                pClip);
                        }

                        if (item.stolen && cellsBottom - cellsTop >= gridMetrics.cellHeight * 0.6f)
                        {
                            GameplayHudOverlaySupport::renderContrabandMark(context,
                                gridMetrics.x + float(item.gridX + item.width) * gridMetrics.cellWidth,
                                cellsTop, std::min(gridMetrics.cellWidth, gridMetrics.cellHeight));
                        }

                        if (inspectedCharacterCanAct)
                        {
                            GameplayRenderedInspectableHudItem inspectableItem = {};
                            inspectableItem.objectDescriptionId = item.objectDescriptionId;
                            inspectableItem.hasItemState = true;
                            inspectableItem.itemState = item;
                            inspectableItem.sourceType =
                                context.isAdventurersInnCharacterSourceActive()
                                    ? GameplayUiController::ItemInspectSourceType::None
                                    : GameplayUiController::ItemInspectSourceType::Inventory;
                            inspectableItem.sourceMemberIndex = characterSourceIndex;
                            inspectableItem.sourceGridX = item.gridX;
                            inspectableItem.sourceGridY = item.gridY;
                            inspectableItem.sourceBag = bag;
                            inspectableItem.textureName = pItemDefinition->iconName;
                            inspectableItem.textureUsesItemIconTransparency = true;
                            // The item's grid cells answer a right-click, as a left-click picks by them, not only
                            // its icon's opaque pixels (OY-220).
                            inspectableItem.x = gridMetrics.x + float(item.gridX) * gridMetrics.cellWidth;
                            inspectableItem.y = cellsTop;
                            inspectableItem.width = float(item.width) * gridMetrics.cellWidth;
                            inspectableItem.height = cellsBottom - cellsTop;
                            inspectableItem.wholeAreaHits = true;
                            context.addRenderedInspectableHudItem(inspectableItem);
                        }
                    }
                };

            const std::optional<ItemPouch> shownPouch = GameplayHudOverlaySupport::inventoryPouchShown(context);

            if (resolvedInventoryGrid.has_value() && shownPouch)
            {
                // The party's pouch in the bags' place: one grid without dividers, scrolled by rows.
                const GameplayResolvedHudLayoutElement &grid = *resolvedInventoryGrid;
                const uint8_t bag = InventoryBags::pouchBag(*shownPouch);
                const InventoryBagOverview::Slot slot = GameplayHudOverlaySupport::pouchSlot(
                    context, characterScreen.inventoryPouch, *shownPouch, grid);
                GameplayHudOverlaySupport::renderPouchFrame(context, grid, slot,
                    GameplayHudOverlaySupport::pouchMaximumFirstRow(context, *shownPouch));
                renderBagItems(party.pouchItems(*shownPouch),
                    computeInventoryGridMetrics(slot.x, slot.y - float(slot.firstRow) * slot.cellHeight(),
                        slot.width, slot.height, grid.scale * slot.fraction, slot.columns, slot.rows),
                    bag, slot.y, slot.y + slot.height);
                renderBagOverviewDropPreview(context, grid, slot, party, characterSourceIndex, bag, characterMouseX,
                    characterMouseY);
            }
            else if (resolvedInventoryGrid.has_value() && GameplayHudOverlaySupport::bagOverviewActive(context))
            {
                const GameplayResolvedHudLayoutElement &grid = *resolvedInventoryGrid;
                GameplayHudOverlaySupport::renderBagOverview(context, grid, *pCharacter,
                    [&](const InventoryBagOverview::Slot &slot, uint8_t bag)
                    {
                        renderBagItems(InventoryBags::itemsInBag(*pCharacter, bag),
                            computeInventoryGridMetrics(slot.x, slot.y, slot.width, slot.height,
                                grid.scale * slot.fraction),
                            bag);
                    });

                const int firstBag = InventoryBagOverview::firstBag(*pCharacter);

                for (int bag = firstBag; bag < firstBag + InventoryBagOverview::Bags; ++bag)
                {
                    renderBagOverviewDropPreview(context, grid, InventoryBagOverview::slot(grid, bag), party,
                        characterSourceIndex, uint8_t(bag), characterMouseX, characterMouseY);
                }
            }
            else if (resolvedInventoryGrid.has_value())
            {
                const InventoryGridMetrics gridMetrics = computeInventoryGridMetrics(
                    resolvedInventoryGrid->x,
                    resolvedInventoryGrid->y,
                    resolvedInventoryGrid->width,
                    resolvedInventoryGrid->height,
                    resolvedInventoryGrid->scale);
                renderBagItems(pCharacter->inventory, gridMetrics, pCharacter->rulesetState.currentBag);
            }
        }
    }

    const bool isInventorySpellTargetMode =
        context.utilitySpellOverlayReadOnly().active
        && context.utilitySpellOverlayReadOnly().mode == GameplayUiController::UtilitySpellOverlayMode::InventoryTarget
        && characterScreen.page == GameplayUiController::CharacterPage::Inventory
        && pCharacter != nullptr;

    if (renderAboveHud && isInventorySpellTargetMode)
    {
        const uint32_t pickerColor = makeAbgrColor(255, 255, 155);
        const uint32_t shadowColor = 0xc0000000u;
        const float overlayScale = std::clamp(baseScale, 0.75f, MaxUiScale);
        const GameplayRenderedInspectableHudItem *pHoveredItem = nullptr;

        for (auto it = context.renderedInspectableHudItems().rbegin();
             it != context.renderedInspectableHudItems().rend();
             ++it)
        {
            if (it->sourceMemberIndex != characterSourceIndex)
            {
                continue;
            }

            // A spell takes a worn item or one of the open bag, not of another bag in the overview.
            if ((it->sourceType != GameplayUiController::ItemInspectSourceType::Inventory
                    && it->sourceType != GameplayUiController::ItemInspectSourceType::Equipment)
                || (it->sourceType == GameplayUiController::ItemInspectSourceType::Inventory
                    && it->sourceBag != pCharacter->rulesetState.currentBag))
            {
                continue;
            }

            const bool isHovered =
                it->sourceType == GameplayUiController::ItemInspectSourceType::Equipment
                    ? context.isOpaqueHudPixelAtPoint(*it, characterMouseX, characterMouseY)
                    : characterMouseX >= it->x
                        && characterMouseX < it->x + it->width
                        && characterMouseY >= it->y
                        && characterMouseY < it->y + it->height;

            if (isHovered)
            {
                pHoveredItem = &*it;
                break;
            }
        }

        if (pHoveredItem != nullptr)
        {
            renderInventoryTargetFrame(
                pHoveredItem->x,
                pHoveredItem->y,
                pHoveredItem->width,
                pHoveredItem->height,
                overlayScale,
                pickerColor,
                shadowColor);
        }

        renderInventoryTargetCrosshair(
            characterMouseX,
            characterMouseY,
            overlayScale,
            pickerColor,
            shadowColor);

        UiLayoutManager::LayoutElement promptLayout = {};
        promptLayout.fontName = "arrus";
        promptLayout.textColorAbgr = pickerColor;
        promptLayout.textAlignX = UiLayoutManager::TextAlignX::Center;
        promptLayout.textAlignY = UiLayoutManager::TextAlignY::Top;
        GameplayResolvedHudLayoutElement promptRect = {};
        promptRect.x = uiViewport.x;
        promptRect.y = uiViewport.y + std::round(18.0f * overlayScale);
        promptRect.width = uiViewport.width;
        promptRect.height = std::round(24.0f * overlayScale);
        promptRect.scale = overlayScale;
        context.renderLayoutLabel(promptLayout, promptRect, Engine::tr("Select item target  LMB cast  Esc cancel"));
    }

    const auto renderSkillGroup =
        [&context, width, height, &hasVisibleCharacterAncestors, &shouldRenderInCurrentPass, skillRowHeight, &skillViewport](
            const char *pRegionId,
            const char *pLevelHeaderId,
            const std::vector<CharacterSkillUiRow> &rows)
        {
            const UiLayoutManager::LayoutElement *pRegionLayout = context.findHudLayoutElement(pRegionId);
            const UiLayoutManager::LayoutElement *pLevelLayout = context.findHudLayoutElement(pLevelHeaderId);

            if (pRegionLayout == nullptr
                || pLevelLayout == nullptr
                || !hasVisibleCharacterAncestors(*pRegionLayout)
                || !shouldRenderInCurrentPass(pRegionLayout->zIndex))
            {
                return;
            }

            const std::optional<GameplayResolvedHudLayoutElement> resolvedRegion =
                context.resolveHudLayoutElement(pRegionId, width, height, pRegionLayout->width, pRegionLayout->height);
            const std::optional<GameplayResolvedHudLayoutElement> resolvedLevelHeader =
                context.resolveHudLayoutElement(pLevelHeaderId, width, height, pLevelLayout->width, pLevelLayout->height);

            if (!resolvedRegion.has_value() || !resolvedLevelHeader.has_value())
            {
                return;
            }

            const float rowHeightPixels = skillRowHeight * resolvedRegion->scale;
            // A group with a switch row starts every name right of the switches' gems.
            const bool groupHasSwitch = std::any_of(rows.begin(), rows.end(),
                [](const CharacterSkillUiRow &row) { return row.switchOn.has_value(); });
            const float nameLeft = resolvedRegion->x
                + (groupHasSwitch ? GameplayHudOverlaySupport::SkillSwitchIndent * resolvedRegion->scale : 0.0f);
            const float defaultNameWidth =
                std::max(0.0f, resolvedLevelHeader->x - nameLeft - 6.0f * resolvedRegion->scale);
            // The raise cost tag sits just left of the level, in the gap before the right-aligned number.
            constexpr float RaiseCostScale = 0.7f;
            const std::vector<CharacterSkillUiRow> displayRows =
                rows.empty() ? std::vector<CharacterSkillUiRow>{{"", Engine::tr("None"), "", false}} : rows;

            for (size_t rowIndex = 0; rowIndex < displayRows.size(); ++rowIndex)
            {
                const CharacterSkillUiRow &row = displayRows[rowIndex];
                // A switched-off skill reads dimmed unless it can be raised.
                const uint32_t textColorAbgr = row.upgradeable ? GameplayUiSkin::Learnable
                    : row.switchOn == false                    ? SkillSwitchedOffText
                                                               : GameplayUiSkin::Ivory;
                // An item's or follower's bonus follows the trained level in the bonus colour ("5+2", issue #75): the
                // level keeps the row's colour and stays the one raising costs and teachers read.
                const std::string bonusText = row.levelBonus != 0 && !row.level.empty()
                    ? formatQuickReferenceSignedValue(row.levelBonus)
                    : std::string();
                const float levelScale = resolvedLevelHeader->scale;
                const float bonusWidth = context.measureHudTextWidth("Lucida", bonusText) * levelScale;
                const float levelRight = resolvedLevelHeader->x + resolvedLevelHeader->width;
                const float levelLeft =
                    levelRight - context.measureHudTextWidth("Lucida", row.level) * levelScale - bonusWidth;
                const float raiseCostRight = levelLeft - 8.0f * levelScale;
                const float raiseCostLeft = raiseCostRight
                    - context.measureHudTextWidth("Lucida", row.raiseCost) * RaiseCostScale * resolvedRegion->scale;
                const float nameRight = row.raiseCost.empty() ? levelLeft : raiseCostLeft;
                const float nameWidth =
                    std::clamp(nameRight - nameLeft - 6.0f * resolvedRegion->scale, 0.0f, defaultNameWidth);

                UiLayoutManager::LayoutElement nameLayout = {};
                nameLayout.fontName = "Lucida";
                nameLayout.textScale = 1.0f;
                const float textWidth = context.measureHudTextWidth("Lucida", row.label);
                if (textWidth > 0)
                {
                    nameLayout.textScale = std::min(1.0f, (nameWidth / resolvedRegion->scale - 1.0f) / textWidth);
                }
                nameLayout.textColorAbgr = textColorAbgr;
                nameLayout.textAlignX = UiLayoutManager::TextAlignX::Left;
                nameLayout.textAlignY = UiLayoutManager::TextAlignY::Middle;
                GameplayResolvedHudLayoutElement nameResolved = {};
                nameResolved.x = nameLeft;
                nameResolved.y = resolvedRegion->y + static_cast<float>(rowIndex) * rowHeightPixels;
                nameResolved.width = nameWidth;
                nameResolved.height = rowHeightPixels;
                nameResolved.scale = resolvedRegion->scale;
                context.renderLayoutLabel(nameLayout, nameResolved, row.label, false,
                    skillViewport ? &*skillViewport : nullptr);

                if (row.switchOn)
                {
                    GameplayHudOverlaySupport::renderSkillSwitchGem(context, *row.switchOn, resolvedRegion->x,
                        nameResolved.y + rowHeightPixels * 0.5f, resolvedRegion->scale,
                        skillViewport ? &*skillViewport : nullptr);
                }

                if (!row.raiseCost.empty())
                {
                    UiLayoutManager::LayoutElement costLayout = {};
                    costLayout.fontName = "Lucida";
                    costLayout.textScale = RaiseCostScale;
                    constexpr uint32_t DimIvory = 0xff8a9aa0u;
                    costLayout.textColorAbgr = row.raiseCostShared ? GameplayUiSkin::Bonus : DimIvory;
                    costLayout.textAlignX = UiLayoutManager::TextAlignX::Right;
                    costLayout.textAlignY = UiLayoutManager::TextAlignY::Middle;
                    GameplayResolvedHudLayoutElement costResolved = nameResolved;
                    costResolved.x = raiseCostLeft - 2.0f * resolvedRegion->scale;
                    costResolved.width = raiseCostRight - costResolved.x;
                    context.renderLayoutLabel(costLayout, costResolved, row.raiseCost, false,
                        skillViewport ? &*skillViewport : nullptr);
                }

                if (!row.level.empty())
                {
                    UiLayoutManager::LayoutElement levelLayout = {};
                    levelLayout.fontName = "Lucida";
                    levelLayout.textScale = 1.0f;
                    levelLayout.textColorAbgr = textColorAbgr;
                    levelLayout.textAlignX = UiLayoutManager::TextAlignX::Right;
                    levelLayout.textAlignY = UiLayoutManager::TextAlignY::Middle;
                    // A three-digit level beside a bonus ("111+14") is wider than the header: the box grows left
                    // to the measured start, where the cost tag already stands aside, so no digit is clamped off.
                    GameplayResolvedHudLayoutElement levelResolved = {};
                    levelResolved.x = std::min(resolvedLevelHeader->x, levelLeft - 2.0f * levelScale);
                    levelResolved.y = nameResolved.y;
                    levelResolved.width = levelRight - bonusWidth - levelResolved.x;
                    levelResolved.height = rowHeightPixels;
                    levelResolved.scale = resolvedLevelHeader->scale;
                    context.renderLayoutLabel(levelLayout, levelResolved, row.level, false,
                        skillViewport ? &*skillViewport : nullptr);

                    if (!bonusText.empty())
                    {
                        UiLayoutManager::LayoutElement bonusLayout = levelLayout;
                        bonusLayout.textColorAbgr =
                            row.levelBonus > 0 ? GameplayUiSkin::Bonus : GameplayUiSkin::Penalty;
                        GameplayResolvedHudLayoutElement bonusResolved = levelResolved;
                        bonusResolved.x = levelRight - bonusWidth;
                        bonusResolved.width = bonusWidth;
                        context.renderLayoutLabel(bonusLayout, bonusResolved, bonusText, false,
                            skillViewport ? &*skillViewport : nullptr);
                    }
                }
            }
        };

    renderSkillGroup("CharacterSkillsWeaponsListRegion", "CharacterSkillsWeaponsLevelHeader", skillUiData.weaponRows);
    renderSkillGroup("CharacterSkillsMagicListRegion", "CharacterSkillsMagicLevelHeader", skillUiData.magicRows);
    renderSkillGroup("CharacterSkillsArmorListRegion", "CharacterSkillsArmorLevelHeader", skillUiData.armorRows);
    renderSkillGroup("CharacterSkillsMiscListRegion", "CharacterSkillsMiscLevelHeader", skillUiData.miscRows);
    renderSkillGroup("CharacterSkillsTechListRegion", "CharacterSkillsTechLevelHeader", skillUiData.techRows);

    // An Elementalist's rotation switch, right-aligned on the Magic heading: "Rotation" and its gem.
    if (skillUiData.rotationOn && characterScreen.page == GameplayUiController::CharacterPage::Skills)
    {
        const std::optional<GameplayHudOverlaySupport::SkillRotationSwitchRect> rotationSwitch =
            GameplayHudOverlaySupport::skillRotationSwitchRect(context, width, height);
        const UiLayoutManager::LayoutElement *pMagicListLayout =
            context.findHudLayoutElement("CharacterSkillsMagicListRegion");

        if (rotationSwitch && pMagicListLayout != nullptr && hasVisibleCharacterAncestors(*pMagicListLayout)
            && shouldRenderInCurrentPass(pMagicListLayout->zIndex))
        {
            const float scale = rotationSwitch->scale;
            UiLayoutManager::LayoutElement labelLayout = {};
            labelLayout.fontName = "Lucida";
            labelLayout.textScale = GameplayHudOverlaySupport::SkillRotationLabelScale;
            labelLayout.textColorAbgr = *skillUiData.rotationOn ? GameplayUiSkin::Ivory : SkillSwitchedOffText;
            labelLayout.textAlignX = UiLayoutManager::TextAlignX::Right;
            labelLayout.textAlignY = UiLayoutManager::TextAlignY::Middle;
            GameplayResolvedHudLayoutElement labelResolved = {};
            labelResolved.x = rotationSwitch->labelLeft;
            labelResolved.y = rotationSwitch->y;
            labelResolved.width = rotationSwitch->gemX - 4.0f * scale - rotationSwitch->labelLeft;
            labelResolved.height = rotationSwitch->height;
            labelResolved.scale = scale;
            context.renderLayoutLabel(labelLayout, labelResolved, Engine::tr("Rotation"), false,
                skillViewport ? &*skillViewport : nullptr);
            GameplayHudOverlaySupport::renderSkillSwitchGem(context, *skillUiData.rotationOn, rotationSwitch->gemX,
                rotationSwitch->y + rotationSwitch->height * 0.5f, scale, skillViewport ? &*skillViewport : nullptr);
        }
    }

    if (!renderAboveHud && characterScreen.page == GameplayUiController::CharacterPage::Skills && skillViewport)
    {
        const float content = context.characterSkillsContentHeight(width, height);
        const float visible = skillViewport->height / skillViewport->scale;
        const float maximum = std::max(0.0f, content - visible);
        GameplayUiSkin::renderScrollbar(context, *skillViewport,
            maximum > 0 ? characterScreen.skillScrollOffset / maximum : 0,
            content > 0 ? std::min(1.0f, visible / content) : 1,
            characterScreen.scrollDragOffset.has_value());
    }

    if (isAdventurersInnRoster && renderAboveHud)
    {
        const std::vector<AdventurersInnMember> &innMembers = party.adventurersInnMembers();
        const size_t maximumScrollOffset =
            innMembers.size() > AdventurersInnVisibleCount ? innMembers.size() - AdventurersInnVisibleCount : 0;
        const size_t scrollOffset = std::min(characterScreen.adventurersInnScrollOffset, maximumScrollOffset);
        const std::optional<GameplayHudFontHandle> font = context.findHudFont("SMALLNUM");
        const auto formatSignedValue = [](const std::string &value) -> std::string
        {
            int parsedValue = 0;
            return tryParseInteger(value, parsedValue) && parsedValue > 0 ? "+" + value : value;
        };
        const auto renderInnLabel =
            [&context, baseScale](const std::string &text, float x, float y, float rectWidth, float rectHeight)
            {
                UiLayoutManager::LayoutElement layout = {};
                layout.fontName = "SMALLNUM";
                layout.textColorAbgr = AdventurersInnTextColorAbgr;
                layout.textAlignX = UiLayoutManager::TextAlignX::Left;
                layout.textAlignY = UiLayoutManager::TextAlignY::Top;

                GameplayResolvedHudLayoutElement resolved = {};
                resolved.x = std::round(x * baseScale);
                resolved.y = std::round(y * baseScale);
                resolved.width = rectWidth * baseScale;
                resolved.height = rectHeight * baseScale;
                resolved.scale = baseScale;
                context.renderLayoutLabel(layout, resolved, text);
            };

        for (size_t visibleIndex = 0; visibleIndex < AdventurersInnVisibleCount; ++visibleIndex)
        {
            const size_t innIndex = scrollOffset + visibleIndex;

            const size_t column = visibleIndex % AdventurersInnVisibleColumns;
            const size_t row = visibleIndex / AdventurersInnVisibleColumns;
            const float portraitX =
                uiViewport.x
                + (AdventurersInnPortraitX
                    + static_cast<float>(column) * (AdventurersInnPortraitWidth + AdventurersInnPortraitGapX)) * baseScale;
            const float portraitY =
                uiViewport.y
                + (AdventurersInnPortraitY
                    + static_cast<float>(row) * (AdventurersInnPortraitHeight + AdventurersInnPortraitGapY)) * baseScale;
            const float portraitWidth = AdventurersInnPortraitWidth * baseScale;
            const float portraitHeight = AdventurersInnPortraitHeight * baseScale;
            const bool occupied = innIndex < innMembers.size();
            const bool selected = occupied && innIndex == characterScreen.sourceIndex;
            const bool hovered = occupied && characterMouseX >= portraitX && characterMouseX < portraitX + portraitWidth
                && characterMouseY >= portraitY && characterMouseY < portraitY + portraitHeight;
            const GameplayResolvedHudLayoutElement slot = {portraitX - baseScale, portraitY - baseScale,
                portraitWidth + 2 * baseScale, portraitHeight + 2 * baseScale, baseScale};
            GameplayUiSkin::renderTexture(context,
                hovered || selected ? "obsidian_follower_slot_hover" : "obsidian_follower_slot_normal", slot);
            if (!occupied)
            {
                continue;
            }
            std::string portraitTextureName = npcPortraitTextureName(innMembers[innIndex].portraitPictureId);

            if (portraitTextureName.empty())
            {
                portraitTextureName = context.resolvePortraitTextureName(innMembers[innIndex].character);
            }

            const std::optional<GameplayHudTextureHandle> portraitTexture =
                context.gameplayUiRuntime().ensureHudTextureLoaded(portraitTextureName);

            if (portraitTexture.has_value())
            {
                context.submitHudTexturedQuad(
                    *portraitTexture,
                    portraitX,
                    portraitY,
                    portraitWidth,
                    portraitHeight);
            }

            if (selected)
            {
                const std::optional<GameplayHudTextureHandle> selectionTexture =
                    context.gameplayUiRuntime().ensureSolidHudTextureLoaded(
                        "__obsidian_guild_selection__",
                        GameplayUiSkin::Gold);

                if (selectionTexture.has_value())
                {
                    const float thickness = std::max(1.0f, baseScale);
                    context.submitHudTexturedQuad(
                        *selectionTexture,
                        portraitX - thickness,
                        portraitY - thickness,
                        portraitWidth + thickness * 2.0f,
                        thickness);
                    context.submitHudTexturedQuad(
                        *selectionTexture,
                        portraitX - thickness,
                        portraitY + portraitHeight,
                        portraitWidth + thickness * 2.0f,
                        thickness);
                    context.submitHudTexturedQuad(
                        *selectionTexture,
                        portraitX - thickness,
                        portraitY,
                        thickness,
                        portraitHeight);
                    context.submitHudTexturedQuad(
                        *selectionTexture,
                        portraitX + portraitWidth,
                        portraitY,
                        thickness,
                        portraitHeight);
                }
            }
        }

        if (pCharacter != nullptr)
        {
            renderInnLabel(
                Engine::tr("Name: {name}", {{"name", pCharacter->name}}),
                AdventurersInnColumn1X + uiViewport.x / baseScale,
                AdventurersInnColumn1Y + uiViewport.y / baseScale,
                170.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("Class: {class}", {{"class", Engine::localize(displayClassName(
                    !pCharacter->className.empty() ? pCharacter->className : pCharacter->role), "class")}}),
                AdventurersInnColumn1X + uiViewport.x / baseScale,
                AdventurersInnColumn1Y + AdventurersInnColumnLineStep + uiViewport.y / baseScale,
                170.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("HP: {value}", {{"value", pCharacter->health}}),
                AdventurersInnColumn1X + uiViewport.x / baseScale,
                AdventurersInnColumn1Y + AdventurersInnColumnLineStep * 2.0f + uiViewport.y / baseScale,
                170.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("AC: {value}", {{"value", armorClassValue}}),
                AdventurersInnColumn1X + uiViewport.x / baseScale,
                AdventurersInnColumn1Y + AdventurersInnColumnLineStep * 3.0f + uiViewport.y / baseScale,
                170.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("Attack: {value}", {{"value", formatSignedValue(attackValue)}}),
                AdventurersInnColumn1X + uiViewport.x / baseScale,
                AdventurersInnColumn1Y + AdventurersInnColumnLineStep * 4.0f + uiViewport.y / baseScale,
                170.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("Shoot: {value}", {{"value", formatSignedValue(shootValue)}}),
                AdventurersInnColumn1X + uiViewport.x / baseScale,
                AdventurersInnColumn1Y + AdventurersInnColumnLineStep * 5.0f + uiViewport.y / baseScale,
                170.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("Skills: {value}", {{"value", pCharacter->skills.size()}}),
                AdventurersInnColumn1X + uiViewport.x / baseScale,
                AdventurersInnColumn1Y + AdventurersInnColumnLineStep * 6.0f + uiViewport.y / baseScale,
                170.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("Cond: {value}", {{"value", conditionValue}}),
                AdventurersInnColumn1X + uiViewport.x / baseScale,
                AdventurersInnColumn1Y + AdventurersInnColumnLineStep * 7.0f + uiViewport.y / baseScale,
                170.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("QSpell: {value}", {{"value", quickSpellValue}}),
                AdventurersInnColumn1X + uiViewport.x / baseScale,
                AdventurersInnColumn1Y + AdventurersInnColumnLineStep * 8.0f + uiViewport.y / baseScale,
                170.0f,
                16.0f);

            renderInnLabel(
                Engine::tr("Level: {value}", {{"value", pCharacter->level}}),
                AdventurersInnColumn2X + uiViewport.x / baseScale,
                AdventurersInnColumn2Y + uiViewport.y / baseScale,
                130.0f,
                16.0f);
            const ClassResourceDefinition *pInnClassBar = classResourceOf(*pCharacter);
            renderInnLabel(
                pInnClassBar != nullptr
                    ? Engine::tr("{bar}: {value}", {{"bar", Engine::localize(pInnClassBar->name)},
                        {"value", int(pCharacter->classResource)}})
                    : Engine::tr("SP: {value}", {{"value", pCharacter->spellPoints}}),
                AdventurersInnColumn2X + uiViewport.x / baseScale,
                AdventurersInnColumn2Y + AdventurersInnColumnLineStep + uiViewport.y / baseScale,
                130.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("Dmg: {value}", {{"value", meleeDamageValue}}),
                AdventurersInnColumn2X + uiViewport.x / baseScale,
                AdventurersInnColumn2Y + AdventurersInnColumnLineStep * 2.0f + uiViewport.y / baseScale,
                130.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("Dmg: {value}", {{"value", rangedDamageValue}}),
                AdventurersInnColumn2X + uiViewport.x / baseScale,
                AdventurersInnColumn2Y + AdventurersInnColumnLineStep * 3.0f + uiViewport.y / baseScale,
                130.0f,
                16.0f);
            renderInnLabel(
                Engine::tr("Points: {value}", {{"value", pCharacter->skillPoints}}),
                AdventurersInnColumn2X + uiViewport.x / baseScale,
                AdventurersInnColumn2Y + AdventurersInnColumnLineStep * 4.0f + uiViewport.y / baseScale,
                130.0f,
                16.0f);

            if (font.has_value() && !adventurersInnBlurb.empty())
            {
                float fontScale = baseScale >= 1.0f ? snappedHudFontScale(baseScale) : std::max(0.5f, baseScale);
                const float lineHeight = std::max(1.0f, static_cast<float>(font->fontHeight - 2)) * fontScale;
                const float wrapWidth =
                    std::max(1.0f, (AdventurersInnBlurbWidth * baseScale) / std::max(0.5f, fontScale));
                const std::vector<std::string> wrappedLines =
                    context.wrapHudTextToWidth(*font, adventurersInnBlurb, wrapWidth);
                const GameplayHudFontLayer coloredLayer =
                    context.hudFontMainLayer(*font, AdventurersInnTextColorAbgr);


                float blurbX = std::round(uiViewport.x + AdventurersInnBlurbX * baseScale);
                float blurbY = std::round(uiViewport.y + AdventurersInnBlurbY * baseScale);

                for (const std::string &line : wrappedLines)
                {
                    context.renderHudFontLayer(*font, font->shadowLayer(), line, blurbX, blurbY, fontScale);
                    context.renderHudFontLayer(*font, coloredLayer, line, blurbX, blurbY, fontScale);
                    blurbY += lineHeight;
                }
            }
        }
    }
}

void GameplayPartyOverlayRenderer::renderActorInspectOverlay(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayUiController::ActorInspectOverlayState &actorInspect = context.actorInspectOverlayReadOnly();
    IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
    const MonsterTable *pMonsterTable = context.monsterTable();
    const SpellTable *pSpellTable = context.spellTable();

    const uint32_t animationTicks = context.gameplayUiRuntime().actorInspectAnimationTicks(
        actorInspect.active && pWorldRuntime != nullptr, currentAnimationTicks());

    if (actorInspect.active && actorInspect.worldObject)
    {
        // A map object (a Ward Heart): its name, its text and its hit points as a bar.
        GameplayUiController::BuffInspectOverlayState popup;
        popup.active = true;
        popup.title = actorInspect.objectTitle;
        popup.body = actorInspect.objectDescription.empty()
            ? Engine::tr("Hit points: {hp} / {max}", {{"hp", std::to_string(actorInspect.objectHp)},
                {"max", std::to_string(actorInspect.objectMaxHp)}})
            : Engine::tr("{text}\nHit points: {hp} / {max}", {{"text", actorInspect.objectDescription},
                {"hp", std::to_string(actorInspect.objectHp)}, {"max", std::to_string(actorInspect.objectMaxHp)}});
        popup.sourceX = actorInspect.sourceX;
        popup.sourceY = actorInspect.sourceY;
        popup.sourceWidth = actorInspect.sourceWidth;
        popup.sourceHeight = actorInspect.sourceHeight;
        renderTitledInspectPopup(context, width, height, popup, actorInspect.objectMaxHp > 0
                ? std::optional<float>(float(actorInspect.objectHp) / float(actorInspect.objectMaxHp))
                : std::nullopt);
        return;
    }

    if (!actorInspect.active
        || pWorldRuntime == nullptr
        || pMonsterTable == nullptr
        || width <= 0
        || height <= 0)
    {
        return;
    }

    GameplayActorInspectState actorState = {};

    if (!pWorldRuntime->actorInspectState(actorInspect.runtimeActorIndex, animationTicks, actorState))
    {
        return;
    }

    const MonsterTable::MonsterStatsEntry *pStats = pMonsterTable->findStatsById(actorState.monsterId);

    if (pStats == nullptr)
    {
        return;
    }

    // Identify Monster is a party-wide utility skill; the rules decide what the party knows about the monster.
    const Party *pParty = context.partyReadOnly();
    GameplayRuntimeActorState runtimeActorState = {};
    const int monsterLevel =
        pWorldRuntime->actorRuntimeState(actorInspect.runtimeActorIndex, runtimeActorState)
            && runtimeActorState.rulesetFacts.level > 0
        ? runtimeActorState.rulesetFacts.level
        : pStats->level;
    const IdentifyMonsterReveal reveal = pParty != nullptr
        ? gameRulesFor(pParty).skills.identifyMonsterReveal(*pParty, monsterLevel)
        : IdentifyMonsterReveal {};
    const std::string unknownValueText = "?";
    std::vector<std::string> attackRows = {unknownValueText};
    std::vector<std::string> damageRows = {unknownValueText};
    std::vector<std::string> spellRows = {unknownValueText};

    if (reveal.attackAndDamage)
    {
        attackRows = {
            Engine::localize(pStats->attack1Type),
            (actorState.attack2Chance > 0 || !pStats->attack2Type.empty())
                ? Engine::localize(pStats->attack2Type) : std::string()};
        damageRows = {
            formatMonsterDamageText(actorState.attack1Damage),
            (actorState.attack2Chance > 0 || actorState.attack2Damage.diceRolls > 0)
                ? formatMonsterDamageText(actorState.attack2Damage)
                : std::string()};
    }

    if (reveal.spellsAndEffects)
    {
        spellRows = {
            actorState.hasSpell1
                ? formatMonsterInspectSpellText(
                    actorState.spell1Name,
                    actorState.spell1SkillLevel,
                    actorState.spell1SkillMastery,
                    pSpellTable)
                : std::string(),
            actorState.hasSpell2
                ? formatMonsterInspectSpellText(
                    actorState.spell2Name,
                    actorState.spell2SkillLevel,
                    actorState.spell2SkillMastery,
                    pSpellTable)
                : std::string()};
    }
    // A ruleset's own numbers (MAW: the level, damage after the selected member's defences, experience).
    std::optional<MonsterInspectNumbers> rulesNumbers;

    if (pParty != nullptr && reveal.attackAndDamage)
    {
        const SpellEntry *pSpell =
            actorState.hasSpell1 && pSpellTable != nullptr ? pSpellTable->findByName(actorState.spell1Name) : nullptr;

        // Only a spell that deals damage gets a range (MAW prints one for buffs too, DEVIATIONS 130).
        if (pSpell != nullptr && pSpell->damageBase <= 0 && pSpell->damageDiceSides <= 0)
        {
            pSpell = nullptr;
        }

        MonsterInspectQuery query;
        query.pStats = pStats;
        query.pFacts = &actorState.rulesetFacts;
        query.pParty = pParty;
        query.viewerIndex = pParty->activeMemberIndex();
        query.hasAttack2 = actorState.attack2Chance > 0;
        query.spellId = pSpell != nullptr ? uint32_t(pSpell->id) : 0;
        query.spellDamageType = pSpell != nullptr
            ? GameMechanics::spellCombatDamageType(uint32_t(pSpell->id), pSpellTable)
            : CombatDamageType::Physical;
        query.rawNumbers = actorInspect.rawNumbers;
        query.maxHp = actorState.maxHp;
        rulesNumbers = gameRulesFor(pParty).monsters.inspectNumbers(query);
    }

    if (rulesNumbers)
    {
        if (!rulesNumbers->damageRows.empty())
        {
            damageRows = rulesNumbers->damageRows;
        }

        if (!rulesNumbers->spellDamage.empty() && !spellRows.empty() && !spellRows.front().empty())
        {
            spellRows.front() += " " + rulesNumbers->spellDamage;
        }
    }

    // The level takes a row above the armour class.
    const bool showsLevel = rulesNumbers && rulesNumbers->level > 0 && reveal.hitPointsAndArmorClass;
    const GameplayScreenRuntime::HudLayoutElement *pRootLayout =
        context.findHudLayoutElement("ActorInspectRoot");
    const GameplayScreenRuntime::HudLayoutElement *pPreviewLayout =
        context.findHudLayoutElement("ActorInspectPreviewFrame");

    if (pRootLayout == nullptr
        || pPreviewLayout == nullptr)
    {
        return;
    }

    const GameplayUiViewportRect uiViewport = GameplayHudCommon::computeUiViewportRect(width, height);
    const float baseScale = std::min(uiViewport.width / HudReferenceWidth, uiViewport.height / HudReferenceHeight);
    const float popupScale = std::clamp(baseScale, pRootLayout->minScale, pRootLayout->maxScale);
    const float rootWidth = pRootLayout->width * popupScale;
    const float compactStatLineAdvance = 16.0f;
    const auto inspectValueRows =
        [](const std::vector<std::string> &rows)
        {
            std::vector<std::string> result;

            for (const std::string &row : rows)
            {
                if (!row.empty() && row != "-" && row != "0")
                {
                    result.push_back(row);
                }
            }

            if (result.empty())
            {
                result.push_back("-");
            }

            return result;
        };
    const auto visualLineCountForLayout =
        [&context, popupScale, &inspectValueRows](const char *pLayoutId, const std::vector<std::string> &rows)
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(pLayoutId);
            const std::vector<std::string> displayRows = inspectValueRows(rows);

            if (pLayout == nullptr)
            {
                return displayRows.size();
            }

            const std::optional<GameplayScreenRuntime::HudFontHandle> font = context.findHudFont(pLayout->fontName);

            if (!font)
            {
                return displayRows.size();
            }

            float fontScale = popupScale * std::max(0.1f, pLayout->textScale);

            if (fontScale >= 1.0f)
            {
                fontScale = snappedHudFontScale(fontScale);
            }
            else
            {
                fontScale = std::max(0.5f, fontScale);
            }

            const float textPad = std::abs(pLayout->textPadX * popupScale) * 2.0f;
            const float wrapWidth = std::max(1.0f, pLayout->width * popupScale - textPad)
                / std::max(0.1f, fontScale);
            size_t lineCount = 0;

            for (const std::string &row : displayRows)
            {
                const std::vector<std::string> wrappedLines =
                    context.wrapHudTextToWidth(*font, row, wrapWidth);
                lineCount += std::max<size_t>(1, wrappedLines.size());
            }

            return std::max<size_t>(1, lineCount);
        };
    std::vector<std::string> activeEffects;
    const auto addTimedEffect =
        [&activeEffects](std::string_view name, float remainingSeconds)
        {
            if (remainingSeconds <= 0.0f)
            {
                return;
            }

            activeEffects.push_back(Engine::tr("{effect} {duration}", {{"effect", Engine::tr(name)},
                {"duration", GameplayHudOverlaySupport::formatRemainingDuration(std::ceil(remainingSeconds))}}));
        };

    if (actorState.isDead)
    {
        activeEffects.push_back(Engine::tr("Dead"));
    }
    else
    {
        addTimedEffect(Engine::trNoop("Stunned"), actorState.stunRemainingSeconds);

        addTimedEffect(Engine::trNoop("Paralyzed"), actorState.paralyzeRemainingSeconds);

        addTimedEffect(Engine::trNoop("Slow"), actorState.slowRemainingSeconds);

        addTimedEffect(Engine::trNoop("Afraid"), actorState.fearRemainingSeconds);

        addTimedEffect(Engine::trNoop("Shrunk"), actorState.shrinkRemainingSeconds);

        addTimedEffect(Engine::trNoop("Dark Grasp"), actorState.darkGraspRemainingSeconds);

        addTimedEffect(Engine::trNoop("Day of Protection"), actorState.dayOfProtectionRemainingSeconds);

        addTimedEffect(Engine::trNoop("Hour of Power"), actorState.hourOfPowerRemainingSeconds);

        addTimedEffect(Engine::trNoop("Pain Reflection"), actorState.painReflectionRemainingSeconds);

        addTimedEffect(Engine::trNoop("Hammerhands"), actorState.hammerhandsRemainingSeconds);

        addTimedEffect(Engine::trNoop("Haste"), actorState.hasteRemainingSeconds);

        addTimedEffect(Engine::trNoop("Shield"), actorState.shieldRemainingSeconds);

        addTimedEffect(Engine::trNoop("Stoneskin"), actorState.stoneskinRemainingSeconds);

        addTimedEffect(Engine::trNoop("Bless"), actorState.blessRemainingSeconds);

        addTimedEffect(Engine::trNoop("Fate"), actorState.fateRemainingSeconds);

        addTimedEffect(Engine::trNoop("Heroism"), actorState.heroismRemainingSeconds);

        if (!actorState.pendingSelfBuffName.empty())
        {
            activeEffects.push_back(
                Engine::tr("Casting {spell}",
                    {{"spell", actorInspectSpellDisplayName(actorState.pendingSelfBuffName)}}));
        }

        switch (actorState.controlMode)
        {
            case GameplayActorControlMode::Charm:
                activeEffects.push_back(Engine::tr("Charmed"));
                break;
            case GameplayActorControlMode::Berserk:
                activeEffects.push_back(Engine::tr("Berserk"));
                break;
            case GameplayActorControlMode::Enslaved:
                activeEffects.push_back(Engine::tr("Enslaved"));
                break;
            case GameplayActorControlMode::ControlUndead:
                activeEffects.push_back(Engine::tr("Controlled"));
                break;
            case GameplayActorControlMode::Reanimated:
                activeEffects.push_back(Engine::tr("Reanimated"));
                break;
            case GameplayActorControlMode::None:
                break;
        }
    }

    std::vector<std::string> effectRows = {unknownValueText};

    if (reveal.spellsAndEffects)
    {
        effectRows = rulesNumbers ? rulesNumbers->effectLines : std::vector<std::string>();
        effectRows.insert(effectRows.end(), activeEffects.begin(), activeEffects.end());

        if (!rulesNumbers)
        {
            effectRows = {activeEffects.empty() ? Engine::tr("None") : joinNonEmptyTexts(activeEffects)};
        }
    }

    // What holds its ward up (a Ward Heart, the Throne Conduits) shows whatever the party knows of the monster: a
    // Ward boss must read as one.
    if (!actorState.isDead)
    {
        std::vector<std::pair<std::string, int>> wardSources;

        for (const std::string &name : pWorldRuntime->actorWardSourceNames(actorInspect.runtimeActorIndex))
        {
            const std::string shown = localizedActorName(name);
            const auto known = std::find_if(wardSources.begin(), wardSources.end(),
                [&shown](const std::pair<std::string, int> &source) { return source.first == shown; });

            if (known != wardSources.end())
            {
                ++known->second;
            }
            else
            {
                wardSources.emplace_back(shown, 1);
            }
        }

        std::vector<std::string> sourceTexts;

        for (const auto &[name, count] : wardSources)
        {
            sourceTexts.push_back(count > 1
                ? Engine::tr("{source} ({count})", {{"source", name}, {"count", std::to_string(count)}}) : name);
        }

        if (!sourceTexts.empty())
        {
            const std::string wardedBy = Engine::tr("Warded by {sources}", {{"sources", joinNonEmptyTexts(sourceTexts)}});

            if (effectRows.size() == 1 && (effectRows[0] == unknownValueText || effectRows[0] == Engine::tr("None")))
            {
                effectRows[0] = wardedBy;
            }
            else
            {
                effectRows.push_back(wardedBy);
            }
        }
    }

    const size_t extraAttackLines = visualLineCountForLayout("ActorInspectAttackValue", attackRows) - 1;
    const size_t extraDamageLines = visualLineCountForLayout("ActorInspectDamageValue", damageRows) - 1;
    const size_t extraSpellLines = visualLineCountForLayout("ActorInspectSpellValue", spellRows) - 1;
    // The effects box holds four lines before the panel grows.
    const size_t effectLines = visualLineCountForLayout("ActorInspectEffectsBody", effectRows);
    // An energy shield takes a row under the hit points and a meter above the health bar.
    const GameplayActorShieldView &shield = runtimeActorState.shield;
    const size_t extraRightLines = extraAttackLines + extraDamageLines + extraSpellLines + (showsLevel ? 1 : 0)
        + (shield.present ? 1 : 0);
    const size_t extraLeftLines = effectLines > 4 ? effectLines - 4 : 0;
    const float rootHeight =
        (pRootLayout->height + static_cast<float>(std::max(extraRightLines, extraLeftLines)) * compactStatLineAdvance)
        * popupScale;
    const float popupGap = 12.0f * popupScale;
    float rootX = actorInspect.sourceX + actorInspect.sourceWidth + popupGap;

    if (rootX + rootWidth > uiViewport.x + uiViewport.width)
    {
        rootX = actorInspect.sourceX - rootWidth - popupGap;
    }

    rootX = std::clamp(rootX, uiViewport.x, uiViewport.x + uiViewport.width - rootWidth);
    float rootY = actorInspect.sourceY + (actorInspect.sourceHeight - rootHeight) * 0.5f;
    rootY = std::clamp(rootY, uiViewport.y, uiViewport.y + uiViewport.height - rootHeight);
    const GameplayResolvedHudLayoutElement rootRect = {
        std::round(rootX),
        std::round(rootY),
        std::round(rootWidth),
        std::round(rootHeight),
        popupScale
    };

    setupHudProjection(width, height);

    const auto submitSolidQuad =
        [&context](float x, float y, float quadWidth, float quadHeight, uint32_t abgr)
        {
            if (quadWidth <= 0.0f || quadHeight <= 0.0f)
            {
                return;
            }

            const std::string textureName = "__actor_inspect_solid_" + std::to_string(abgr);
            const std::optional<GameplayScreenRuntime::HudTextureHandle> solidTexture =
                context.gameplayUiRuntime().ensureSolidHudTextureLoaded(textureName, abgr);

            if (!solidTexture)
            {
                return;
            }

            context.submitHudTexturedQuad(*solidTexture, x, y, quadWidth, quadHeight);
        };

    std::function<std::optional<GameplayResolvedHudLayoutElement>(const std::string &)> resolveLayout;
    resolveLayout =
        [&context, &rootRect, popupScale, &resolveLayout](
            const std::string &layoutId) -> std::optional<GameplayResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout =
                context.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            float resolvedWidth = pLayout->width * popupScale;
            float resolvedHeight = pLayout->height * popupScale;
            const std::string normalizedLayoutId = toLowerCopy(layoutId);

            if ((pLayout->width <= 0.0f || pLayout->height <= 0.0f) && !pLayout->primaryAsset.empty())
            {
                const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
                    context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);

                if (texture)
                {
                    if (pLayout->width <= 0.0f)
                    {
                        resolvedWidth = static_cast<float>(texture->width) * popupScale;
                    }

                    if (pLayout->height <= 0.0f)
                    {
                        resolvedHeight = static_cast<float>(texture->height) * popupScale;
                    }
                }
            }

            if (normalizedLayoutId == "actorinspectcorner_topedge"
                || normalizedLayoutId == "actorinspectcorner_bottomedge")
            {
                resolvedWidth = rootRect.width;
            }

            if (normalizedLayoutId == "actorinspectcorner_leftedge"
                || normalizedLayoutId == "actorinspectcorner_rightedge")
            {
                resolvedHeight = rootRect.height;
            }

            GameplayResolvedHudLayoutElement parent = rootRect;

            if (!pLayout->parentId.empty() && toLowerCopy(pLayout->parentId) != "actorinspectroot")
            {
                const std::optional<GameplayResolvedHudLayoutElement> resolvedParent =
                    resolveLayout(pLayout->parentId);

                if (resolvedParent)
                {
                    parent = *resolvedParent;
                }
            }

            return GameplayHudCommon::resolveAttachedHudLayoutRect(
                pLayout->attachTo,
                parent,
                resolvedWidth,
                resolvedHeight,
                pLayout->gapX,
                pLayout->gapY,
                popupScale);
        };

    const std::optional<GameplayResolvedHudLayoutElement> previewRect = resolveLayout("ActorInspectPreviewFrame");
    const float previewBorderThickness = std::max(1.0f, std::round(0.125f * popupScale));
    const float previewInnerInset = previewBorderThickness;
    const uint32_t previewBackgroundColor = makeAbgrColor(0, 0, 0, 65);
    const uint32_t previewBorderColor = makeAbgrColor(147, 130, 92, 160);
    const std::optional<GameplayScreenRuntime::HudTextureHandle> backgroundTexture =
        context.gameplayUiRuntime().ensureHudTextureLoaded(pRootLayout->primaryAsset);

    if (backgroundTexture)
    {
        GameplayUiSkin::renderPanel(context, rootRect);
    }

    const std::vector<std::string> orderedLayoutIds = context.sortedHudLayoutIdsForScreen("ActorInspect");

    for (const std::string &layoutId : orderedLayoutIds)
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(layoutId);

        if (pLayout == nullptr
            || !pLayout->visible
            || pLayout->primaryAsset.empty()
            || pLayout->primaryAsset.starts_with("obsidian_frame_")
            || toLowerCopy(pLayout->id) == "actorinspectroot"
            || toLowerCopy(pLayout->id) == "actorinspectpreviewframe"
            || toLowerCopy(pLayout->id) == "actorinspecthealthbarbackground"
            || toLowerCopy(pLayout->id) == "actorinspecthealthbarfill")
        {
            continue;
        }

        const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(pLayout->primaryAsset);
        const std::optional<GameplayResolvedHudLayoutElement> resolved = resolveLayout(layoutId);

        if (!texture || !resolved)
        {
            continue;
        }

        context.submitHudTexturedQuad(*texture, resolved->x, resolved->y, resolved->width, resolved->height);
    }

    if (actorState.maxHp > 0)
    {
        const float actorMaxHp = static_cast<float>(actorState.maxHp);
        const float barLength =
            actorMaxHp <= ActorInspectMonsterHpBarMinWidth
                ? ActorInspectMonsterHpBarMinWidth
                : std::min(actorMaxHp, ActorInspectMonsterHpBarMaxWidth);
        const int clampedCurrentHp = std::clamp(actorState.currentHp, 0, actorState.maxHp);
        const float filledLength = actorState.currentHp < actorState.maxHp
            ? std::floor(barLength * static_cast<float>(clampedCurrentHp) / actorMaxHp)
            : barLength;
        const char *pFillTextureName = "mhp_grn";

        if (actorState.currentHp <= actorMaxHp * 0.34f)
        {
            pFillTextureName = "mhp_red";
        }
        else if (actorState.currentHp <= actorMaxHp * 0.67f)
        {
            pFillTextureName = "mhp_yel";
        }

        const float barWidth = std::round(barLength * popupScale);
        const float barHeight = std::round(ActorInspectMonsterHpBarHeight * popupScale);
        const float fillWidth = std::round(filledLength * popupScale);
        const float fillHeight = std::round(ActorInspectMonsterHpFillHeight * popupScale);
        const float capWidth = std::round(ActorInspectMonsterHpCapWidth * popupScale);
        const float barX = std::round(rootRect.x + (rootRect.width - barWidth) * 0.5f);
        const float shieldDrop = shield.present ? ActorInspectMonsterShieldBarHeight + 1.0f : 0.0f;
        const float barY = std::round(rootRect.y + (ActorInspectMonsterHpTopOffsetY + shieldDrop) * popupScale);
        const float fillY = std::round(rootRect.y + (ActorInspectMonsterHpFillOffsetY + shieldDrop) * popupScale);
        const float barU1 = barLength / ActorInspectMonsterHpBarMaxWidth;
        const float fillU1 = filledLength / ActorInspectMonsterHpBarMaxWidth;
        const std::optional<GameplayScreenRuntime::HudTextureHandle> backgroundBarTexture =
            context.gameplayUiRuntime().ensureHudTextureLoaded("mhp_bg");
        const std::optional<GameplayScreenRuntime::HudTextureHandle> fillBarTexture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(pFillTextureName);
        const std::optional<GameplayScreenRuntime::HudTextureHandle> leftCapTexture =
            context.gameplayUiRuntime().ensureHudTextureLoaded("mhp_capl");
        const std::optional<GameplayScreenRuntime::HudTextureHandle> rightCapTexture =
            context.gameplayUiRuntime().ensureHudTextureLoaded("mhp_capr");

        if (backgroundBarTexture)
        {
            context.gameplayUiRuntime().submitHudTexturedQuad(
                backgroundBarTexture->textureHandle,
                barX,
                barY,
                barWidth,
                barHeight,
                0.0f,
                0.0f,
                barU1,
                1.0f);
        }

        if (fillBarTexture && filledLength > 0.0f)
        {
            context.gameplayUiRuntime().submitHudTexturedQuad(
                fillBarTexture->textureHandle,
                barX,
                fillY,
                fillWidth,
                fillHeight,
                0.0f,
                0.0f,
                fillU1,
                1.0f);
        }

        if (leftCapTexture)
        {
            context.submitHudTexturedQuad(*leftCapTexture, barX - capWidth, barY, capWidth, barHeight);
        }

        if (rightCapTexture)
        {
            context.submitHudTexturedQuad(*rightCapTexture, barX + barWidth, barY, capWidth, barHeight);
        }

        // The energy shield's meter above the health bar, as long and in the portrait rim's cyan: its points as a
        // share of the pool.
        if (shield.present)
        {
            const float meterY = std::round(rootRect.y + ActorInspectMonsterHpTopOffsetY * popupScale);
            const float meterHeight = std::round(ActorInspectMonsterShieldBarHeight * popupScale);
            const float inset = std::max(1.0f, std::round(popupScale));
            submitSolidQuad(barX - inset, meterY, barWidth + 2 * inset, meterHeight, makeAbgrColor(107, 90, 62, 255));
            submitSolidQuad(barX, meterY + inset, barWidth, meterHeight - 2 * inset, makeAbgrColor(16, 26, 34, 240));
            const std::optional<GameplayScreenRuntime::HudTextureHandle> charge =
                GameplayUiSkin::shieldMeterTexture(context);

            if (charge && shield.fraction > 0.0f)
            {
                context.submitHudTexturedQuad(*charge, barX, meterY + inset,
                    std::max(1.0f, std::round(barWidth * shield.fraction)), meterHeight - 2 * inset);
            }
        }
    }

    if (previewRect)
    {
        const float dollSize = std::round(128.0f * popupScale);
        const float dollX = std::round(previewRect->x + (previewRect->width - dollSize) * 0.5f);
        const float dollY = std::round(previewRect->y + (previewRect->height - dollSize) * 0.5f);
        submitSolidQuad(dollX, dollY, dollSize, dollSize, previewBackgroundColor);
    }

    if (previewRect)
    {
        const float size = std::round(128.0f * popupScale);
        GameplayResolvedHudLayoutElement rect = *previewRect;
        rect.x = std::round(rect.x + (rect.width - size) * 0.5f);
        rect.y = std::round(rect.y + (rect.height - size) * 0.5f);
        rect.width = size;
        rect.height = size;
        context.gameplayUiRuntime().renderActorInspectPreview(*pWorldRuntime, actorInspect.runtimeActorIndex,
            animationTicks, actorState.previewTextureName, actorState.previewPaletteId, rect, popupScale,
            actorState.previewYOffset);
    }

    if (previewRect)
    {
        const float dollSize = std::round(128.0f * popupScale);
        const float dollX = std::round(previewRect->x + (previewRect->width - dollSize) * 0.5f);
        const float dollY = std::round(previewRect->y + (previewRect->height - dollSize) * 0.5f);
        submitSolidQuad(dollX, dollY, dollSize, previewBorderThickness, previewBorderColor);
        submitSolidQuad(
            dollX,
            dollY + dollSize - previewBorderThickness,
            dollSize,
            previewBorderThickness,
            previewBorderColor);
        submitSolidQuad(
            dollX,
            dollY,
            previewBorderThickness,
            dollSize,
            previewBorderColor);
        submitSolidQuad(
            dollX + dollSize - previewBorderThickness,
            dollY,
            previewBorderThickness,
            dollSize,
            previewBorderColor);
    }

    const float dynamicStatLineAdvance = compactStatLineAdvance * popupScale;
    const auto renderTextForLayout =
        [&context, &resolveLayout](const char *pLayoutId, const std::string &text, float yOffset = 0.0f)
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout =
                context.findHudLayoutElement(pLayoutId);
            const std::optional<GameplayResolvedHudLayoutElement> resolved = resolveLayout(pLayoutId);

            if (pLayout == nullptr || !resolved || text.empty())
            {
                return;
            }

            GameplayResolvedHudLayoutElement adjusted = *resolved;
            adjusted.y += yOffset;
            context.renderLayoutLabel(*pLayout, adjusted, text);
        };
    const auto wrappedLinesForLayout =
        [&context, popupScale](const GameplayScreenRuntime::HudLayoutElement &layout, const std::string &text)
        {
            const std::optional<GameplayScreenRuntime::HudFontHandle> font = context.findHudFont(layout.fontName);

            if (!font)
            {
                return std::vector<std::string> {text};
            }

            float fontScale = popupScale * std::max(0.1f, layout.textScale);

            if (fontScale >= 1.0f)
            {
                fontScale = snappedHudFontScale(fontScale);
            }
            else
            {
                fontScale = std::max(0.5f, fontScale);
            }

            const float textPad = std::abs(layout.textPadX * popupScale) * 2.0f;
            const float wrapWidth = std::max(1.0f, layout.width * popupScale - textPad)
                / std::max(0.1f, fontScale);
            std::vector<std::string> lines = context.wrapHudTextToWidth(*font, text, wrapWidth);

            if (lines.empty())
            {
                lines.push_back(text);
            }

            return lines;
        };
    const auto renderMultilineTextForLayout =
        [&context, &resolveLayout, &inspectValueRows, &wrappedLinesForLayout, dynamicStatLineAdvance](
            const char *pLayoutId,
            const std::vector<std::string> &rows,
            float yOffset)
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout =
                context.findHudLayoutElement(pLayoutId);
            const std::optional<GameplayResolvedHudLayoutElement> resolved = resolveLayout(pLayoutId);

            if (pLayout == nullptr || !resolved)
            {
                return 0.0f;
            }

            float lineOffset = 0.0f;

            for (const std::string &row : inspectValueRows(rows))
            {
                const std::vector<std::string> wrappedLines = wrappedLinesForLayout(*pLayout, row);

                for (const std::string &line : wrappedLines)
                {
                    GameplayResolvedHudLayoutElement adjusted = *resolved;
                    adjusted.y += yOffset + lineOffset;
                    context.renderLayoutLabel(*pLayout, adjusted, line);
                    lineOffset += dynamicStatLineAdvance;
                }
            }

            return std::max(dynamicStatLineAdvance, lineOffset);
        };

    // The shield's row takes the line under the hit points; the rows below move down by it.
    const float shieldOffset = shield.present ? dynamicStatLineAdvance : 0.0f;
    const float levelOffset = shieldOffset + (showsLevel ? dynamicStatLineAdvance : 0.0f);

    for (const char *pLabelId : {
             "ActorInspectHitPointsLabel",
             "ActorInspectEffectsHeader"})
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout =
            context.findHudLayoutElement(pLabelId);

        if (pLayout != nullptr)
        {
            renderTextForLayout(pLabelId, pLayout->labelText);
        }
    }

    const std::string actorInspectTitle = !actorInspect.displayNameOverride.empty()
        ? actorInspect.displayNameOverride
        : localizedActorName(actorState.displayName);
    renderTextForLayout("ActorInspectTitle", actorInspectTitle);
    const std::string currentHpText = std::to_string(std::max(0, actorState.currentHp));
    std::string hitPointsText = unknownValueText;

    if (reveal.hitPointsAndArmorClass)
    {
        hitPointsText = currentHpText + " / " + std::to_string(std::max(0, actorState.maxHp));
    }
    else if (pParty != nullptr && pParty->hasPartyBuff(PartyBuffId::DetectLife))
    {
        hitPointsText = currentHpText + " / " + unknownValueText;
    }

    renderTextForLayout("ActorInspectHitPointsValue", hitPointsText);

    if (shield.present)
    {
        renderTextForLayout("ActorInspectArmorClassLabel", Engine::tr("Shield"));
        renderTextForLayout("ActorInspectArmorClassValue", reveal.hitPointsAndArmorClass
                ? std::to_string(int(std::ceil(shield.points))) + " / " + std::to_string(int(std::lround(shield.pool)))
                : unknownValueText);
    }

    if (showsLevel)
    {
        renderTextForLayout("ActorInspectArmorClassLabel", Engine::tr("Level"), shieldOffset);
        renderTextForLayout("ActorInspectArmorClassValue", std::to_string(rulesNumbers->level), shieldOffset);
    }

    if (const GameplayScreenRuntime::HudLayoutElement *pArmorClassLabel =
            context.findHudLayoutElement("ActorInspectArmorClassLabel"))
    {
        renderTextForLayout("ActorInspectArmorClassLabel", pArmorClassLabel->labelText, levelOffset);
    }

    renderTextForLayout(
        "ActorInspectArmorClassValue",
        reveal.hitPointsAndArmorClass ? std::to_string(actorState.armorClass) : unknownValueText,
        levelOffset);
    if (const GameplayScreenRuntime::HudLayoutElement *pAttackLabel =
            context.findHudLayoutElement("ActorInspectAttackLabel"))
    {
        renderTextForLayout("ActorInspectAttackLabel", pAttackLabel->labelText, levelOffset);
    }

    const float attackHeight = renderMultilineTextForLayout("ActorInspectAttackValue", attackRows, levelOffset);
    const float damageOffset = levelOffset + std::max(0.0f, attackHeight - dynamicStatLineAdvance);

    if (const GameplayScreenRuntime::HudLayoutElement *pDamageLabel =
            context.findHudLayoutElement("ActorInspectDamageLabel"))
    {
        renderTextForLayout("ActorInspectDamageLabel", pDamageLabel->labelText, damageOffset);
    }

    const float damageHeight = renderMultilineTextForLayout("ActorInspectDamageValue", damageRows, damageOffset);
    const float spellOffset = damageOffset + std::max(0.0f, damageHeight - dynamicStatLineAdvance);

    if (const GameplayScreenRuntime::HudLayoutElement *pSpellLabel =
            context.findHudLayoutElement("ActorInspectSpellLabel"))
    {
        renderTextForLayout("ActorInspectSpellLabel", pSpellLabel->labelText, spellOffset);
    }

    const float spellHeight = renderMultilineTextForLayout("ActorInspectSpellValue", spellRows, spellOffset);
    const float resistanceOffset = spellOffset + std::max(0.0f, spellHeight - dynamicStatLineAdvance);
    renderMultilineTextForLayout("ActorInspectEffectsBody", effectRows, 0.0f);

    const MonsterRules &monsterRules = gameRulesFor(context.partyReadOnly()).monsters;
    // A pet shows its row's resistances with its summoner's mastery bonus.
    const auto resistanceText =
        [&reveal, &unknownValueText, &monsterRules, &actorState, &runtimeActorState](int value)
        {
            return reveal.resistances
                ? monsterRules.monsterResistanceText(
                      petBodyResistance(value, runtimeActorState.petResistanceBonus), actorState.rulesetFacts)
                : unknownValueText;
        };

    for (const char *pLabelId : {
             "ActorInspectResistancesHeader",
             "ActorInspectResistanceFireLabel",
             "ActorInspectResistanceAirLabel",
             "ActorInspectResistanceWaterLabel",
             "ActorInspectResistanceEarthLabel",
             "ActorInspectResistanceMindLabel",
             "ActorInspectResistanceSpiritLabel",
             "ActorInspectResistanceBodyLabel",
             "ActorInspectResistanceLightLabel",
             "ActorInspectResistanceDarkLabel",
             "ActorInspectResistancePhysicalLabel"})
    {
        const GameplayScreenRuntime::HudLayoutElement *pLayout =
            context.findHudLayoutElement(pLabelId);

        if (pLayout != nullptr)
        {
            renderTextForLayout(pLabelId, pLayout->labelText, resistanceOffset);
        }
    }

    renderTextForLayout(
        "ActorInspectResistanceFireValue",
        resistanceText(pStats->fireResistance),
        resistanceOffset);
    renderTextForLayout(
        "ActorInspectResistanceAirValue",
        resistanceText(pStats->airResistance),
        resistanceOffset);
    renderTextForLayout(
        "ActorInspectResistanceWaterValue",
        resistanceText(pStats->waterResistance),
        resistanceOffset);
    renderTextForLayout(
        "ActorInspectResistanceEarthValue",
        resistanceText(pStats->earthResistance),
        resistanceOffset);
    renderTextForLayout(
        "ActorInspectResistanceMindValue",
        resistanceText(pStats->mindResistance),
        resistanceOffset);
    renderTextForLayout(
        "ActorInspectResistanceSpiritValue",
        resistanceText(pStats->spiritResistance),
        resistanceOffset);
    renderTextForLayout(
        "ActorInspectResistanceBodyValue",
        resistanceText(pStats->bodyResistance),
        resistanceOffset);
    renderTextForLayout(
        "ActorInspectResistanceLightValue",
        resistanceText(pStats->lightResistance),
        resistanceOffset);
    renderTextForLayout(
        "ActorInspectResistanceDarkValue",
        resistanceText(pStats->darkResistance),
        resistanceOffset);
    renderTextForLayout(
        "ActorInspectResistancePhysicalValue",
        resistanceText(pStats->physicalResistance),
        resistanceOffset);
}
} // namespace OpenYAMM::Game
