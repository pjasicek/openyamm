#pragma once

#include "engine/AssetFileSystem.h"
#include "game/audio/HouseVideoPlayer.h"
#include "game/data/GameDataRepository.h"
#include "game/events/EventRuntime.h"
#include "game/party/Party.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SpeechIds.h"
#include "game/tables/FaceAnimationTable.h"
#include "game/tables/PortraitFxEventTable.h"
#include "game/ui/GameplayHudArcMesh.h"
#include "game/ui/GameplayHudCommon.h"
#include "game/ui/GameplayHudLayoutCache.h"
#include "game/ui/GameplayUiController.h"
#include "game/ui/HudDrawList.h"
#include "game/ui/UiLayoutManager.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace OpenYAMM::Game
{
class ActorModelPreview;
struct Mm9DialogueSpeaker;
class IGameplayWorldRuntime;
class SpriteAtlasCache;
class WebOfWorldsTable;
struct WebOfWorldsPlanet;

struct GameplayHudRenderBackend
{
    // The HUD draw list's program (vs_hud, fs_hud): the texture times the vertex colour. Everything on the HUD view
    // draws with it; the two below remain for quads placed in the world (submitWorldHudQuadBatch).
    bgfx::ProgramHandle drawListProgramHandle = BGFX_INVALID_HANDLE;
    bgfx::ProgramHandle texturedProgramHandle = BGFX_INVALID_HANDLE;
    // Draws quads multiplied by tintUniformHandle, such as coloured text.
    bgfx::ProgramHandle tintedProgramHandle = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle tintUniformHandle = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle textureSamplerHandle = BGFX_INVALID_HANDLE;
    uint16_t viewId = 2;
};

// A solid colour's texel in the shared HUD palette texture.
struct GameplayHudPaletteColor
{
    bgfx::TextureHandle textureHandle = BGFX_INVALID_HANDLE;
    float u = 0.0f;
    float v = 0.0f;
};

// A batch quad drawn in a palette colour.
GameplayHudBatchQuad gameplayHudPaletteQuad(
    const GameplayHudPaletteColor &color, float x, float y, float width, float height);

struct GameplayPortraitFxState
{
    bool active = false;
    size_t animationId = 0;
    uint32_t startedTicks = 0;
};

struct GameplayPortraitMeterState
{
    float health = -1.0f;
    float damageFrom = 0.0f;
    float recoveryMaximum = 0.0f;
    uint32_t damagedTicks = 0;
};

struct GameplayPortraitPresentationState
{
    // Per combatant: the members, then up to three MM9 hirelings (Party::combatant).
    std::array<GameplayPortraitMeterState, Party::MaxCombatants> meters;
    uint32_t lastAnimationUpdateTicks = 0;
    std::vector<uint32_t> memberSpeechCooldownUntilTicks;
    std::vector<uint32_t> memberCombatSpeechCooldownUntilTicks;
    // When each member last said each line, for the "Repeated voice lines" setting.
    std::vector<std::unordered_map<SpeechId, uint32_t>> memberSpeechLastPlayedTicks;
};

struct GameplayHudLoopingAnimationState
{
    bool initialized = false;
    bool advancing = false;
    uint32_t accumulatedSourceTicks = 0;
    uint32_t lastSourceTicks = 0;
};

enum class GameplayUiAssetLoadKind : uint8_t
{
    HudTexture,
    ItemIcon,
    HudFont,
    SolidTexture,
    DynamicTexture,
    HudTextureColor,
    HudTextureColorModulated,
};

struct GameplayUiAssetLoadPerformanceEvent
{
    GameplayUiAssetLoadKind kind = GameplayUiAssetLoadKind::HudTexture;
    std::string name;
    uint64_t loadNanoseconds = 0;
    uint32_t colorAbgr = 0;
    int width = 0;
    int height = 0;
    bool success = false;
    bool hasColor = false;
};

struct GameplayUiOverlayFramePerformanceDiagnostics
{
    bool collected = false;
    uint64_t totalNanoseconds = 0;
    uint64_t beginInspectableFrameNanoseconds = 0;
    uint64_t pendingDialogNanoseconds = 0;
    uint64_t screenFxNanoseconds = 0;
    uint64_t chestBelowNanoseconds = 0;
    uint64_t inventoryBelowNanoseconds = 0;
    uint64_t dialogueBelowNanoseconds = 0;
    uint64_t characterBelowNanoseconds = 0;
    uint64_t hudArtNanoseconds = 0;
    uint64_t hudNanoseconds = 0;
    uint64_t chestAboveNanoseconds = 0;
    uint64_t inventoryAboveNanoseconds = 0;
    uint64_t characterAboveNanoseconds = 0;
    uint64_t dialogueAboveNanoseconds = 0;
    uint64_t restNanoseconds = 0;
    uint64_t menuNanoseconds = 0;
    uint64_t controlsNanoseconds = 0;
    uint64_t keyboardNanoseconds = 0;
    uint64_t videoOptionsNanoseconds = 0;
    uint64_t saveGameNanoseconds = 0;
    uint64_t loadGameNanoseconds = 0;
    uint64_t journalNanoseconds = 0;
    uint64_t quickReferenceNanoseconds = 0;
    uint64_t spellbookNanoseconds = 0;
    uint64_t heldItemNanoseconds = 0;
    uint64_t itemInspectNanoseconds = 0;
    uint64_t mouseLookNanoseconds = 0;
    uint64_t deferredInventoryNanoseconds = 0;
    uint64_t utilitySpellNanoseconds = 0;
    uint64_t characterInspectNanoseconds = 0;
    uint64_t buffInspectNanoseconds = 0;
    uint64_t characterDetailNanoseconds = 0;
    uint64_t actorInspectNanoseconds = 0;
    uint64_t spellInspectNanoseconds = 0;
    uint64_t readableScrollNanoseconds = 0;
};

class GameplayUiRuntime
{
public:
    void beginPerformanceFrame(bool enabled);
    const std::vector<GameplayUiAssetLoadPerformanceEvent> &performanceAssetLoadEvents() const;
    size_t performanceAssetLoadEventOverflowCount() const;
    void setLastOverlayFramePerformanceDiagnostics(
        const GameplayUiOverlayFramePerformanceDiagnostics &diagnostics);
    const GameplayUiOverlayFramePerformanceDiagnostics &lastOverlayFramePerformanceDiagnostics() const;

    void clear();
    void bindDataRepository(const GameDataRepository *pDataRepository);
    void bindAssetFileSystem(const Engine::AssetFileSystem *pAssetFileSystem);
    void bindSpriteAtlasCache(SpriteAtlasCache &cache);
    void bindActorModelPreview(ActorModelPreview &preview);
    void bindActorTalkPortrait(ActorModelPreview &preview);
    const Engine::AssetFileSystem *assetFileSystem() const;

    bool ensureGameplayLayoutsLoaded(const GameplayUiController &uiController);
    void preloadReferencedAssets();

    GameplayAssetLoadCache &assetLoadCache();
    const GameplayAssetLoadCache &assetLoadCache() const;

    const std::vector<GameplayHudLayoutEntry> &gameplayHudLayoutEntries();
    UiLayoutManager &layoutManager();
    const UiLayoutManager &layoutManager() const;

    std::vector<GameplayHudTextureData> &hudTextureHandles();
    const std::vector<GameplayHudTextureData> &hudTextureHandles() const;

    std::unordered_map<std::string, size_t> &hudTextureIndexByName();
    const std::unordered_map<std::string, size_t> &hudTextureIndexByName() const;

    std::vector<GameplayHudFontData> &hudFontHandles();
    const std::vector<GameplayHudFontData> &hudFontHandles() const;

    std::vector<GameplayHudTextureColorTextureData> &hudTextureColorTextureHandles();
    const std::vector<GameplayHudTextureColorTextureData> &hudTextureColorTextureHandles() const;

    std::unordered_map<std::string, float> &hudLayoutRuntimeHeightOverrides();
    const std::unordered_map<std::string, float> &hudLayoutRuntimeHeightOverrides() const;

    std::vector<GameplayRenderedInspectableHudItem> &renderedInspectableHudItems();
    const std::vector<GameplayRenderedInspectableHudItem> &renderedInspectableHudItems() const;
    void clearRenderedInspectableHudItems();
    // The buttons the screens drew this frame (GameplayScreenRuntime::resolveInteractiveAssetName, GameplayUiSkin's,
    // the benches' and the Obsidian painter's buttons), for a gamepad's D-pad; cleared with the rendered items.
    void addRenderedGamepadButton(float x, float y, float width, float height);
    const std::vector<GameplayRenderedGamepadButton> &renderedGamepadButtons() const;
    // While set (the gameplay HUD drawn under a screen), what is drawn is not a D-pad target.
    void setGamepadTargetRecordingSuppressed(bool suppressed);
    GameplayHudScreenState renderedInspectableHudScreenState() const;
    void setRenderedInspectableHudScreenState(GameplayHudScreenState state);
    // Loads every continent's Town Portal map and shows `continentGroupName`'s (empty: the current map's continent).
    bool ensureTownPortalDestinationsLoaded(
        const std::string &currentMapFileName,
        const std::string &continentGroupName);
    bool ensureDimensionDoorDestinationsLoaded();
    // The doors this installation and ruleset offer, whatever the window shows now.
    std::vector<GameplayTownPortalDestination> dimensionDoorDestinations() const;
    const std::string &townPortalBackgroundTextureName() const;
    const std::vector<GameplayTownPortalDestination> &townPortalDestinations() const;
    const std::vector<GameplayTownPortalContinent> &townPortalContinents() const;
    size_t townPortalContinentIndex() const;
    size_t townPortalHomeContinentIndex() const;
    // The mounted planets of the Web of Worlds; null before the data is bound.
    const WebOfWorldsTable *webOfWorldsTable() const;
    // Whether the ruleset offers a planet's world (the chart shows only those).
    bool webOfWorldsPlanetOffered(const WebOfWorldsPlanet &planet) const;
    // The planet last chosen on the chart (its key): the chart opens on it where the party stands on no planet.
    const std::string &webOfWorldsLastPlanetKey() const;
    void setWebOfWorldsLastPlanetKey(const std::string &key);

    bool loadHudTexture(const std::string &textureName);
    bool loadItemIconTexture(const std::string &textureName);
    bool loadHudFont(const std::string &fontName);
    std::optional<std::vector<uint8_t>> loadHudBitmapPixelsBgraCached(
        const std::string &textureName,
        int &width,
        int &height,
        Engine::AssetScaleTier *pLoadedTier = nullptr);
    std::optional<std::vector<uint8_t>> loadItemIconBitmapPixelsBgraCached(
        const std::string &textureName,
        int &width,
        int &height,
        Engine::AssetScaleTier *pLoadedTier = nullptr);
    std::optional<std::vector<uint8_t>> loadSpriteBitmapPixelsBgraCached(
        const std::string &textureName,
        int16_t paletteId,
        int &width,
        int &height,
        Engine::AssetScaleTier *pLoadedTier = nullptr);
    void clearHudLayoutRuntimeHeightOverrides();
    // The player's HUD size by group (Interface settings), applied to every layout element of the group.
    void setHudScaleFactors(const HudScaleFactors &factors);
    void setHudLayoutRuntimeWidthOverride(const std::string &layoutId, float width);
    void setHudLayoutRuntimeHeightOverride(const std::string &layoutId, float height);
    const UiLayoutManager::LayoutElement *findHudLayoutElement(const std::string &layoutId) const;

    template <size_t Size>
    const UiLayoutManager::LayoutElement *findHudLayoutElement(const char (&layoutId)[Size]) const
    {
        return findStaticHudLayoutElement(layoutId);
    }

    int defaultHudLayoutZIndexForScreen(const std::string &screen) const;
    const std::vector<std::string> &sortedHudLayoutIdsForScreen(const std::string &screen) const;
    std::optional<GameplayResolvedHudLayoutElement> resolveHudLayoutElement(
        const std::string &layoutId,
        int screenWidth,
        int screenHeight,
        float fallbackWidth,
        float fallbackHeight) const;
    EventDialogTopicLayout &eventDialogTopicLayout();
    std::optional<GameplayHudTextureHandle> ensureHudTextureLoaded(const std::string &textureName);
    std::optional<GameplayHudTextureHandle> ensureItemIconTextureLoaded(const std::string &textureName);
    std::optional<std::string> iconAnimationFrameTextureName(
        const std::string &animationName,
        std::optional<uint32_t> elapsedTicks = std::nullopt) const;
    // A movement indicator's frame (Fly, Levitate, Water Walk): the animation plays while the movement is in use and
    // holds its frame otherwise, slowed to 50/128 of the data's pace as the original HUD does.
    std::optional<std::string> movementIconAnimationFrameTextureName(const std::string &animationName, bool active);
    std::optional<GameplayHudTextureHandle> ensureSolidHudTextureLoaded(
        const std::string &textureName,
        uint32_t abgrColor);
    // Solid colours (minimap lines and markers) share one palette texture: a quad whose UVs all lie on a colour's
    // texel draws in that colour, so quads of different colours batch into one draw.
    std::optional<GameplayHudPaletteColor> ensureHudPaletteColor(uint32_t abgrColor);
    std::optional<GameplayHudTextureHandle> ensureDynamicHudTexture(
        const std::string &textureName,
        int width,
        int height,
        const std::vector<uint8_t> &bgraPixels);
    std::optional<GameplayHudTextureHandle> findCachedDynamicHudTexture(
        const std::string &textureName,
        const std::string &contentSignature) const;
    void setDynamicHudTextureContentSignature(
        const std::string &textureName,
        const std::string &contentSignature);
    // Returns physical pixel dimensions matching the BGRA buffer, independent of the logical HUD size.
    const std::vector<uint8_t> *hudTexturePixels(const std::string &textureName, int &width, int &height);
    bool ensureHudTextureDimensions(const std::string &textureName, int &width, int &height);
    bool ensureItemIconTextureDimensions(const std::string &textureName, int &width, int &height);
    bool tryGetOpaqueHudTextureBounds(
        const std::string &textureName,
        int &width,
        int &height,
        int &opaqueMinX,
        int &opaqueMinY,
        int &opaqueMaxX,
        int &opaqueMaxY);
    std::optional<GameplayHudFontHandle> findHudFont(const std::string &fontName);
    // An independent outline face (menu_*, fondamento) rasterized at pixelHeight, the way the menus draw it. The
    // shared cache owns it and may release it on a resize; the handle finds it again by name and height.
    std::optional<GameplayHudFontHandle> findHudFont(const std::string &fontName, int pixelHeight);
    float measureHudTextWidth(const GameplayHudFontHandle &font, const std::string &text) const;
    std::vector<std::string> wrapHudTextToWidth(
        const GameplayHudFontHandle &font,
        const std::string &text,
        float maxWidth) const;
    bgfx::TextureHandle ensureHudTextureColor(const GameplayHudTextureHandle &texture, uint32_t colorAbgr);
    bgfx::TextureHandle ensureHudTextureColorModulated(
        const GameplayHudTextureHandle &texture,
        uint32_t colorAbgr);
    GameplayHudFontLayer hudFontMainLayer(const GameplayHudFontHandle &font, uint32_t colorAbgr) const;
    void addRenderedInspectableHudItem(const GameplayRenderedInspectableHudItem &item);
    bool isOpaqueHudPixelAtPoint(const GameplayRenderedInspectableHudItem &item, float x, float y);
    void releaseHudGpuResources(bool destroyBgfxResources);
    void bindHudRenderBackend(const GameplayHudRenderBackend &backend);
    void clearHudRenderBackend();
    bool hasHudRenderResources() const;
    void prepareHudView(int width, int height) const;
    std::array<float, 2> hudTextureUvScale(bgfx::TextureHandle textureHandle) const;
    void submitHudTexturedQuad(
        bgfx::TextureHandle textureHandle,
        float x,
        float y,
        float quadWidth,
        float quadHeight,
        float u0 = 0.0f,
        float v0 = 0.0f,
        float u1 = 1.0f,
        float v1 = 1.0f,
        TextureFilterProfile filterProfile = TextureFilterProfile::Ui,
        float rotationRadians = 0.0f) const;
    void submitHudTexturedEllipse(
        bgfx::TextureHandle textureHandle, float x, float y, float width, float height,
        float u0 = 0.0f, float v0 = 0.0f, float u1 = 1.0f, float v1 = 1.0f) const;
    // Multiple ellipses sharing one image and UV crop, in paint order.
    void submitHudTexturedEllipses(bgfx::TextureHandle textureHandle, std::span<const GameplayUiViewportRect> rects,
        float u0 = 0.0f, float v0 = 0.0f, float u1 = 1.0f, float v1 = 1.0f) const;
    // An ellipse spanning the UV box (u0, v0)-(u1, v1) across its rect, drawn only where its UVs fall inside the crop
    // box: one atlas cell laid over part of a round well (the minimap cluster's buff medallions).
    void submitHudTexturedEllipseCropped(bgfx::TextureHandle textureHandle, const GameplayUiViewportRect &rect,
        float u0, float v0, float u1, float v1, float cropU0, float cropV0, float cropU1, float cropV1) const;
    // `uRepeat` tiles the texture that many times along the drawn range (a wrapping pattern such as hatching).
    void submitHudTexturedArc(bgfx::TextureHandle textureHandle,
        const GameplayResolvedHudLayoutElement &rect, float strokeWidth, float startDegrees, float sweepDegrees,
        float begin = 0, float end = 1, float uRepeat = 1) const;
    uint32_t actorInspectAnimationTicks(bool visible, uint32_t nowTicks);
    // A speaking MM9 actor's live head and shoulders (ActorModelPreview, Talk), or a talking prop's from its
    // decoration model, drawn into a circle (the talk ring) or a square (a venue's sidebar); false, drawing nothing,
    // when the speaker has no model.
    bool renderTalkPortrait(const IGameplayWorldRuntime &world, const Mm9DialogueSpeaker &speaker,
        const GameplayResolvedHudLayoutElement &rect, bool round);
    // The inspected actor's 3D portrait when it has a model, otherwise its sprite (name, palette).
    void renderActorInspectPreview(const IGameplayWorldRuntime &world, size_t actorIndex, uint32_t animationTicks,
        const std::string &name, int16_t paletteId, const GameplayResolvedHudLayoutElement &rect, float scale,
        int yOffset);
    void submitHudTexturedQuadRotatedCounterClockwise(
        bgfx::TextureHandle textureHandle,
        float x,
        float y,
        float quadWidth,
        float quadHeight,
        TextureFilterProfile filterProfile = TextureFilterProfile::Ui) const;
    void submitHudQuadBatch(
        std::span<const GameplayHudBatchQuad> quads,
        TextureFilterProfile filterProfile = TextureFilterProfile::Ui) const;
    // Draws what the HUD functions above have collected since the last flush (docs/HUD_RENDERING.md). Called
    // before every frame is presented, and before anything else draws into the HUD view.
    void flushHudDrawList() const;
    // What the HUD view has drawn since the game started, for the performance log's per-frame averages.
    struct HudDrawListStats
    {
        uint64_t draws = 0;
        uint64_t primitives = 0;
        uint64_t vertices = 0;
    };
    const HudDrawListStats &hudDrawListStats() const;
    // Prints the next flush's draws, one line each with its texture and primitive count ([HudDraw]): what a HUD
    // change costs in draws, and which textures break its batches.
    void logNextHudDrawList() const;
    void submitWorldHudQuadBatch(std::span<const GameplayHudBatchQuad> quads,
        uint16_t viewId, const bx::Vec3 &origin, const bx::Vec3 &right, const bx::Vec3 &up,
        TextureFilterProfile filterProfile = TextureFilterProfile::UiIllustration) const;
    // The textured program, or the tinted one with its colour set for the next submit.
    bgfx::ProgramHandle hudProgramForTint(uint32_t tintAbgr) const;
    void renderHudFontLayer(
        const GameplayHudFontHandle &font,
        const GameplayHudFontLayer &layer,
        const std::string &text,
        float textX,
        float textY,
        float fontScale,
        const GameplayResolvedHudLayoutElement *pClip = nullptr) const;
    // Several lines of one font layer in one batch: an outline's copies or a row of labels cost one draw, not one
    // each. Lines that overlap draw in the order given.
    void renderHudFontLayerRuns(
        const GameplayHudFontHandle &font,
        const GameplayHudFontLayer &layer,
        std::span<const GameplayHudTextRun> runs,
        float fontScale) const;
    bool ensurePortraitRuntimeLoaded();
    void resetPortraitFxStates(size_t memberCount);
    void resetPortraitPresentationState(size_t memberCount);
    GameplayPortraitPresentationState &portraitPresentationState();
    const GameplayPortraitPresentationState &portraitPresentationState() const;
    // The face a character shows now: its portrait animation's frame, or the resting frame 01 when that frame's art
    // is missing (a content mod's portrait with fewer than the 56 frames).
    std::string resolvePortraitTextureName(const Character &character);
    // The resting face of a character known only by its portrait picture (another player of a co-op session).
    static std::string portraitTextureNameForPicture(uint32_t pictureId);
    // A character's resting face: its own portrait art where it names one (Character::portraitTextureName, as the
    // characters of the selection table do), else the picture of its number.
    static std::string restingPortraitTextureName(const std::string &portraitTextureName, uint32_t pictureId);
    bool triggerPortraitFxAnimation(const std::string &animationName, const std::vector<size_t> &memberIndices);
    void triggerPortraitSpellFx(const PartySpellCastResult &result);
    const PortraitFxEventEntry *findPortraitFxEvent(PortraitFxEventKind kind) const;
    const FaceAnimationEntry *findFaceAnimation(FaceAnimationId animationId) const;
    uint32_t defaultPortraitAnimationLengthTicks(PortraitId portraitId) const;
    void renderPortraitFx(
        size_t memberIndex,
        float portraitX,
        float portraitY,
        float portraitWidth,
        float portraitHeight) const;
    bool initializeHouseVideoPlayer();
    void shutdownHouseVideoPlayer();
    void stopHouseVideoPlayback();
    bool playHouseVideo(const std::string &videoStem);
    bool playHouseVideo(const std::string &videoStem, const std::string &videoDirectory);
    void setHouseVideoAudioVolume(float volume);
    void updateHouseVideoPlayback(float deltaSeconds);
    bool renderHouseVideoFrame(float x, float y, float quadWidth, float quadHeight) const;

private:
    void registerHudTextureUvScales(size_t firstTexture);
    // The ellipses of submitHudTexturedEllipses, drawn only where their UVs fall inside the crop box.
    void submitHudEllipseFans(bgfx::TextureHandle textureHandle, std::span<const GameplayUiViewportRect> rects,
        float u0, float v0, float u1, float v1, float cropU0, float cropV0, float cropU1, float cropV1) const;
    // The loaded face a handle names: a HUD font, or the shared cache's face at the handle's pixel height.
    const GameplayHudFontData *hudFontData(const GameplayHudFontHandle &font) const;
    void recordPerformanceAssetLoad(
        GameplayUiAssetLoadKind kind,
        const std::string &name,
        uint64_t loadNanoseconds,
        bool success,
        int width,
        int height,
        bool hasColor = false,
        uint32_t colorAbgr = 0);
    void clearHudResources();
    void clearPortraitRuntime();

    struct HudLayoutResolutionCacheKey
    {
        std::string layoutId;
        int screenWidth = 0;
        int screenHeight = 0;
        float fallbackWidth = 0.0f;
        float fallbackHeight = 0.0f;
    };

    // Looks the cache up without copying the layout id (the HUD resolves many elements every frame).
    struct HudLayoutResolutionCacheView
    {
        std::string_view layoutId;
        int screenWidth = 0;
        int screenHeight = 0;
        float fallbackWidth = 0.0f;
        float fallbackHeight = 0.0f;
    };

    struct HudLayoutResolutionCacheKeyHash
    {
        using is_transparent = void;
        size_t operator()(const HudLayoutResolutionCacheKey &key) const;
        size_t operator()(const HudLayoutResolutionCacheView &key) const;
    };

    struct HudLayoutResolutionCacheKeyEqual
    {
        using is_transparent = void;
        template <typename First, typename Second>
        bool operator()(const First &first, const Second &second) const
        {
            return first.layoutId == second.layoutId
                && first.screenWidth == second.screenWidth
                && first.screenHeight == second.screenHeight
                && first.fallbackWidth == second.fallbackWidth
                && first.fallbackHeight == second.fallbackHeight;
        }
    };

    const UiLayoutManager::LayoutElement *findStaticHudLayoutElement(const char *pLayoutId) const;
    void clearHudLayoutLookupCaches() const;

    const Engine::AssetFileSystem *m_pAssetFileSystem = nullptr;
    std::string m_assetWorldId;
    Engine::AssetScaleTier m_iconAssetScaleTier = Engine::AssetScaleTier::X1;
    bool m_layoutsLoaded = false;
    bool m_assetsPreloaded = false;
    bool m_portraitRuntimeLoaded = false;
    bool m_houseVideoPlayerInitialized = false;
    bool m_performanceFrameEnabled = false;
    size_t m_performanceAssetLoadEventOverflowCount = 0;
    std::vector<GameplayUiAssetLoadPerformanceEvent> m_performanceAssetLoadEvents;
    GameplayUiOverlayFramePerformanceDiagnostics m_lastOverlayFramePerformanceDiagnostics = {};
    const GameDataRepository *m_pDataRepository = nullptr;
    GameplayAssetLoadCache m_assetLoadCache;
    // Which pixels of a HUD texture are opaque, for the hit test (isOpaqueHudPixelAtPoint): a gamepad asks it for every
    // item drawn, every frame, so each texture is decoded once and only its opacity kept (one byte a pixel). found is
    // false for art with no image of its own. Cleared with the HUD textures.
    struct HudHitPixels
    {
        bool found = false;
        int width = 0;
        int height = 0;
        std::vector<uint8_t> opaque;
    };
    static std::vector<uint8_t> opacityOfBgraPixels(const std::vector<uint8_t> &pixels);
    std::unordered_map<std::string, HudHitPixels> m_hudHitPixelsByKey;
    UiLayoutManager m_layoutManager;
    GameplayHudLayoutCache m_gameplayHudLayoutCache;
    mutable std::unordered_map<std::string, const UiLayoutManager::LayoutElement *> m_hudLayoutElementLookupCache;
    mutable std::unordered_map<const char *, const UiLayoutManager::LayoutElement *>
        m_staticHudLayoutElementLookupCache;
    mutable std::unordered_map<
        HudLayoutResolutionCacheKey,
        std::optional<GameplayResolvedHudLayoutElement>,
        HudLayoutResolutionCacheKeyHash,
        HudLayoutResolutionCacheKeyEqual> m_hudLayoutResolutionCache;
    EventDialogTopicLayout m_eventDialogTopicLayout;
    std::vector<GameplayHudTextureData> m_hudTextureHandles;
    // UV scales of cooked HUD art padded to whole 4x4 blocks, by texture handle (see GameplayHudTextureData::uScale).
    // How a texture draws through the HUD draw list, for the handles that need more than their own texture as it
    // is: cooked art is padded (its UVs are scaled), and a solid colour's 1x1 texture draws as that colour's texel
    // of the shared palette, so every solid colour on the HUD shares one texture and can share a draw.
    struct HudDrawTexture
    {
        float uScale = 1.0f;
        float vScale = 1.0f;
        std::optional<GameplayHudPaletteColor> paletteColor;
    };
    std::unordered_map<uint16_t, HudDrawTexture> m_hudDrawTextures;
    // Where a primitive's vertices go: the draw state, and the primitive's UVs as that state's texture takes them.
    struct HudDrawTarget
    {
        HudDrawState state;
        HudDrawTexture texture;

        float u(float value) const
        {
            return texture.paletteColor ? texture.paletteColor->u : value * texture.uScale;
        }

        float v(float value) const
        {
            return texture.paletteColor ? texture.paletteColor->v : value * texture.vScale;
        }
    };
    HudDrawTarget hudDrawTarget(bgfx::TextureHandle textureHandle, TextureFilterProfile filterProfile,
        uint32_t samplerFlags) const;
    std::unordered_map<std::string, size_t> m_hudTextureIndexByName;
    // Portrait frames with no art: shown as the face's frame 01, looked up once.
    std::unordered_set<std::string> m_missingPortraitFrames;
    std::unordered_map<std::string, std::string> m_dynamicHudTextureContentSignatures;
    std::vector<GameplayHudFontData> m_hudFontHandles;
    std::vector<GameplayHudTextureColorTextureData> m_hudTextureColorTextureHandles;
    bgfx::TextureHandle m_hudPaletteTextureHandle = BGFX_INVALID_HANDLE;
    std::unordered_map<uint32_t, uint16_t> m_hudPaletteSlotByColor;
    std::unordered_map<std::string, float> m_hudLayoutRuntimeWidthOverrides;
    std::unordered_map<std::string, float> m_hudLayoutRuntimeHeightOverrides;
    HudScaleFactors m_hudScaleFactors;
    std::vector<GameplayRenderedInspectableHudItem> m_renderedInspectableHudItems;
    std::vector<GameplayRenderedGamepadButton> m_renderedGamepadButtons;
    bool m_gamepadTargetRecordingSuppressed = false;
    GameplayHudScreenState m_renderedInspectableHudScreenState = GameplayHudScreenState::Gameplay;
    std::string m_townPortalDestinationsMapFileName;
    std::vector<GameplayTownPortalContinent> m_townPortalContinents;
    size_t m_townPortalContinentIndex = 0;
    size_t m_townPortalHomeContinentIndex = 0;
    std::string m_webOfWorldsLastPlanetKey;
    bool m_townPortalDestinationsLoaded = false;
    GameplayHudRenderBackend m_hudRenderBackend;
    mutable HudArcMeshCache m_hudArcMeshCache;
    mutable HudDrawList m_hudDrawList;
    mutable HudDrawListStats m_hudDrawListStats;
    mutable bool m_logNextHudDrawList = false;
    void logHudDrawList() const;
    void hudPrimitivesAdded() const;
    SpriteAtlasCache *m_pSpriteAtlasCache = nullptr;
    ActorModelPreview *m_pActorModelPreview = nullptr;
    ActorModelPreview *m_pActorTalkPortrait = nullptr;
    GameplayActorInspectClock m_actorInspectClock;
    std::array<bgfx::UniformHandle, 6> m_previewUniforms = {{
        BGFX_INVALID_HANDLE, BGFX_INVALID_HANDLE, BGFX_INVALID_HANDLE,
        BGFX_INVALID_HANDLE, BGFX_INVALID_HANDLE, BGFX_INVALID_HANDLE}};
    std::vector<GameplayPortraitFxState> m_portraitFxStates;
    GameplayPortraitPresentationState m_portraitPresentationState;
    std::unordered_map<std::string, GameplayHudLoopingAnimationState> m_movementIconAnimationStates;
    HouseVideoPlayer m_houseVideoPlayer;
};
}
