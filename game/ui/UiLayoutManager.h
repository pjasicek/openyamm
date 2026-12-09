#pragma once

#include "engine/AssetFileSystem.h"

#include <array>
#include <cstdint>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
// The HUD size groups of the Interface settings (a layout element's `scale_group`, inherited by its children). Hud
// follows the global HUD size only; the three others follow it unless the player gave the group its own size.
enum class HudScaleGroup : uint8_t
{
    None,
    Hud,
    PartyBar,
    TopBar,
    Minimap
};

// The player's size of each group, a multiplier on the window fit of every element in it (1 for None).
struct HudScaleFactors
{
    std::array<float, 5> factors = {1.0f, 1.0f, 1.0f, 1.0f, 1.0f};

    float of(HudScaleGroup group) const
    {
        return factors[size_t(group)];
    }

    bool operator==(const HudScaleFactors &) const = default;
};

class UiLayoutManager
{
public:
    enum class LayoutAnchor
    {
        TopLeft,
        TopCenter,
        TopRight,
        Left,
        Center,
        Right,
        BottomLeft,
        BottomCenter,
        BottomRight
    };

    enum class LayoutAttachMode
    {
        None,
        RightOf,
        LeftOf,
        Above,
        Below,
        CenterAbove,
        CenterBelow,
        InsideLeft,
        InsideRight,
        InsideTopCenter,
        InsideTopLeft,
        InsideTopRight,
        InsideBottomLeft,
        InsideBottomCenter,
        InsideBottomRight,
        CenterIn
    };

    enum class LayoutAnchorSpace
    {
        Viewport,
        Screen
    };

    enum class TextAlignX
    {
        Left,
        Center,
        Right
    };

    enum class TextAlignY
    {
        Top,
        Middle,
        Bottom
    };

    struct MeterArc
    {
        float startDegrees = 0;
        float sweepDegrees = 0;
        float strokeWidth = 0;
    };

    struct LayoutElement
    {
        std::string id;
        std::string normalizedId;
        std::string screen;
        std::string normalizedScreen;
        LayoutAnchor anchor = LayoutAnchor::TopLeft;
        LayoutAnchorSpace anchorSpace = LayoutAnchorSpace::Viewport;
        std::string parentId;
        LayoutAttachMode attachTo = LayoutAttachMode::None;
        float gapX = 0.0f;
        float gapY = 0.0f;
        float offsetX = 0.0f;
        float offsetY = 0.0f;
        float width = 0.0f;
        float height = 0.0f;
        std::optional<MeterArc> meterArc;
        std::string bottomToId;
        float bottomGap = 0.0f;
        float minScale = 1.0f;
        float maxScale = 8.0f;
        float scaleReferenceWidth = 0.0f;
        float scaleReferenceHeight = 0.0f;
        bool hasExplicitScale = false;
        HudScaleGroup scaleGroup = HudScaleGroup::None;
        int zIndex = 0;
        bool visible = true;
        bool interactive = false;
        std::string primaryAsset;
        std::string hoverAsset;
        std::string pressedAsset;
        std::string selectedAsset;
        std::string disabledAsset;
        std::string secondaryAsset;
        std::string tertiaryAsset;
        std::string quaternaryAsset;
        std::string quinaryAsset;
        std::string fontName;
        std::string labelText;
        uint32_t textColorAbgr = 0xffffffffu;
        TextAlignX textAlignX = TextAlignX::Left;
        TextAlignY textAlignY = TextAlignY::Top;
        float textScale = 1.0f;
        float textPadX = 0.0f;
        float textPadY = 0.0f;
        std::string notes;
    };

    uint64_t revision() const
    {
        return m_revision;
    }
    void clear();
    bool loadLayoutFile(const Engine::AssetFileSystem &assetFileSystem, const std::string &path);
    bool loadLayoutText(const std::string &sourceName, const std::string &text);

    const LayoutElement *findElement(const std::string &layoutId) const;
    const std::vector<std::string> &sortedLayoutIdsForScreenCached(const std::string &screen) const;
    std::vector<std::string> sortedLayoutIdsForScreen(const std::string &screen) const;
    int maxZIndexForScreen(const std::string &screen) const;
    static int defaultZIndexForScreen(const std::string &screen);

    const std::unordered_map<std::string, LayoutElement> &elements() const;

private:
    uint64_t m_revision = 0;
    std::vector<std::string> m_layoutOrder;
    std::unordered_map<std::string, LayoutElement> m_layoutElements;
    std::unordered_map<std::string, const LayoutElement *> m_layoutElementByLookupId;
    mutable std::unordered_map<std::string, std::vector<std::string>> m_sortedLayoutIdsByScreen;
};
}
