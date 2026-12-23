#include "game/ui/GameplaySoloTalentsPage.h"

#include "engine/Localization.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/party/Party.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/SoloTalents.h"
#include "game/ui/GameplayObsidianPainter.h"

#include <algorithm>
#include <array>
#include <optional>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
using GameplayObsidianColors::abgr;

// The page fills the window (user, 2026-11-14: the Skills page's frame was too small to read): a 800 x 450 canvas
// scaled to fit and centred, over a dark backdrop. Layout A of the talent tree v2 mockups
// (level_generation/ui/solo_talents_v2_20261114/): the points header, the keystone strip, the three trees, the Any-tree
// line, and the detail card at the right. Lone Discipline (innate) is not shown (user, 2026-11-14). Only learned
// talents wear a rim; a talent not yet learned shows none, and a locked one is greyed. Since the archetypes
// (2026-11-18, docs/solo_action/ARCHETYPES_BUILD.md) a path has nine talents, and the first rank in a path closes the
// others. With the fourth path, Command (docs/hotn/CLASSES.md "The Talents page, for every path", 2026-12-10), the
// page shows one path at a time: before the first rank tabs across the top of the path column (Arms, Archery, Arcana,
// and Command for a hero who can take it) for free browsing, opening on the path that suits the class; after it only
// the chosen path, no tabs. The path's nine talents at the left in rows tall enough for a line of their effect, the
// Any tree at the right, the keystones above, the detail card at the far right.
constexpr float CanvasWidth = 800;
constexpr float CanvasHeight = 450;
constexpr float PathLeft = 24;
constexpr float PathWidth = 318;
constexpr float AnyLeft = 362;
constexpr float AnyWidth = 214;
constexpr float KeystoneTop = 80;
constexpr float KeystoneLeft = 150;
constexpr float KeystoneWidth = 200;
// The tabs (before the lock) or the path's header (after it), and the Any tree's header beside them.
constexpr float TabTop = 124;
constexpr float TabHeight = 24;
constexpr float TabGap = 4;
constexpr float RowTop = 158;
constexpr float RowHeight = 31;
// The keystones' rows keep the larger size the talents' had.
constexpr float KeystoneRowHeight = 36;
constexpr float KeystoneIconSize = 30;
constexpr float IconSize = 24;
constexpr float CardLeft = 594;
constexpr float CardTop = 78;
constexpr float CardWidth = 184;
constexpr float CardBottom = 432;
constexpr float BackX = 640;
constexpr float BackY = 18;
constexpr float BackWidth = 138;
constexpr float BackHeight = 28;
// The Skills page's Talents switch: the bottom-right panel's slot above the Workbench button (CharacterAlchemyButton),
// where the inventory page has Sort.
constexpr float SwitchAboveWorkbench = 34;

constexpr uint32_t Ivory = abgr(0xefe0bc);
constexpr uint32_t Gold = abgr(0xf2d27a);
constexpr uint32_t Grey = abgr(0x7c807a);
constexpr uint32_t Body = abgr(0xc8c7a7);
constexpr uint32_t Refusal = abgr(0xe49a8c);
constexpr uint32_t Rule = abgr(0x907d9a, 0xab);
constexpr uint32_t HoverFill = abgr(0xe3c185, 0x22);
constexpr uint32_t IconBack = abgr(0x151b1c);
constexpr uint32_t PipOff = abgr(0x3a3428);
// Ranks drawn as pips; a talent with more ranks shows one bar.
constexpr int MaxRankPips = 10;
constexpr uint32_t Backdrop = abgr(0x0b0e10, 0xf4);
constexpr uint32_t CardFill = abgr(0x000000, 0x50);

const std::array<TalentTree, 4> Trees = {TalentTree::Arms, TalentTree::Archery, TalentTree::Arcana,
    TalentTree::Command};

std::string treeName(TalentTree tree)
{
    return talentTreeName(tree);
}

// The paths the page offers the character as tabs: the table's (all four trees when it has none) that it may take.
std::vector<TalentTree> offeredPaths(const SoloTalentTable &table, const Character &member)
{
    std::vector<TalentTree> paths;
    for (const TalentTree tree : Trees)
    {
        if ((table.paths().empty() || table.isPath(tree)) && talentPathOffered(table, member, tree))
        {
            paths.push_back(tree);
        }
    }
    return paths;
}

// The path the page shows: the chosen one after the lock; before it the tab picked, else the one that suits the class.
TalentTree shownPath(const SoloTalentTable &table, const Character &member,
    const GameplayUiController::CharacterScreenState &screen)
{
    if (const std::optional<TalentTree> path = talentPath(table, member))
    {
        return *path;
    }
    const std::vector<TalentTree> offered = offeredPaths(table, member);
    if (screen.talentTab
        && std::find(offered.begin(), offered.end(), TalentTree(*screen.talentTab)) != offered.end())
    {
        return TalentTree(*screen.talentTab);
    }
    return suggestedTalentPath(table, member);
}

// The tabs before the lock (none after it): each path's box in page units.
struct PathTab
{
    TalentTree tree = TalentTree::Arms;
    GameplayObsidianRect box;
};

std::vector<PathTab> layoutTabs(const SoloTalentTable &table, const Character &member)
{
    std::vector<PathTab> tabs;
    if (talentPath(table, member))
    {
        return tabs;
    }
    const std::vector<TalentTree> offered = offeredPaths(table, member);
    const float width = offered.empty() ? 0.0f : (PathWidth - TabGap * float(offered.size() - 1)) / float(offered.size());
    for (size_t index = 0; index < offered.size(); ++index)
    {
        tabs.push_back({offered[index], {PathLeft + float(index) * (width + TabGap), TabTop, width, TabHeight}});
    }
    return tabs;
}

// What a hover index names: the table's talents first, then its keystones.
enum class EntryKind : uint8_t
{
    None,
    Talent,
    Keystone,
};

struct Entry
{
    EntryKind kind = EntryKind::None;
    const TalentDefinition *pDefinition = nullptr;
};

Entry entryAt(const SoloTalentTable &table, size_t index)
{
    if (index < table.talents().size())
    {
        return {EntryKind::Talent, &table.talents()[index]};
    }
    index -= table.talents().size();
    if (index < table.keystones().size())
    {
        return {EntryKind::Keystone, &table.keystones()[index]};
    }
    return {};
}

// A row on the page: its hover index (see entryAt), its top-left corner and its size in page units.
struct TalentRow
{
    size_t index = 0;
    float x = 0;
    float y = 0;
    float height = RowHeight;
    float width = PathWidth;
};

// The shown path's talents at the left, the Any tree's at the right, the keystones' strip above.
std::vector<TalentRow> layoutRows(const Character &member, const GameplayUiController::CharacterScreenState &screen)
{
    std::vector<TalentRow> rows;
    const SoloTalentTable &table = soloTalentTable();
    const std::vector<TalentDefinition> &talents = table.talents();
    const TalentTree path = shownPath(table, member, screen);
    float pathY = RowTop;
    float anyY = RowTop;
    for (size_t index = 0; index < talents.size(); ++index)
    {
        if (talents[index].tree == path)
        {
            rows.push_back({index, PathLeft + 3, pathY, RowHeight, PathWidth - 3});
            pathY += RowHeight;
        }
        else if (talents[index].tree == TalentTree::Any)
        {
            rows.push_back({index, AnyLeft + 3, anyY, RowHeight, AnyWidth - 3});
            anyY += RowHeight;
        }
    }
    for (size_t keystone = 0; keystone < table.keystones().size(); ++keystone)
    {
        rows.push_back({talents.size() + keystone, KeystoneLeft + float(keystone) * KeystoneWidth, KeystoneTop,
            KeystoneRowHeight, KeystoneWidth - 8});
    }
    return rows;
}

// The canvas in the window: scaled to fit, centred.
GameplayResolvedHudLayoutElement canvasRect(int width, int height)
{
    const float scale = std::max(0.01f, std::min(float(width) / CanvasWidth, float(height) / CanvasHeight));
    return {(float(width) - CanvasWidth * scale) / 2, (float(height) - CanvasHeight * scale) / 2,
        CanvasWidth * scale, CanvasHeight * scale, scale};
}

// The Skills page's Talents switch, above the Workbench button (window pixels).
std::optional<GameplayResolvedHudLayoutElement> switchRect(const GameplayScreenRuntime &context, int width, int height)
{
    std::optional<GameplayResolvedHudLayoutElement> button =
        const_cast<GameplayScreenRuntime &>(context).resolveHudLayoutElement("CharacterAlchemyButton", width, height,
            0, 0);
    if (button)
    {
        button->y -= SwitchAboveWorkbench * button->scale;
    }
    return button;
}

bool inside(const GameplayResolvedHudLayoutElement &box, float x, float y)
{
    return x >= box.x && x <= box.x + box.width && y >= box.y && y <= box.y + box.height;
}

// Wrapped lines from y down; returns the y below them.
float paragraph(const GameplayObsidianPainter &painter, const std::string &font, float height, uint32_t colour,
    const std::string &value, float x, float y, float width, float lineHeight)
{
    for (const std::string &line : painter.wrapped(font, height, value, width))
    {
        painter.text(font, height, colour, line, x, y);
        y += lineHeight;
    }
    return y;
}

Character *shownCharacter(GameplayScreenRuntime &context)
{
    return const_cast<Character *>(context.selectedCharacterScreenCharacter());
}

void drawIcon(GameplayScreenRuntime &context, const GameplayObsidianPainter &painter, const TalentDefinition &talent,
    const GameplayObsidianRect &box, bool dim)
{
    painter.fill(box, IconBack);
    if (talent.iconSpell != 0)
    {
        painter.spellIcon(talent.iconSpell, box, dim);
    }
    else if (const std::optional<GameplayHudTextureHandle> texture =
                 context.gameplayUiRuntime().ensureItemIconTextureLoaded(talent.iconItem);
             texture && texture->width > 0 && texture->height > 0)
    {
        const float fit = std::min(box.width / texture->width, box.height / texture->height);
        context.gameplayUiRuntime().submitHudTexturedQuad(texture->textureHandle,
            box.x + (box.width - texture->width * fit) / 2, box.y + (box.height - texture->height * fit) / 2,
            texture->width * fit, texture->height * fit);
        if (dim)
        {
            painter.fill(box, abgr(0x000000, 0x90));
        }
    }
}

// Puts an active talent on the first free key of the bar's main row, unless it is there already.
bool putOnBar(Character &member, size_t talentIndex)
{
    for (const ActionBarSlot &slot : member.actionBar)
    {
        if (slot.kind == ActionBarSlotKind::Talent && slot.id == talentIndex)
        {
            return false;
        }
    }
    for (size_t slot = 0; slot < ActionBarSlotCount / 2; ++slot)
    {
        if (member.actionBar[slot].kind == ActionBarSlotKind::Empty)
        {
            member.actionBar[slot] = {ActionBarSlotKind::Talent, uint32_t(talentIndex), {}};
            return true;
        }
    }
    return false;
}
}

bool GameplaySoloTalentsPage::switchShown(const GameplayScreenRuntime &context)
{
    const GameplayUiController::CharacterScreenState &screen = context.characterScreenReadOnly();
    return context.soloTalents() && screen.open && screen.page == GameplayUiController::CharacterPage::Skills
        && screen.source == GameplayUiController::CharacterScreenSource::Party && !soloTalentTable().talents().empty();
}

bool GameplaySoloTalentsPage::pageShown(const GameplayScreenRuntime &context)
{
    return switchShown(context) && context.characterScreenReadOnly().talentsView;
}

void GameplaySoloTalentsPage::render(GameplayScreenRuntime &context, int width, int height)
{
    if (!switchShown(context))
    {
        return;
    }
    const Character *pMember = context.selectedCharacterScreenCharacter();
    if (pMember == nullptr)
    {
        return;
    }
    const GameplayUiController::CharacterScreenState &screen = context.characterScreenReadOnly();
    const GameplayInputFrame *pInput = context.currentGameplayInputFrame();
    const float pointerX = pInput != nullptr ? pInput->pointerX : -1.0f;
    const float pointerY = pInput != nullptr ? pInput->pointerY : -1.0f;

    if (!screen.talentsView)
    {
        // The switch to the talents, in the bottom-right panel above the Workbench button.
        if (const std::optional<GameplayResolvedHudLayoutElement> button = switchRect(context, width, height))
        {
            const GameplayObsidianPainter painter(context, *button);
            const bool hovered = inside(*button, pointerX, pointerY);
            const GameplayObsidianRect box = painter.rect(0, 0, button->width / button->scale,
                button->height / button->scale);
            painter.texture(hovered ? "obsidian_button_tab_hover" : "obsidian_button_tab_normal", box);
            painter.text("Fondamento", 13, abgr(0xe8d1a4), Engine::tr("Talents"), box.width / button->scale / 2,
                5.5f, 1);
        }
        return;
    }

    const GameplayResolvedHudLayoutElement canvas = canvasRect(width, height);
    const GameplayObsidianPainter backdrop(context, {0, 0, float(width), float(height), 1.0f});
    backdrop.fill(backdrop.rect(0, 0, float(width), float(height)), Backdrop);
    const GameplayObsidianPainter painter(context, canvas);
    painter.texture("obsidian_skills_surface", painter.rect(0, 0, CanvasWidth, CanvasHeight));
    painter.frame(painter.rect(0, 0, CanvasWidth, CanvasHeight), Rule);

    const SoloTalentTable &table = soloTalentTable();
    painter.text("Fondamento", 26, Gold, Engine::tr("Talents"), 28, 12);
    const int available = talentPointsAvailable(table, *pMember);
    painter.text("Lucida", 12, available > 0 ? Gold : Body,
        Engine::tr("{name}: {available} of {total} points to spend · the next at level {level}",
            {{"name", pMember->displayName()}, {"available", int64_t(available)},
                {"total", int64_t(talentPointsTotal(table, *pMember))},
                {"level", int64_t(nextTalentPointLevel(table, *pMember))}}),
        30, 46);
    const bool backHovered = painter.rect(BackX, BackY, BackWidth, BackHeight).contains(pointerX, pointerY);
    painter.button(painter.rect(BackX, BackY, BackWidth, BackHeight), Engine::tr("Back to Skills"), false, true,
        backHovered, false);
    painter.text("Lucida", 9, Grey, Engine::tr("or Esc"), BackX + BackWidth / 2, BackY + BackHeight + 3, 1);
    painter.fill(painter.rect(24, 68, CardLeft - 40, 0.8f), Rule);

    const int slots = keystoneSlots(table, *pMember);
    painter.text("Fondamento", 17, Gold, Engine::tr("Keystones"), PathLeft + 2, KeystoneTop + 1);
    painter.text("Lucida", 10, Grey, Engine::tr("{bound} of {slots} bound",
        {{"bound", int64_t(keystonesBound(table, *pMember))}, {"slots", int64_t(slots)}}), PathLeft + 2,
        KeystoneTop + 22);
    painter.fill(painter.rect(24, TabTop - 6, CardLeft - 40, 0.8f), Rule);

    // One path a character: before the first rank a tab for each path it may take, after it the chosen path alone.
    const std::optional<TalentTree> path = talentPath(table, *pMember);
    const TalentTree shown = shownPath(table, *pMember, screen);
    if (path)
    {
        const std::string name = treeName(*path);
        painter.text("Fondamento", 17, Gold, name, PathLeft + 2, TabTop + 1);
        painter.text("Lucida", 9, Ivory, Engine::tr("your path"), PathLeft + 2 + painter.width("Fondamento", 17, name) + 8,
            TabTop + 8);
    }
    for (const PathTab &tab : layoutTabs(table, *pMember))
    {
        const GameplayObsidianRect box = painter.rect(tab.box.x, tab.box.y, tab.box.width, tab.box.height);
        const bool selected = tab.tree == shown;
        const bool hovered = box.contains(pointerX, pointerY);
        painter.fill(box, selected ? abgr(0x2a2416, 0xe0) : hovered ? HoverFill : abgr(0x000000, 0x40));
        painter.frame(box, selected ? Gold : Rule);
        painter.text("Fondamento", 15, selected ? Gold : hovered ? Ivory : Body,
            painter.fitted("Fondamento", 15, treeName(tab.tree), tab.box.width - 8), tab.box.x + tab.box.width / 2,
            tab.box.y + 3, 1);
    }
    painter.text("Fondamento", 17, Gold, treeName(TalentTree::Any), AnyLeft + 2, TabTop + 1);
    painter.fill(painter.rect(AnyLeft - 10, TabTop, 0.8f, CanvasHeight - TabTop - 14), Rule);

    for (const TalentRow &row : layoutRows(*pMember, screen))
    {
        const Entry entry = entryAt(table, row.index);
        const bool hovered = screen.talentHover && *screen.talentHover == row.index;
        if (hovered)
        {
            painter.fill(painter.rect(row.x - 3, row.y - 2, row.width, row.height - 2), HoverFill);
        }
        const float iconSize = entry.kind == EntryKind::Keystone ? KeystoneIconSize : IconSize;
        const GameplayObsidianRect icon = painter.rect(row.x, row.y, iconSize, iconSize);
        const TalentDefinition &talent = *entry.pDefinition;
        const float textX = row.x + iconSize + 8;
        const float textWidth = row.width - iconSize - 12;
        if (entry.kind == EntryKind::Keystone)
        {
            const bool bound = hasKeystone(*pMember, talent.id);
            const bool open = keystoneBindRefusal(table, *pMember, talent).empty();
            drawIcon(context, painter, talent, icon, !bound && !open);
            if (bound)
            {
                painter.frame(icon, Gold);
                painter.frame(painter.rect(row.x - 2, row.y - 2, iconSize + 4, iconSize + 4), Gold);
            }
            painter.text("Fondamento", 15, bound ? Ivory : open ? Body : Grey,
                painter.fitted("Fondamento", 15, Engine::tr(talent.name), textWidth), textX, row.y);
            painter.text("Lucida", 10, bound ? Gold : open ? Body : Grey,
                bound ? Engine::tr("bound") : open ? Engine::tr("click to bind") : Engine::tr("no open slot"),
                textX, row.y + 19);
            continue;
        }
        const int rank = talentRank(*pMember, talent.id);
        const bool learnable = talentLearnRefusal(table, *pMember, talent).empty();
        const bool locked = !learnable && rank == 0;
        drawIcon(context, painter, talent, icon, locked);
        // Learned: a gold rim (a double one on actives). Not learned: none.
        if (rank > 0)
        {
            painter.frame(icon, Gold);
            if (talent.kind == TalentKind::Active)
            {
                painter.frame(painter.rect(row.x - 2, row.y - 2, IconSize + 4, IconSize + 4), Gold);
            }
        }
        // The name, its pips and rank on the first line; under them the effect at its rank (the next rank's before
        // the first), fitted to the row (the card reads it whole).
        const std::string rankText = std::to_string(rank)
            + (talent.unlimitedRanks ? std::string() : "/" + std::to_string(talent.maxRank));
        const float rankX = row.x + row.width - 6;
        const float rankWidth = painter.width("Lucida", 10, rankText) + 4;
        // Up to ten ranks a pip each, left of the rank; more (Spell Suppression's 41) one bar as wide as ten pips.
        constexpr float PipStep = 7;
        constexpr float PipWidth = 5;
        constexpr float PipHeight = 3.5f;
        constexpr float PipTop = 6;
        float pipsWidth = 0;
        if (!talent.unlimitedRanks)
        {
            pipsWidth = talent.maxRank <= MaxRankPips ? float(talent.maxRank) * PipStep : MaxRankPips * PipStep;
            const float pipsX = rankX - rankWidth - pipsWidth;
            if (talent.maxRank <= MaxRankPips)
            {
                for (int pip = 0; pip < talent.maxRank; ++pip)
                {
                    painter.fill(painter.rect(pipsX + float(pip) * PipStep, row.y + PipTop, PipWidth, PipHeight),
                        pip < rank ? Gold : PipOff);
                }
            }
            else
            {
                constexpr float BarWidth = MaxRankPips * PipStep - 2;
                painter.fill(painter.rect(pipsX, row.y + PipTop, BarWidth, PipHeight), PipOff);
                if (rank > 0)
                {
                    painter.fill(painter.rect(pipsX, row.y + PipTop, BarWidth * float(rank) / float(talent.maxRank),
                        PipHeight), Gold);
                }
            }
        }
        painter.text("Fondamento", 13, locked ? Grey : rank > 0 ? Ivory : Body,
            painter.fitted("Fondamento", 13, Engine::tr(talent.name), textWidth - rankWidth - pipsWidth - 4), textX,
            row.y - 2);
        painter.text("Lucida", 10, rank > 0 ? Gold : Grey, rankText, rankX, row.y, 2);
        painter.text("Lucida", 9.5f, locked ? Grey : Body,
            painter.fitted("Lucida", 9.5f, talentEffectText(talent, std::max(rank, 1)), textWidth), textX,
            row.y + 14);
    }

    // The detail card at the right.
    painter.fill(painter.rect(CardLeft - 6, CardTop - 6, CardWidth + 12, CardBottom - CardTop + 12), CardFill);
    painter.frame(painter.rect(CardLeft - 6, CardTop - 6, CardWidth + 12, CardBottom - CardTop + 12), Rule);
    const std::optional<size_t> hover = screen.talentHover;
    const Entry entry = hover ? entryAt(table, *hover) : Entry{};
    constexpr float Line = 17;
    if (hover && entry.kind == EntryKind::Talent && entry.pDefinition != nullptr)
    {
        const TalentDefinition &talent = *entry.pDefinition;
        const int rank = talentRank(*pMember, talent.id);
        float y = paragraph(painter, "Fondamento", 18, Ivory, Engine::tr(talent.name), CardLeft, CardTop, CardWidth,
            22);
        const std::string kind = talent.kind == TalentKind::Active
            ? Engine::tr("Active · cooldown {seconds} s",
                  {{"seconds", int64_t(std::lround(talentCooldownSeconds(talent, std::max(rank, 1))))}})
            : Engine::tr("Passive");
        y = paragraph(painter, "Lucida", 11, Gold, treeName(talent.tree) + " · " + kind, CardLeft, y + 2, CardWidth,
            15) + 8;
        std::vector<std::pair<uint32_t, std::string>> blocks;
        if (rank > 0)
        {
            blocks.emplace_back(Body, Engine::tr("Now (rank {rank}): {effect}",
                {{"rank", int64_t(rank)}, {"effect", talentEffectText(talent, rank)}}));
        }
        // A text that already tells every rank (Multishot) is not told twice.
        if (rank < talent.maxRank
            && (rank == 0 || talentEffectText(talent, rank + 1) != talentEffectText(talent, rank)))
        {
            blocks.emplace_back(Ivory, Engine::tr("Next (rank {rank}): {effect}",
                {{"rank", int64_t(rank + 1)}, {"effect", talentEffectText(talent, rank + 1)}}));
        }
        // Only what a click does now: a refused one learns nothing, but a learned active still goes on the bar.
        const std::string refusal = talentLearnRefusal(table, *pMember, talent);
        std::string hint;
        if (refusal.empty())
        {
            hint = talent.kind == TalentKind::Active
                ? Engine::tr("Click: learn a rank. Right click: put on the action bar.")
                : Engine::tr("Click: learn a rank.");
        }
        else
        {
            blocks.emplace_back(Refusal, refusal);
            if (talent.kind == TalentKind::Active && rank > 0)
            {
                hint = Engine::tr("Right click: put on the action bar.");
            }
        }
        // The longest cards (Arc and Challenge in German) set their lines closer to stay above the hint.
        constexpr float Gap = 8;
        constexpr float ClosestLine = 14;
        size_t lineCount = 0;
        for (const std::pair<uint32_t, std::string> &block : blocks)
        {
            lineCount += painter.wrapped("Lucida", 12, block.second, CardWidth).size();
        }
        const float hintTop = CardBottom - 28;
        const float room = (hint.empty() ? CardBottom : hintTop) - y - Gap * float(blocks.size() - 1);
        const float line = std::clamp(room / float(std::max<size_t>(lineCount, 1)), ClosestLine, Line);
        for (const std::pair<uint32_t, std::string> &block : blocks)
        {
            y = paragraph(painter, "Lucida", 12, block.first, block.second, CardLeft, y, CardWidth, line) + Gap;
        }
        if (!hint.empty())
        {
            paragraph(painter, "Lucida", 10, Grey, hint, CardLeft, hintTop, CardWidth, 13);
        }
    }
    else if (hover && entry.kind == EntryKind::Keystone && entry.pDefinition != nullptr)
    {
        const TalentDefinition &keystone = *entry.pDefinition;
        float y = paragraph(painter, "Fondamento", 18, Ivory, Engine::tr(keystone.name), CardLeft, CardTop,
            CardWidth, 22);
        y = paragraph(painter, "Lucida", 11, Gold, Engine::tr("Keystone · costs no points · one per open slot"),
            CardLeft, y + 2, CardWidth, 15) + 8;
        y = paragraph(painter, "Lucida", 12, Body, Engine::tr(keystone.text), CardLeft, y, CardWidth, Line) + 8;
        const std::string refusal = keystoneBindRefusal(table, *pMember, keystone);
        if (!refusal.empty() && !hasKeystone(*pMember, keystone.id))
        {
            paragraph(painter, "Lucida", 12, Refusal, refusal, CardLeft, y, CardWidth, Line);
        }
        if (refusal.empty())
        {
            paragraph(painter, "Lucida", 10, Grey,
                Engine::tr("Click: bind it (until you forget your talents at a training hall)."), CardLeft,
                CardBottom - 28, CardWidth, 13);
        }
    }
    else
    {
        const uint32_t nextSlot = nextKeystoneLevel(table, *pMember);
        float y = paragraph(painter, "Fondamento", 18, Ivory, Engine::tr("Talents"), CardLeft, CardTop, CardWidth,
            22) + 4;
        y = paragraph(painter, "Lucida", 12, Body, Engine::tr("One point every {levels} levels. Forget them for free "
            "at any training hall.", {{"levels", int64_t(table.levelsPerPoint())}}), CardLeft, y, CardWidth, Line)
            + 8;
        if (!table.paths().empty())
        {
            y = paragraph(painter, "Lucida", 12, path ? Body : Gold,
                path ? Engine::tr("Your path is {path}. The others stay closed until you forget your talents.",
                           {{"path", treeName(*path)}})
                     : Engine::tr("Choose a path: browse them with the tabs; your first rank in one closes the others "
                                  "until you forget your talents. The Any tree is open to every path."),
                CardLeft, y, CardWidth, Line) + 8;
        }
        y = paragraph(painter, "Lucida", 12, Body, nextSlot > 0
                ? Engine::tr("Keystone slots: {slots} open; the next opens at level {level}.",
                      {{"slots", int64_t(slots)}, {"level", int64_t(nextSlot)}})
                : Engine::tr("Keystone slots: {slots} open.", {{"slots", int64_t(slots)}}),
            CardLeft, y, CardWidth, Line) + 8;
        // The Archery texts say bow and arrows: the Marksman's blaster counts as his bow (ClassWeapons::shootsAsBow).
        const std::string blasterText = !path || *path == TalentTree::Archery
            ? ClassWeapons::classBlasterTooltip(*pMember) : std::string();
        if (!blasterText.empty())
        {
            y = paragraph(painter, "Lucida", 12, Body, blasterText, CardLeft, y, CardWidth, Line) + 8;
        }
        paragraph(painter, "Lucida", 12, Grey, Engine::tr("Point at a talent to read it."), CardLeft, y, CardWidth,
            Line);
    }
}

bool GameplaySoloTalentsPage::coversPointer(const GameplayScreenRuntime &context, const GameplayInputFrame &)
{
    // The page fills the window.
    return pageShown(context);
}

bool GameplaySoloTalentsPage::handleInput(GameplayScreenRuntime &context, const GameplayInputFrame &input)
{
    if (!switchShown(context))
    {
        return false;
    }
    Character *pMember = shownCharacter(context);
    if (pMember == nullptr)
    {
        return false;
    }
    GameplayUiController::CharacterScreenState &screen = context.characterScreen();
    const bool anyButton = input.leftMouseButton.pressed || input.leftMouseButton.held
        || input.leftMouseButton.released || input.rightMouseButton.pressed || input.rightMouseButton.held
        || input.rightMouseButton.released;

    if (!screen.talentsView)
    {
        const std::optional<GameplayResolvedHudLayoutElement> button =
            switchRect(context, input.screenWidth, input.screenHeight);
        if (button && inside(*button, input.pointerX, input.pointerY))
        {
            if (input.leftMouseButton.pressed)
            {
                screen.talentsView = true;
                screen.talentHover.reset();
                screen.talentTab.reset();
            }
            return anyButton;
        }
        return false;
    }

    // Esc goes back to the skills (the character screen stays open while it is held: the alchemy bench's latch).
    // The same key state the character screen's own Esc check reads.
    const bool *pKeys = input.keyboardState();
    if (pKeys != nullptr && pKeys[SDL_SCANCODE_ESCAPE] && !context.interactionState().alchemyBenchEscapeLatch)
    {
        context.interactionState().alchemyBenchEscapeLatch = true;
        screen.talentsView = false;
        screen.talentHover.reset();
        return true;
    }

    const GameplayResolvedHudLayoutElement canvas = canvasRect(input.screenWidth, input.screenHeight);
    const float localX = (input.pointerX - canvas.x) / canvas.scale;
    const float localY = (input.pointerY - canvas.y) / canvas.scale;
    if (localX >= BackX && localX <= BackX + BackWidth && localY >= BackY && localY <= BackY + BackHeight)
    {
        screen.talentHover.reset();
        if (input.leftMouseButton.pressed)
        {
            screen.talentsView = false;
        }
        return true;
    }

    screen.talentHover.reset();
    const SoloTalentTable &table = soloTalentTable();
    // A tab shows its path (before the first rank).
    for (const PathTab &tab : layoutTabs(table, *pMember))
    {
        if (tab.box.contains(localX, localY))
        {
            if (input.leftMouseButton.pressed)
            {
                screen.talentTab = uint8_t(tab.tree);
            }
            return true;
        }
    }
    for (const TalentRow &row : layoutRows(*pMember, screen))
    {
        if (localX >= row.x - 3 && localX <= row.x + row.width - 3 && localY >= row.y - 2
            && localY <= row.y + row.height - 4)
        {
            screen.talentHover = row.index;
        }
    }
    const Entry entry = screen.talentHover ? entryAt(table, *screen.talentHover) : Entry{};
    if (entry.kind == EntryKind::Keystone && entry.pDefinition != nullptr && input.leftMouseButton.pressed)
    {
        const TalentDefinition &keystone = *entry.pDefinition;
        if (bindKeystone(table, *pMember, keystone.id))
        {
            context.setStatusBarEvent(Engine::tr("{name} binds {keystone}",
                {{"name", pMember->displayName()}, {"keystone", Engine::tr(keystone.name)}}));
        }
        else
        {
            context.setStatusBarEvent(keystoneBindRefusal(table, *pMember, keystone));
        }
    }
    if (entry.kind == EntryKind::Talent)
    {
        const TalentDefinition &talent = table.talents()[*screen.talentHover];
        if (input.leftMouseButton.pressed)
        {
            if (learnTalent(table, *pMember, talent.id))
            {
                if (Party *pParty = context.party())
                {
                    pParty->refreshDerivedState();
                }
                context.setStatusBarEvent(Engine::tr("{name} learns {talent} (rank {rank})",
                    {{"name", pMember->displayName()}, {"talent", Engine::tr(talent.name)},
                        {"rank", int64_t(talentRank(*pMember, talent.id))}}));
            }
            else
            {
                context.setStatusBarEvent(talentLearnRefusal(table, *pMember, talent));
            }
        }
        else if (input.rightMouseButton.pressed && talent.kind == TalentKind::Active
            && talentRank(*pMember, talent.id) > 0)
        {
            context.setStatusBarEvent(putOnBar(*pMember, *screen.talentHover)
                    ? Engine::tr("{talent} is on the action bar", {{"talent", Engine::tr(talent.name)}})
                    : Engine::tr("{talent} is already on the bar, or the bar is full",
                          {{"talent", Engine::tr(talent.name)}}));
        }
    }
    // The page fills the window: every click is its own.
    return true;
}
}
