#pragma once

#include "game/party/SkillData.h"
#include "game/rules/ClassTraits.h"
#include "game/ui/screens/PartyCreationSheet.h"

#include <cstdint>
#include <functional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class CharacterInspectTable;
class ClassSkillTable;

// The class detail panel, drawn by party creation's Choose Class and by the character screen's class view (a held right
// button on the name and class): the class's picture and name, its description, its traits (ClassTraits.h) and its
// line's skill table for a race. Laid out once, here, in the party sheet's mockup pixels (CSS pixels of 1600 x 900,
// level_generation/ui/party_creation_study_20261101); each screen draws it through a ClassInfoCanvas that maps those
// pixels and the three faces to its own renderer.

// Fondamento (titles), the recreated Lucida (text) and Arrus (row names).
enum class ClassInfoFont
{
    Title,
    Text,
    Row,
};

struct ClassInfoRect
{
    float x = 0.0f;
    float y = 0.0f;
    float width = 0.0f;
    float height = 0.0f;
};

// Sizes are CSS pixels of the mockup; colours ABGR.
class ClassInfoCanvas
{
public:
    virtual ~ClassInfoCanvas() = default;

    // One line in the box, vertically centred: set smaller (to 60 %) and then cut to fit its width. align -1 left,
    // 0 centred, 1 right.
    virtual void text(const ClassInfoRect &box, const std::string &value, ClassInfoFont font, float size,
        uint32_t colour, int align) = 0;
    virtual float textWidth(const std::string &value, ClassInfoFont font, float size) = 0;
    // Text wrapped to the box's width from its top (lines keep their breaks), left or centred.
    virtual void paragraph(const ClassInfoRect &box, const std::string &value, ClassInfoFont font, float size,
        uint32_t colour, bool centred) = 0;
    virtual float paragraphHeight(const std::string &value, ClassInfoFont font, float size, float width) = 0;
    virtual void fill(const ClassInfoRect &box, uint32_t colour) = 0;
    virtual void texture(const std::string &name, const ClassInfoRect &box, uint32_t tint) = 0;
};

namespace ClassInfoPanel
{
// What the panel shows of a class, in the interface language.
struct Content
{
    std::string iconTexture;
    std::string name;
    // Paragraphs.
    std::vector<std::string> description;
    std::vector<ClassTraitLine> traits;
};

// A class as Choose Class shows it: its own picture, name, description and traits.
Content classContent(const CharacterInspectTable &inspectTable, const std::string &className);
// A character's class as the class view shows it: the line's picture, the class's name, the line's description followed
// by the class's own when it is a promotion, and the line's traits.
Content characterClassContent(
    const CharacterInspectTable &inspectTable, const ClassSkillTable &classTable, const std::string &className);
// The first class of the class's line (a Chieftain's Barbarian), the class itself when it is one or has no line.
std::string lineFirstClass(const ClassSkillTable &classTable, const std::string &className);

// The picture and the name on a row 48 high from (x, y), the name at most nameWidth wide.
void drawTitle(ClassInfoCanvas &canvas, const Content &content, float x, float y, float nameWidth);
// The description and, when there are any, the traits under it, from y; returns their height. With draw false only
// measures. The traits read as the race card's lines: a rule between thin rules, a bonus green beside a star, a malus
// red beside a down arrow.
float drawText(ClassInfoCanvas &canvas, const Content &content, float x, float y, float width, bool draw = true);
// The traits alone, from y, at the size given (drawText's are 16); returns their height. With draw false only measures.
float drawTraits(ClassInfoCanvas &canvas, const std::vector<ClassTraitLine> &traits, float x, float y, float width,
    float size, bool draw = true);

// What a line tells: a bonus (green), information (blue) or a malus (red).
enum class LineTone
{
    Bonus,
    Info,
    Malus,
};

// A line under a thin rule, its mark (a glyph texture, or an "=" sign when empty) and text in its tone's colour.
struct MarkedLine
{
    std::string glyph;
    LineTone tone = LineTone::Info;
    std::string text;
};

// The class traits' marks, and the race card's (as party creation draws them).
std::vector<MarkedLine> markedLines(const std::vector<ClassTraitLine> &traits);
std::vector<MarkedLine> markedLines(const std::vector<RaceCardLine> &raceLines);
// The lines from y at the size given; returns their height. With draw false only measures.
float drawMarkedLines(ClassInfoCanvas &canvas, const std::vector<MarkedLine> &lines, float x, float y, float width,
    float size, bool draw = true);
// The lines in three groups, bonuses, information and maluses, each under a caption in its colour and in the lines'
// own order; a group without lines is left out. Returns their height; with draw false only measures.
float drawGroupedLines(ClassInfoCanvas &canvas, const std::vector<MarkedLine> &lines, float x, float y, float width,
    float size, bool draw = true);

struct LineTable
{
    // The line's skill table starts with this class and its promotions (creationClassLine).
    std::string lineClass;
    uint32_t raceId = 0;
    // Marks the skills a new character of this class starts with or may choose (party creation); empty for none.
    std::string startingClass;
    // The column that stands out (the character's own step); empty for none.
    std::string currentClass;
    // The mastery a class of the line reaches in a skill, by the game's rules.
    std::function<SkillMastery(const std::string &className, const std::string &skill)> reach;
};

// The line's skill table: a row for each skill the line learns, a column for the class and each promotion, shaded
// where a promotion raises the rank. Returns its height; with draw false only measures.
float drawLineTable(ClassInfoCanvas &canvas, const ClassSkillTable &classTable, const LineTable &line, float x,
    float y, float width, bool draw = true);

// A mastery's letter in the tables (N, E, M, G) and its colour: grey Normal, white Expert, turquoise Master, gold
// Grandmaster.
std::string masteryLetter(SkillMastery mastery);
uint32_t masteryColour(SkillMastery mastery);
}
}
