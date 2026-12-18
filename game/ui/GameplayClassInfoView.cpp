#include "game/ui/GameplayClassInfoView.h"

#include "engine/Localization.h"
#include "engine/Utf8Text.h"
#include "game/data/GameDataRepository.h"
#include "game/rules/ClassRules.h"
#include "game/rules/GameRules.h"
#include "game/ui/ClassInfoPanel.h"
#include "game/ui/GameplayHudCommon.h"
#include "game/ui/GameplayObsidianPainter.h"

#include <algorithm>
#include <cmath>
#include <sstream>

namespace OpenYAMM::Game
{
namespace
{
// The panel in the party sheet's CSS pixels (ClassInfoPanel.h): the race's card and then the class's traits, each under
// its name, in lines larger than party creation's 14 and 16 and grouped as bonuses, information and maluses (the user,
// 2026-12-12).
constexpr float Margin = 48;
constexpr float TextWidth = 620;
constexpr float PanelWidth = Margin + TextWidth + Margin;
constexpr float ContentWidth = PanelWidth - 2 * Margin;
constexpr float TitleTop = 32;
constexpr float HeadingHeight = 48;
constexpr float HeadingGap = 8;
constexpr float SectionGap = 26;
constexpr float BottomMargin = 40;
constexpr float CaptionWidth = 240;
constexpr float LineSize = 20;
constexpr float RaceNameSize = 32;
constexpr float DescriptionSize = 18;
// The race card's name colour (NewGameScreen::drawCreationRaceCard).
constexpr uint32_t RaceNameText = 0xffb7e7d9u;
constexpr uint32_t DescriptionText = 0xffb1c7cfu;
// The Settings frame as Battle Orders draws it: a nine-slice of its x2 art, 120 texels of carving at each corner.
constexpr float FrameEdge = 120;
// The share of the window's height the panel may take before it is set smaller.
constexpr float FitShare = 0.96f;
// The smallest share of its size a one-line text is set at to fit its place (a longer language) before it is cut.
constexpr float MinimumFit = 0.6f;
constexpr uint32_t Shade = GameplayObsidianColors::abgr(0x020606, 0xb0);
constexpr uint32_t CaptionText = 0xff7f9793u;

// The class panel drawn on the HUD's draw list (HUD_RENDERING.md) through the Obsidian painter: its page units are the
// party sheet's CSS pixels. Text uses the faces rasterized at their drawn pixel height, as party creation's sheet does,
// so the panel's larger text stays crisp (the painter enlarges the faces' layout-size atlases).
class HudClassInfoCanvas final : public ClassInfoCanvas
{
public:
    HudClassInfoCanvas(GameplayScreenRuntime &context, const GameplayResolvedHudLayoutElement &page)
        : m_context(context)
        , m_page(page)
        , m_painter(context, page)
    {
    }

    void text(const ClassInfoRect &box, const std::string &value, ClassInfoFont font, float size, uint32_t colour,
        int align) override
    {
        float height = glyphHeight(font, size);
        const float full = width(font, height, value);

        if (full > box.width && full > 0)
        {
            height *= std::max(MinimumFit, box.width / full);
        }

        const std::string shown = fitted(font, height, value, box.width);
        const float shownWidth = width(font, height, shown);
        const float x = align < 0 ? box.x : align == 0 ? box.x + (box.width - shownWidth) / 2
                                                       : box.x + box.width - shownWidth;
        draw(font, height, colour, {{shown, x, box.y + std::max(0.0f, (box.height - height) / 2)}});
    }

    float textWidth(const std::string &value, ClassInfoFont font, float size) override
    {
        return width(font, glyphHeight(font, size), value);
    }

    void paragraph(const ClassInfoRect &box, const std::string &value, ClassInfoFont font, float size,
        uint32_t colour, bool centred) override
    {
        const float height = glyphHeight(font, size);
        std::vector<GameplayHudTextRun> lines;
        float y = box.y;

        for (const std::string &line : wrap(value, font, size, box.width))
        {
            const float x = centred ? box.x + (box.width - width(font, height, line)) / 2 : box.x;
            lines.push_back({line, x, y});
            y += height * 1.2f;
        }

        draw(font, height, colour, lines);
    }

    float paragraphHeight(const std::string &value, ClassInfoFont font, float size, float width) override
    {
        const size_t lines = wrap(value, font, size, width).size();
        const float height = glyphHeight(font, size);
        return lines == 0 ? 0.0f : height + float(lines - 1) * height * 1.2f;
    }

    void fill(const ClassInfoRect &box, uint32_t colour) override
    {
        m_painter.fill(m_painter.rect(box.x, box.y, box.width, box.height), colour);
    }

    void texture(const std::string &name, const ClassInfoRect &box, uint32_t tint) override
    {
        m_painter.texture(name, m_painter.rect(box.x, box.y, box.width, box.height), tint);
    }

private:
    static std::string fontName(ClassInfoFont font)
    {
        switch (font)
        {
        case ClassInfoFont::Title:
            return "fondamento";
        case ClassInfoFont::Row:
            return "menu_arrus";
        default:
            return "menu_lucida";
        }
    }

    // A CSS size as the glyph height in page units: the party sheet sets the recreated faces 20 % larger.
    static float glyphHeight(ClassInfoFont font, float size)
    {
        return size * (font == ClassInfoFont::Title ? 1.0f : 1.2f);
    }

    // The face rasterized at a glyph height in page units, in whole screen pixels.
    std::optional<GameplayScreenRuntime::HudFontHandle> face(ClassInfoFont font, float height) const
    {
        return m_context.findHudFont(fontName(font), std::max(6, int(std::lround(height * m_page.scale))));
    }

    float width(ClassInfoFont font, float height, const std::string &value) const
    {
        const std::optional<GameplayScreenRuntime::HudFontHandle> handle = face(font, height);
        return handle && m_page.scale > 0 ? m_context.measureHudTextWidth(*handle, value) / m_page.scale : 0.0f;
    }

    // The text cut at a character with an ellipsis to fit the width (page units).
    std::string fitted(ClassInfoFont font, float height, const std::string &value, float available) const
    {
        if (width(font, height, value) <= available)
        {
            return value;
        }

        std::string cut = value;

        while (!cut.empty())
        {
            cut.pop_back();

            while (!cut.empty() && (static_cast<unsigned char>(cut.back()) & 0xc0) == 0x80)
            {
                cut.pop_back();
            }

            if (width(font, height, cut + "...") <= available)
            {
                return cut + "...";
            }
        }

        return {};
    }

    std::vector<std::string> wrap(const std::string &value, ClassInfoFont font, float size, float width) const
    {
        const std::optional<GameplayScreenRuntime::HudFontHandle> handle = face(font, glyphHeight(font, size));
        std::vector<std::string> lines;

        if (!handle)
        {
            return lines;
        }

        std::istringstream paragraphs(value);
        std::string paragraph;

        while (std::getline(paragraphs, paragraph))
        {
            const std::vector<std::string> wrapped =
                m_context.wrapHudTextToWidth(*handle, paragraph, width * m_page.scale);
            lines.insert(lines.end(), wrapped.begin(), wrapped.end());
        }

        return lines;
    }

    // Lines at page units, placed on whole screen pixels and drawn at the face's own size.
    void draw(ClassInfoFont font, float height, uint32_t colour, std::vector<GameplayHudTextRun> lines) const
    {
        const std::optional<GameplayScreenRuntime::HudFontHandle> handle = face(font, height);

        if (!handle || lines.empty())
        {
            return;
        }

        for (GameplayHudTextRun &line : lines)
        {
            line.x = std::round(m_page.x + line.x * m_page.scale);
            line.y = std::round(m_page.y + line.y * m_page.scale);
        }

        m_context.renderHudTextRuns(*handle, colour, lines, 1.0f);
    }

    GameplayScreenRuntime &m_context;
    GameplayResolvedHudLayoutElement m_page;
    GameplayObsidianPainter m_painter;
};
}

namespace GameplayClassInfoView
{
void render(GameplayScreenRuntime &context, int width, int height)
{
    const Character *pCharacter = context.selectedCharacterScreenCharacter();
    const CharacterInspectTable *pInspectTable = context.characterInspectTable();
    const ClassSkillTable *pClassTable = context.classSkillTable();

    if (pCharacter == nullptr || pInspectTable == nullptr || pClassTable == nullptr || width <= 0 || height <= 0
        || !context.hasHudRenderResources())
    {
        return;
    }

    const GameDataRepository &data = context.gameData();
    const ClassInfoPanel::Content content =
        ClassInfoPanel::characterClassContent(*pInspectTable, *pClassTable, pCharacter->className);
    const std::string raceName = data.mergedCharacterSelectionTable().raceNameForId(pCharacter->raceId).value_or("");
    const std::vector<ClassInfoPanel::MarkedLine> raceLines = ClassInfoPanel::markedLines(characterRaceCardLines(
        data, pCharacter->raceId, gameRulesFor(context.partyReadOnly()).classes.raceNotes(*pCharacter)));
    const std::vector<ClassInfoPanel::MarkedLine> classLines = ClassInfoPanel::markedLines(content.traits);

    // Top-down: the race's name and the character, its card's lines; the class's picture and name, its traits (its
    // description when it has none). The lines of each stand in groups: bonuses, information, maluses. Returns the
    // height.
    const auto layout = [&](ClassInfoCanvas &canvas, bool draw)
    {
        float y = TitleTop;

        if (!raceName.empty())
        {
            if (draw)
            {
                canvas.text({Margin, y, ContentWidth - CaptionWidth - 20, HeadingHeight}, raceDisplayName(raceName),
                    ClassInfoFont::Title, RaceNameSize, RaceNameText, -1);
            }

            y += HeadingHeight + HeadingGap;
            y += ClassInfoPanel::drawGroupedLines(canvas, raceLines, Margin, y, TextWidth, LineSize, draw);
            y += SectionGap;
        }

        if (draw)
        {
            ClassInfoPanel::drawTitle(canvas, content, Margin, y - 2, ContentWidth);
        }

        y += HeadingHeight + HeadingGap;

        if (!classLines.empty())
        {
            return y + ClassInfoPanel::drawGroupedLines(canvas, classLines, Margin, y, TextWidth, LineSize, draw);
        }

        for (size_t index = 0; index < content.description.size(); ++index)
        {
            const std::string &paragraph = content.description[index];
            y += index > 0 ? 10 : 0;
            const float paragraphHeight =
                canvas.paragraphHeight(paragraph, ClassInfoFont::Text, DescriptionSize, TextWidth);

            if (draw)
            {
                canvas.paragraph({Margin, y, TextWidth, paragraphHeight}, paragraph, ClassInfoFont::Text,
                    DescriptionSize, DescriptionText, false);
            }

            y += paragraphHeight;
        }

        return y;
    };

    // The whole window, as party creation lays out its sheet (not the HUD's 4:3 viewport).
    const GameplayUiViewportRect viewport{0, 0, float(width), float(height)};

    // The party sheet's scale for the window (Choose Class's size), smaller when the whole panel would not fit; text
    // wraps a little differently at another size, so the height is measured again at the smaller one.
    float scale = std::min(viewport.width / 1600.0f, viewport.height / 900.0f);
    float panelHeight = 0;

    for (int pass = 0; pass < 2; ++pass)
    {
        HudClassInfoCanvas measure(context, {0, 0, 0, 0, scale});
        panelHeight = layout(measure, false) + BottomMargin;
        const float fit = std::min(viewport.height * FitShare / panelHeight, viewport.width * FitShare / PanelWidth);

        if (fit >= scale)
        {
            break;
        }

        scale = fit;
    }

    const GameplayResolvedHudLayoutElement page{
        std::round(viewport.x + (viewport.width - PanelWidth * scale) / 2),
        std::round(viewport.y + (viewport.height - panelHeight * scale) / 2), PanelWidth * scale, panelHeight * scale,
        scale};
    const GameplayObsidianPainter painter(context, page);
    painter.fill({0, 0, float(width), float(height)}, Shade);
    painter.sliced("hud_x2/menus/omenu_frame.png", {page.x, page.y, page.width, page.height}, FrameEdge,
        float(height) / 960.0f);

    HudClassInfoCanvas canvas(context, page);
    canvas.text({PanelWidth - Margin - CaptionWidth, TitleTop + 14, CaptionWidth, 20},
        Engine::Utf8::upper(Engine::tr("{name} · level {level}",
            {{"name", pCharacter->displayName()}, {"level", pCharacter->level}})),
        ClassInfoFont::Text, 12, CaptionText, 1);
    layout(canvas, true);
}
}
}
