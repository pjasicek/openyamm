#include "game/ui/ClassInfoPanel.h"

#include "engine/Localization.h"
#include "engine/Utf8Text.h"
#include "game/rules/ClassTraits.h"
#include "game/tables/CharacterInspectTable.h"
#include "game/tables/ClassSkillTable.h"
#include "game/ui/screens/PartyCreationSheet.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <iterator>
#include <sstream>

namespace OpenYAMM::Game
{
namespace
{
// Colours (ABGR) of the party sheet (c2.html).
constexpr uint32_t TitleText = 0xffa8d1e6u;
constexpr uint32_t DescriptionText = 0xffb1c7cfu;
// A line's colour by its tone: a bonus green and a malus red as the race card's (NewGameScreen::drawRaceCard),
// information blue (the user, 2026-12-12).
constexpr uint32_t InfoText = 0xffecbc8cu;
constexpr uint32_t BonusText = 0xff8ad3b7u;
constexpr uint32_t MalusText = 0xff8ba0f0u;
constexpr uint32_t TraitRule = 0x12ffffffu;
constexpr uint32_t CaptionText = 0xff7f9793u;
constexpr uint32_t MarkerGold = 0xff86bfd8u;
constexpr uint32_t ClassNameText = 0xff92abb2u;
constexpr uint32_t CurrentClassText = 0xffc0f0ffu;
constexpr uint32_t CurrentColumn = 0x1c8dc5e1u;
constexpr uint32_t RaisedCell = 0x245ac4e9u;
constexpr uint32_t SkillText = 0xffbbd3ddu;
constexpr uint32_t NeverText = 0xff4a504au;
constexpr uint32_t HeaderRule = 0xff47636du;
constexpr uint32_t GroupRule = 0x1affffffu;
constexpr uint32_t RowRule = 0x0dffffffu;
constexpr std::array<uint32_t, 5> MasteryColours = {0xff6c766fu, 0xff929e9cu, 0xffe2ecf0u, 0xffccd88fu, 0xff4cc9f2u};
// The smallest share of its size a class name in the table's header is set at to fit its column.
constexpr float MinimumFit = 0.6f;

constexpr float DescriptionSize = 14;
constexpr float ParagraphGap = 8;
constexpr float TraitsGap = 14;
constexpr float TraitSize = 16;

const char *const DiamondGlyph = "hud_x2/menus/omenu_glyph_diamond.png";
const char *const RingGlyph = "hud_x2/menus/omenu_glyph_ring.png";

const char *const StarGlyph = "hud_x2/menus/omenu_glyph_star.png";
const char *const UpGlyph = "hud_x2/menus/omenu_glyph_up.png";
const char *const DownGlyph = "hud_x2/menus/omenu_glyph_down.png";
const char *const SparkGlyph = "hud_x2/menus/omenu_glyph_spark.png";

uint32_t toneColour(ClassInfoPanel::LineTone tone)
{
    switch (tone)
    {
    case ClassInfoPanel::LineTone::Bonus:
        return BonusText;
    case ClassInfoPanel::LineTone::Malus:
        return MalusText;
    default:
        return InfoText;
    }
}

std::string toneCaption(ClassInfoPanel::LineTone tone)
{
    switch (tone)
    {
    case ClassInfoPanel::LineTone::Bonus:
        return Engine::trc("class view group", "Bonus");
    case ClassInfoPanel::LineTone::Malus:
        return Engine::trc("class view group", "Malus");
    default:
        return Engine::trc("class view group", "Info");
    }
}

std::string localizedDescription(const CharacterInspectTable &inspectTable, const std::string &className)
{
    const ClassInspectEntry *pEntry = inspectTable.getClass(className);
    return pEntry != nullptr && !pEntry->description.empty() ? Engine::localize(pEntry->description) : std::string();
}
}

namespace ClassInfoPanel
{
std::string masteryLetter(SkillMastery mastery)
{
    switch (mastery)
    {
    case SkillMastery::Normal:
        return Engine::trc("mastery letter", "N");
    case SkillMastery::Expert:
        return Engine::trc("mastery letter", "E");
    case SkillMastery::Master:
        return Engine::trc("mastery letter", "M");
    case SkillMastery::Grandmaster:
        return Engine::trc("mastery letter", "G");
    default:
        return {};
    }
}

uint32_t masteryColour(SkillMastery mastery)
{
    return MasteryColours[std::min<size_t>(size_t(mastery), MasteryColours.size() - 1)];
}

std::string lineFirstClass(const ClassSkillTable &classTable, const std::string &className)
{
    const ClassMetadataEntry *pMetadata = classTable.classMetadata(className);

    if (pMetadata == nullptr)
    {
        return className;
    }

    for (uint32_t step = 0; step < pMetadata->promotionStep; ++step)
    {
        const std::vector<std::string> classes = classTable.classNamesOfKind(pMetadata->classKind, step);

        if (!classes.empty())
        {
            return classes.front();
        }
    }

    return className;
}

Content classContent(const CharacterInspectTable &inspectTable, const std::string &className)
{
    Content content;
    content.iconTexture = classIconTextureName(className);
    content.name = Engine::localize(displayClassName(className), "class");

    if (std::string description = localizedDescription(inspectTable, className); !description.empty())
    {
        content.description.push_back(std::move(description));
    }

    content.traits = ClassTraits::lines(className);
    return content;
}

Content characterClassContent(
    const CharacterInspectTable &inspectTable, const ClassSkillTable &classTable, const std::string &className)
{
    const std::string first = lineFirstClass(classTable, className);
    Content content = classContent(inspectTable, first);
    content.name = Engine::localize(displayClassName(className), "class");

    if (first != className)
    {
        if (std::string description = localizedDescription(inspectTable, className); !description.empty())
        {
            content.description.push_back(std::move(description));
        }
    }

    return content;
}

void drawTitle(ClassInfoCanvas &canvas, const Content &content, float x, float y, float nameWidth)
{
    canvas.texture(content.iconTexture, {x, y + 4, 40, 40}, 0xffffffffu);
    canvas.text({x + 52, y, nameWidth, 48}, content.name, ClassInfoFont::Title, 32, TitleText, -1);
}

float drawText(ClassInfoCanvas &canvas, const Content &content, float x, float y, float width, bool draw)
{
    float height = 0;

    for (const std::string &paragraph : content.description)
    {
        height += height > 0 ? ParagraphGap : 0;
        const float paragraphHeight = canvas.paragraphHeight(paragraph, ClassInfoFont::Text, DescriptionSize, width);

        if (draw)
        {
            canvas.paragraph({x, y + height, width, paragraphHeight}, paragraph, ClassInfoFont::Text, DescriptionSize,
                DescriptionText, false);
        }

        height += paragraphHeight;
    }

    if (content.traits.empty())
    {
        return height;
    }

    height += height > 0 ? TraitsGap : 0;

    if (draw)
    {
        canvas.text({x, y + height, width, 18}, Engine::Utf8::upper(Engine::tr("Traits")), ClassInfoFont::Text, 12,
            CaptionText, -1);
    }

    height += 20;
    return height + drawTraits(canvas, content.traits, x, y + height, width, TraitSize, draw);
}

float drawTraits(ClassInfoCanvas &canvas, const std::vector<ClassTraitLine> &traits, float x, float y, float width,
    float size, bool draw)
{
    return drawMarkedLines(canvas, markedLines(traits), x, y, width, size, draw);
}

std::vector<MarkedLine> markedLines(const std::vector<ClassTraitLine> &traits)
{
    std::vector<MarkedLine> lines;

    for (const ClassTraitLine &trait : traits)
    {
        switch (trait.kind)
        {
        case ClassTraitKind::Bonus:
            lines.push_back({StarGlyph, LineTone::Bonus, trait.text});
            break;
        case ClassTraitKind::Malus:
            lines.push_back({DownGlyph, LineTone::Malus, trait.text});
            break;
        case ClassTraitKind::Rule:
            lines.push_back({SparkGlyph, LineTone::Info, trait.text});
            break;
        }
    }

    return lines;
}

std::vector<MarkedLine> markedLines(const std::vector<RaceCardLine> &raceLines)
{
    // NewGameScreen::drawCreationRaceCard's marks; even attributes and the ruleset's notes read as information.
    std::vector<MarkedLine> lines;

    for (const RaceCardLine &line : raceLines)
    {
        switch (line.kind)
        {
        case RaceCardLine::Kind::Even:
            lines.push_back({{}, LineTone::Info, line.text});
            break;
        case RaceCardLine::Kind::Strong:
            lines.push_back({UpGlyph, LineTone::Bonus, line.text});
            break;
        case RaceCardLine::Kind::Weak:
            lines.push_back({DownGlyph, LineTone::Malus, line.text});
            break;
        case RaceCardLine::Kind::Skill:
            lines.push_back({StarGlyph, LineTone::Bonus, line.text});
            break;
        case RaceCardLine::Kind::Note:
            lines.push_back({SparkGlyph, LineTone::Info, line.text});
            break;
        }
    }

    return lines;
}

float drawMarkedLines(ClassInfoCanvas &canvas, const std::vector<MarkedLine> &lines, float x, float y, float width,
    float size, bool draw)
{
    // The mark, its indent and the padding grow with the text (13, 22 and 5 at 16).
    const float padding = std::round(size * 5 / 16);
    const float indent = std::round(size * 22 / 16);
    const float mark = std::round(size * 13 / 16);
    float height = 0;

    for (const MarkedLine &line : lines)
    {
        const float lineHeight = canvas.paragraphHeight(line.text, ClassInfoFont::Text, size, width - indent);

        if (draw)
        {
            const float top = y + height + padding;
            canvas.fill({x, y + height, width, 1}, TraitRule);

            const uint32_t colour = toneColour(line.tone);

            if (line.glyph.empty())
            {
                canvas.text({x, top, mark + 4, size * 1.2f}, "=", ClassInfoFont::Text, size, colour, 0);
            }
            else
            {
                canvas.texture(line.glyph, {x + 2, top + size * 3 / 16, mark, mark}, colour);
            }

            canvas.paragraph({x + indent, top, width - indent, lineHeight}, line.text, ClassInfoFont::Text, size,
                colour, false);
        }

        height += lineHeight + 2 * padding;
    }

    return height;
}

float drawGroupedLines(ClassInfoCanvas &canvas, const std::vector<MarkedLine> &lines, float x, float y, float width,
    float size, bool draw)
{
    // The caption, its row and the gap between groups grow with the text (13, 26 and 12 at 20).
    const float captionSize = std::round(size * 13 / 20);
    const float captionHeight = std::round(size * 26 / 20);
    const float groupGap = std::round(size * 12 / 20);
    float height = 0;

    for (const LineTone tone : {LineTone::Bonus, LineTone::Info, LineTone::Malus})
    {
        std::vector<MarkedLine> group;
        std::copy_if(lines.begin(), lines.end(), std::back_inserter(group),
            [tone](const MarkedLine &line) { return line.tone == tone; });

        if (group.empty())
        {
            continue;
        }

        height += height > 0 ? groupGap : 0;

        if (draw)
        {
            canvas.text({x, y + height, width, captionHeight}, Engine::Utf8::upper(toneCaption(tone)),
                ClassInfoFont::Text, captionSize, toneColour(tone), -1);
        }

        height += captionHeight;
        height += drawMarkedLines(canvas, group, x, y + height, width, size, draw);
    }

    return height;
}

float drawLineTable(ClassInfoCanvas &canvas, const ClassSkillTable &classTable, const LineTable &line, float x,
    float y, float width, bool draw)
{
    std::vector<std::string> classes;

    for (const std::vector<std::string> &step : creationClassLine(classTable, line.lineClass))
    {
        classes.insert(classes.end(), step.begin(), step.end());
    }

    constexpr float SkillColumn = 190;
    constexpr float MarkColumn = 26;
    constexpr float RowHeight = 25;
    constexpr float GroupHeight = 24;
    const float classColumn = (width - SkillColumn - MarkColumn) / float(std::max<size_t>(1, classes.size()));
    const auto columnX = [&](size_t index)
    {
        return x + SkillColumn + MarkColumn + float(index) * classColumn;
    };

    // The class names stand on the table's top rule: a name that wraps in its column grows upward, and the header
    // grows with the longest one, so every name ends on the same line. A word longer than its column is set smaller.
    std::vector<std::string> names;
    std::vector<float> nameSizes;
    std::vector<float> nameHeights;
    float headerHeight = 30;

    for (const std::string &className : classes)
    {
        names.push_back(Engine::localize(displayClassName(className), "class"));
        float size = 13;
        std::istringstream words(names.back());
        std::string word;

        while (words >> word)
        {
            const float wordWidth = canvas.textWidth(word, ClassInfoFont::Text, size);

            if (wordWidth > classColumn - 4 && wordWidth > 0)
            {
                size = std::max(13 * MinimumFit, size * (classColumn - 4) / wordWidth);
            }
        }

        nameSizes.push_back(size);
        nameHeights.push_back(canvas.paragraphHeight(names.back(), ClassInfoFont::Text, size, classColumn));
        headerHeight = std::max(headerHeight, nameHeights.back() + 8);
    }

    // The rows: each group the line learns a skill of, its skills with the rank each class reaches.
    struct Row
    {
        std::string skill;
        std::vector<SkillMastery> caps;
        SkillMastery start = SkillMastery::None;
        StartingSkillAvailability availability = StartingSkillAvailability::None;
    };

    struct Group
    {
        std::string title;
        std::vector<Row> rows;
    };

    std::vector<Group> groups;
    float height = headerHeight;

    for (const CreationSkillGroup &group : creationSkillGroups())
    {
        Group shown{group.title, {}};

        for (const std::string &skill : group.skills)
        {
            Row row{skill, {}, classTable.getEffectiveCap(line.lineClass, line.raceId, skill),
                StartingSkillAvailability::None};
            SkillMastery best = SkillMastery::None;

            for (const std::string &className : classes)
            {
                row.caps.push_back(classTable.getEffectiveCap(className, line.raceId, skill));
                best = std::max(best, row.caps.back());
            }

            if (best == SkillMastery::None)
            {
                continue;
            }

            if (!line.startingClass.empty())
            {
                row.availability =
                    classTable.getEffectiveStartingSkillAvailability(line.startingClass, line.raceId, skill);
            }

            shown.rows.push_back(std::move(row));
        }

        if (!shown.rows.empty())
        {
            height += GroupHeight + RowHeight * float(shown.rows.size());
            groups.push_back(std::move(shown));
        }
    }

    if (!draw)
    {
        return height;
    }

    const auto current = std::find(classes.begin(), classes.end(), line.currentClass);

    if (current != classes.end())
    {
        canvas.fill({columnX(size_t(current - classes.begin())), y, classColumn, height}, CurrentColumn);
    }

    for (size_t index = 0; index < classes.size(); ++index)
    {
        const bool isCurrent = classes[index] == line.currentClass;
        canvas.paragraph({columnX(index), y + headerHeight - nameHeights[index] - 5, classColumn, nameHeights[index]},
            names[index], ClassInfoFont::Text, nameSizes[index], isCurrent ? CurrentClassText : ClassNameText, true);
    }

    float rowY = y + headerHeight;
    canvas.fill({x, rowY - 1, width, 1}, HeaderRule);

    for (const Group &group : groups)
    {
        canvas.text({x, rowY + 6, width, 18}, Engine::Utf8::upper(Engine::tr(group.title)), ClassInfoFont::Text, 12,
            CaptionText, -1);
        rowY += GroupHeight;
        canvas.fill({x, rowY - 1, width, 1}, GroupRule);

        for (const Row &row : group.rows)
        {
            for (size_t index = 0; index < classes.size(); ++index)
            {
                const SkillMastery cap = row.caps[index];
                const ClassInfoRect cell{columnX(index), rowY, classColumn, RowHeight};

                if (index > 0 && cap > row.start)
                {
                    canvas.fill(cell, RaisedCell);
                }

                canvas.text(cell, cap == SkillMastery::None ? std::string("·") : masteryLetter(cap),
                    ClassInfoFont::Text, 16, cap == SkillMastery::None ? NeverText : masteryColour(cap), 0);
            }

            canvas.text({x + 4, rowY, SkillColumn, RowHeight}, Engine::localize(displaySkillName(row.skill)),
                ClassInfoFont::Row, 17, SkillText, -1);

            if (row.availability == StartingSkillAvailability::HasByDefault)
            {
                canvas.texture(DiamondGlyph, {x + SkillColumn + 6, rowY + 7, 11, 11}, MarkerGold);
            }
            else if (row.availability == StartingSkillAvailability::CanLearn)
            {
                canvas.texture(RingGlyph, {x + SkillColumn + 6, rowY + 7, 11, 11}, MarkerGold);
            }

            rowY += RowHeight;
            canvas.fill({x, rowY - 1, width, 1}, RowRule);
        }
    }

    return height;
}
}
}
