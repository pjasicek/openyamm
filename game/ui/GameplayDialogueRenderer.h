#pragma once

#include <bgfx/bgfx.h>

#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class GameplayScreenRuntime;
class Party;
struct EventDialogContent;
struct HouseEntry;

class GameplayDialogueRenderer
{
public:
    static void renderDialogueOverlay(
        GameplayScreenRuntime &context,
        int width,
        int height,
        bool renderAboveHud);
    static bool shouldRenderInCurrentPass(bool renderAboveHud, int hudZThreshold, int zIndex);
    static bool isDialogueFrameSubtree(GameplayScreenRuntime &context, const std::string &layoutId);
    static void renderBlackoutBackdrop(
        GameplayScreenRuntime &context,
        int screenWidth,
        int screenHeight,
        float viewportX,
        float viewportWidth);
    static void updateHouseShopHoverTopicText(
        GameplayScreenRuntime &context,
        int width,
        int height,
        float dialogMouseX,
        float dialogMouseY,
        std::optional<std::string> &hoveredHouseServiceTopicText);
    static void renderHouseShopOverlay(
        GameplayScreenRuntime &context,
        int width,
        int height,
        float dialogMouseX,
        float dialogMouseY,
        std::string &dialogueResponseHintText,
        bool renderAboveHud);
    static void renderDialogueTextureElement(
        GameplayScreenRuntime &context,
        const std::string &layoutId,
        int width,
        int height,
        float dialogMouseX,
        float dialogMouseY,
        bool showDialogueTextFrame,
        bool showDialogueVideoArea,
        bool showEventDialogPanel,
        const HouseEntry *pHostHouseEntry,
        const Party *pParty,
        bool renderAboveHud);
    static void renderDialogueLabelById(
        GameplayScreenRuntime &context,
        const std::string &layoutId,
        const std::string &label,
        int width,
        int height,
        bool renderAboveHud);
    static void renderDialogueEventPanel(
        GameplayScreenRuntime &context,
        int width,
        int height,
        float dialogMouseX,
        float dialogMouseY,
        bool renderAboveHud,
        bool showEventDialogPanel,
        bool isResidentSelectionMode,
        const HouseEntry *pHostHouseEntry,
        const std::optional<std::string> &hoveredHouseServiceTopicText,
        bool suppressServiceTopicsForShopOverlay);
    static void renderDialogueBodyText(
        GameplayScreenRuntime &context,
        int width,
        int height,
        bool renderAboveHud,
        const std::vector<std::string> &dialogueBodyLines);

    // The buttons of the event panel, laid out once for the panel that draws them and the input that hit-tests them.
    // Up to five rows keep the topic row template's size; more (an event's choice box, Kore S-3; a shop that teaches
    // eight skills, GH-219) stand closer and are drawn smaller, in steps, until they fit the height the panel leaves
    // them. When the smallest does not fit, the rows are one page of the list with a "Next" row at its end.
    struct EventTopicRows
    {
        // The action of the first row; the rows after it are the actions after it, but for the "Next" row.
        size_t firstAction = 0;
        // Set when the last row is "Next": the action it selects, whose page then shows.
        std::optional<size_t> nextPageAction;
        float scale = 1.0f;
        float lineHeight = 0.0f;
        float rowGap = 0.0f;
        std::vector<std::vector<std::string>> lines;
        std::vector<float> rowHeights;
        std::vector<float> textHeights;
        float totalHeight = 0.0f;
    };
    static EventTopicRows layoutEventTopicRows(
        GameplayScreenRuntime &context,
        int width,
        int height,
        float panelScale,
        float panelInnerWidth,
        const std::vector<std::string> &labels,
        float availableHeight,
        size_t selectedAction);
    static std::vector<std::string> eventTopicLabels(const EventDialogContent &dialog);
    // The panel's heading: a transition's title, an event box's own title or the host house's name.
    static std::string eventPanelHeading(const EventDialogContent &dialog, const HouseEntry *pHostHouseEntry);
    // The height a heading or an NPC's name takes: its template's, or more when it wraps onto more lines. The hit
    // test needs it to find the rows below where the panel draws them.
    static float eventPanelTitleHeight(
        const GameplayScreenRuntime &context,
        const std::string &layoutId,
        float width,
        float templateHeight,
        float scale,
        const std::string &label);

private:
    // The popup over the scene that offers to reset a cleared dungeon on the way in (transitionResetPopupOpen).
    static void renderTransitionResetPopup(GameplayScreenRuntime &view, int width, int height, bool renderAboveHud);
    // The sell screen's Sell trash button (Cancel while picking) and the pick's confirm button
    // (HouseServiceRuntime::offersSellTrash); none while the merchant's offer for a hovered item shows.
    static void renderSellTrashButtons(
        GameplayScreenRuntime &view,
        int width,
        int height,
        const HouseEntry &houseEntry,
        bool offerShown,
        bool renderAboveHud);
    static void submitTextureHandleQuad(
        GameplayScreenRuntime &context,
        bgfx::TextureHandle textureHandle,
        float x,
        float y,
        float quadWidth,
        float quadHeight);
    static void renderDialogueVideoArea(
        GameplayScreenRuntime &context,
        const HouseEntry *pHostHouseEntry,
        const Party *pParty,
        float x,
        float y,
        float quadWidth,
        float quadHeight);
    static void submitTextureHandleQuadUv(
        GameplayScreenRuntime &context,
        bgfx::TextureHandle textureHandle,
        float x,
        float y,
        float quadWidth,
        float quadHeight,
        float u0,
        float v0,
        float u1,
        float v1);
};
} // namespace OpenYAMM::Game
