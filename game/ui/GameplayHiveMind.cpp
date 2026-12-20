#include "game/ui/GameplayHiveMind.h"

#include "engine/Localization.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/HiveMindServices.h"
#include "game/gameplay/PartyHostileAlert.h"
#include "game/gameplay/TurnBasedCombatRuntime.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/tables/ItemTable.h"
#include "game/tables/SpellTable.h"
#include "game/ui/GameplayHudCommon.h"
#include "game/ui/GameplayObsidianPainter.h"
#include "game/ui/GameplayUiSkin.h"
#include "game/ui/MinimapClusterLayout.h"

#include <SDL3/SDL_timer.h>

#include <algorithm>
#include <cmath>
#include <optional>
#include <tuple>
#include <vector>

namespace OpenYAMM::Game::GameplayHiveMind
{
namespace
{
using Painter = GameplayObsidianPainter;
using Rect = GameplayObsidianRect;
using GameplayObsidianColors::abgr;

constexpr char TitleFont[] = "Fondamento";
constexpr char NameFont[] = "Arrus";
constexpr char SmallFont[] = "SMALLNUM";

constexpr uint32_t Ivory = GameplayObsidianColors::Ivory;
constexpr uint32_t Body = GameplayObsidianColors::Body;
constexpr uint32_t Muted = GameplayObsidianColors::Muted;
constexpr uint32_t Gold = GameplayObsidianColors::Gold;
constexpr uint32_t Good = GameplayObsidianColors::Good;
constexpr uint32_t Bad = GameplayObsidianColors::Bad;
constexpr uint32_t Brass = GameplayObsidianColors::Brass;
constexpr uint32_t Dim = abgr(0x6f6a5c);
constexpr uint32_t Ember = abgr(0xffc870);

// The page: the surface above the party bar in the 640 x 480 frame, as the Statistics page.
constexpr float SurfaceHeight = 368.0f;
constexpr float ChartCenterX = 200.0f;
constexpr float ChartCenterY = 166.0f;
constexpr float RingRadiusX = 156.0f;
constexpr float RingRadiusY = 98.0f;
constexpr float QueenRadius = 32.0f;
constexpr float MindRadius = 20.0f;
constexpr float RootY = 334.0f;
constexpr float MemberSpacing = 34.0f;
constexpr float PanelY = 34.0f;
constexpr float PanelHeight = 330.0f;
constexpr float RailX = 404.0f;
constexpr float RailWidth = 230.0f;
constexpr float RailBodyY = 118.0f;
constexpr float RowHeight = 15.0f;
constexpr float TrainY = 210.0f;
constexpr float ListX = 8.0f;
constexpr float ListWidth = 240.0f;
constexpr float DetailX = 254.0f;
constexpr float DetailWidth = 378.0f;
constexpr float ListRowHeight = 15.0f;
constexpr float ReportY = PanelY + PanelHeight - 44.0f;

// The page's buttons sit in the basebar's right panel, as the mockup has them (links.html).
constexpr Rect LinksTab = {497, 386, 56, 22};
constexpr Rect DirectivesTab = {557, 386, 68, 22};
constexpr Rect CloseButton = {531, 418, 60, 22};

enum class TargetKind : int
{
    None = 0,
    LinksTab,
    DirectivesTab,
    Close,
    Mind,
    Offer,
    Train,
    Directive,
    Report,
    Member,
};

int target(TargetKind kind, size_t index = 0)
{
    return int(kind) * 1000 + int(index);
}

TargetKind targetKind(int value)
{
    return value < 0 ? TargetKind::None : TargetKind(value / 1000);
}

size_t targetIndex(int value)
{
    return value < 0 ? 0 : size_t(value % 1000);
}

GameplayResolvedHudLayoutElement pageOf(int width, int height)
{
    const GameplayUiViewportRect viewport = GameplayHudCommon::computeUiViewportRect(width, height);
    GameplayResolvedHudLayoutElement page;
    page.x = viewport.x;
    page.y = viewport.y;
    page.width = viewport.width;
    page.height = viewport.height;
    page.scale = viewport.height / 480.0f;
    return page;
}

const HiveMindTable *tableOf(const GameplayScreenRuntime &context)
{
    const Party *pParty = context.partyReadOnly();
    const HiveMindTable *pTable = pParty != nullptr ? pParty->hiveMindTable() : nullptr;
    return pTable != nullptr && !pTable->minds().empty() ? pTable : nullptr;
}

GameplayUiController::QuickReferenceScreenState &screen(const GameplayScreenRuntime &context)
{
    return context.quickReferenceScreenState();
}

Rect pageRect(const Painter &painter, const Rect &rect)
{
    return painter.rect(rect.x, rect.y, rect.width, rect.height);
}

std::string thousands(int64_t value)
{
    return HiveMindServices::formatGold(value);
}

// The rank colours of party creation (grey Normal, white Expert, turquoise Master, gold Grandmaster).
uint32_t rankRgb(SkillMastery mastery)
{
    switch (mastery)
    {
        case SkillMastery::Expert:
            return 0xf4f1ea;
        case SkillMastery::Master:
            return 0x48e0d2;
        case SkillMastery::Grandmaster:
            return 0xf2c544;
        default:
            return 0xb9b4a8;
    }
}

uint32_t rankColor(SkillMastery mastery, uint32_t alpha = 0xff)
{
    return abgr(rankRgb(mastery), alpha);
}

// The chamber behind the chart (links.html's picture area): kg_hive_chamber, made by
// level_generation/ui/kreegan_hive_mind_20261216/chamber/make_chamber.py.
constexpr Rect ChamberArea = {8, 34, 388, 330};

// A thread from a party face to a mind: `strands` curves side by side (at most nine) in the colour of the best rank,
// and a dashed bright core, lit for the selected mind (links.html's addThread).
void thread(const Painter &painter, float x0, float y0, float x1, float y1, int strands, uint32_t rgb, bool lit)
{
    constexpr int Steps = 14;
    const auto curve = [&](float offset, float bend, std::vector<Painter::Segment> &segments, bool dashed)
    {
        const float startX = x0 + offset;
        const float endX = x1 + offset * 0.6f;
        const float midX = (startX + endX) / 2 + bend;
        const float midY = (y0 + y1) / 2 - 20.0f;
        float lastX = startX;
        float lastY = y0;

        for (int step = 1; step <= Steps; ++step)
        {
            const float t = float(step) / float(Steps);
            const float x = (1 - t) * (1 - t) * startX + 2 * (1 - t) * t * midX + t * t * endX;
            const float y = (1 - t) * (1 - t) * y0 + 2 * (1 - t) * t * midY + t * t * y1;

            if (!dashed || step % 3 != 0)
            {
                segments.push_back({lastX, lastY, x, y});
            }

            lastX = x;
            lastY = y;
        }
    };

    const float bend = (x1 - x0) * 0.12f;
    const int count = std::clamp(strands, 1, 9);

    if (lit)
    {
        std::vector<Painter::Segment> glow;
        curve(0, bend, glow, false);
        painter.lines(glow, abgr(rgb, 0x40), 2.0f + 1.2f * float(count));
    }

    std::vector<Painter::Segment> bright;
    std::vector<Painter::Segment> soft;

    for (int index = 0; index < count; ++index)
    {
        const float offset = (float(index) - float(count - 1) / 2) * 1.5f;
        curve(offset, bend + offset * 2.6f, index % 2 == 0 ? soft : bright, false);
    }

    painter.lines(soft, abgr(rgb, 0x8c), 1.0f);
    painter.lines(bright, abgr(rgb, 0xf0), 1.0f);
    std::vector<Painter::Segment> core;
    curve(0, bend, core, true);
    painter.lines(core, abgr(0xfff3d0, lit ? 0xf0 : 0x70), lit ? 1.6f : 1.0f);
}

const char *rankLetter(SkillMastery mastery)
{
    switch (mastery)
    {
        case SkillMastery::Expert:
            return "E";
        case SkillMastery::Master:
            return "M";
        case SkillMastery::Grandmaster:
            return "G";
        default:
            return "N";
    }
}

struct MindPlace
{
    float x = 0;
    float y = 0;
    float radius = 0;
};

MindPlace placeOf(const HiveMindMind &mind)
{
    if (mind.training)
    {
        return {ChartCenterX, ChartCenterY, QueenRadius};
    }

    const float angle = mind.angle * 3.14159265f / 180.0f;
    return {ChartCenterX + std::cos(angle) * RingRadiusX, ChartCenterY + std::sin(angle) * RingRadiusY, MindRadius};
}

Rect circle(const Painter &painter, float x, float y, float radius)
{
    return painter.rect(x - radius, y - radius, radius * 2, radius * 2);
}

// A portrait in a round frame at page units: the texture when it is there, else a dark disc with the first letter.
void portrait(GameplayScreenRuntime &context, const Painter &painter, const std::string &texture,
    const std::string &name, float x, float y, float radius, uint32_t rim, bool dark)
{
    const float rimWidth = std::max(1.2f, radius * 0.08f);
    painter.ellipse(painter.solid(rim), circle(painter, x, y, radius + rimWidth));
    const Rect box = circle(painter, x, y, radius);
    const std::optional<GameplayHudTextureHandle> handle =
        texture.empty() ? std::nullopt : context.gameplayUiRuntime().ensureHudTextureLoaded(texture);

    if (handle)
    {
        context.gameplayUiRuntime().submitHudTexturedEllipse(handle->textureHandle, box.x, box.y, box.width,
            box.height, 0.1f, 0.06f, 0.9f, 0.86f);
    }
    else
    {
        painter.ellipse(painter.solid(abgr(0x2a1712)), box);
        painter.text(TitleFont, radius, abgr(0xc89a6a), name.substr(0, 1), x, y - radius * 0.62f, 1);
    }

    if (dark)
    {
        painter.ellipse(painter.solid(abgr(0x05070a, 0xa8)), box);
    }
}

bool hovered(const Rect &rect, const GameplayInputFrame *pInput)
{
    return pInput != nullptr && rect.contains(pInput->pointerX, pInput->pointerY);
}

std::string skillText(const std::string &skill)
{
    return Engine::localize(displaySkillName(skill), "skill");
}

std::string rankText(SkillMastery mastery)
{
    return Engine::localize(masteryDisplayName(mastery), "mastery");
}

std::string classText(const std::string &className)
{
    return Engine::localizeKnown(displayClassName(className), "class");
}

std::string offerLabel(const GameplayScreenRuntime &context, const HiveMindServices::Offer &offer)
{
    switch (offer.kind)
    {
        case HiveMindServices::OfferKind::Skill:
            return Engine::tr("Learn {skill}", {{"skill", skillText(offer.skill)}});

        case HiveMindServices::OfferKind::Rank:
            return Engine::tr("{rank} {skill}", {{"rank", rankText(offer.mastery)}, {"skill", skillText(offer.skill)}});

        case HiveMindServices::OfferKind::Spell:
        {
            const SpellTable *pSpells = context.spellTable();
            const SpellEntry *pSpell = pSpells != nullptr ? pSpells->findById(int(offer.spellId)) : nullptr;
            return pSpell != nullptr ? Engine::localize(pSpell->name, "spell") : std::to_string(offer.spellId);
        }
    }

    return {};
}

std::vector<HiveMindServices::Offer> offersOf(const GameplayScreenRuntime &context, const HiveMindMind &mind)
{
    const Party *pParty = context.partyReadOnly();
    const HiveMindTable *pTable = tableOf(context);

    if (pParty == nullptr || pTable == nullptr || context.classSkillTable() == nullptr
        || context.npcDialogTable() == nullptr)
    {
        return {};
    }

    return HiveMindServices::mindOffers(*pParty, pParty->activeMemberIndex(), mind, *pTable,
        *context.classSkillTable(), *context.npcDialogTable());
}

const HiveMindMind &selectedMind(const GameplayScreenRuntime &context, const HiveMindTable &table)
{
    return table.minds()[std::min(screen(context).hiveMindMind, table.minds().size() - 1)];
}

// The directives in the list's order: Mandate, the Queen's, Requests; in each, those not done before those done.
std::vector<const HiveMindDirective *> listedDirectives(const Party &party, const HiveMindTable &table)
{
    std::vector<const HiveMindDirective *> listed;

    for (const HiveMindDirectiveGroup group : {HiveMindDirectiveGroup::Mandate, HiveMindDirectiveGroup::Queen,
             HiveMindDirectiveGroup::Requests})
    {
        for (const bool done : {false, true})
        {
            for (const HiveMindDirective &directive : table.directives())
            {
                const HiveMindServices::DirectiveState state = HiveMindServices::directiveState(party, directive);

                if (directive.group == group && state != HiveMindServices::DirectiveState::Hidden
                    && (state == HiveMindServices::DirectiveState::Done) == done)
                {
                    listed.push_back(&directive);
                }
            }
        }
    }

    return listed;
}

// The list's rows in page units (group headings take room above a group's first row).
std::vector<float> listRowTops(const std::vector<const HiveMindDirective *> &listed)
{
    std::vector<float> tops;
    float y = PanelY + 12;
    std::optional<HiveMindDirectiveGroup> group;

    for (const HiveMindDirective *pDirective : listed)
    {
        if (!group || *group != pDirective->group)
        {
            y += group ? 6.0f : 0.0f;
            group = pDirective->group;
            y += 17;
        }

        tops.push_back(y);
        y += ListRowHeight;
    }

    return tops;
}

std::string groupName(HiveMindDirectiveGroup group)
{
    switch (group)
    {
        case HiveMindDirectiveGroup::Mandate:
            return Engine::tr("The Mandate");
        case HiveMindDirectiveGroup::Queen:
            return Engine::tr("The Queen's directives");
        case HiveMindDirectiveGroup::Requests:
            return Engine::tr("Requests of the Hive");
    }

    return {};
}

void panel(GameplayScreenRuntime &context, const Painter &painter, float x, float y, float width, float height)
{
    const Rect rect = painter.rect(x, y, width, height);
    GameplayResolvedHudLayoutElement element;
    element.x = rect.x;
    element.y = rect.y;
    element.width = rect.width;
    element.height = rect.height;
    element.scale = painter.scale();
    GameplayUiSkin::renderPanel(context, element, false, 0.6f);
}

const HiveMindMind *queenOf(const HiveMindTable &table)
{
    for (const HiveMindMind &mind : table.minds())
    {
        if (mind.training)
        {
            return &mind;
        }
    }

    return nullptr;
}

void renderHeader(GameplayScreenRuntime &context, const Painter &painter, const HiveMindTable &table,
    const GameplayInputFrame *pInput)
{
    const Party &party = *context.partyReadOnly();
    const GameplayUiController::QuickReferenceScreenState &state = screen(context);
    painter.text(TitleFont, 19, Gold, Engine::tr("The Hive Mind"), 14, 8);
    const Rect links = pageRect(painter, LinksTab);
    const Rect directives = pageRect(painter, DirectivesTab);
    const Rect close = pageRect(painter, CloseButton);
    painter.button(links, Engine::tr("Links"), false, true, hovered(links, pInput) || !state.hiveMindDirectives,
        state.hiveMindPressed == target(TargetKind::LinksTab));
    painter.button(directives, Engine::tr("Directives"), false, true,
        hovered(directives, pInput) || state.hiveMindDirectives,
        state.hiveMindPressed == target(TargetKind::DirectivesTab));
    painter.button(close, Engine::tr("Close"), false, true, hovered(close, pInput),
        state.hiveMindPressed == target(TargetKind::Close));

    if (HiveMindServices::anyDirectiveToReport(party, table))
    {
        painter.ellipse(painter.solid(abgr(0xff8a3c)), circle(painter, DirectivesTab.x + DirectivesTab.width - 4,
            DirectivesTab.y + 3, 3.5f));
    }

    const HiveMindServices::Gold gold = HiveMindServices::partyGold(party);
    painter.text(NameFont, 11, Gold, Engine::tr("Gold {gold}", {{"gold", thousands(gold.total())}}), 630, 8, 2);

    if (gold.hoard > 0)
    {
        painter.text(SmallFont, 7, Muted, Engine::tr("of which {gold} in the Hoard", {{"gold", thousands(gold.hoard)}}),
            630, 22, 2);
    }
}

void renderChart(GameplayScreenRuntime &context, const Painter &painter, const HiveMindTable &table,
    const GameplayInputFrame *pInput)
{
    const Party &party = *context.partyReadOnly();
    const size_t memberIndex = party.activeMemberIndex();
    const Character *pMember = party.activeMember();

    // The chamber, and the brood-light breathing around the Queen.
    painter.texture("kg_hive_chamber", pageRect(painter, ChamberArea));
    const float pulse = 0.5f + 0.5f * std::sin(float(SDL_GetTicks() % 4000) / 4000.0f * 6.2831853f);

    for (int ring = 4; ring >= 1; --ring)
    {
        const float radius = QueenRadius + 12.0f * float(ring);
        const uint32_t alpha = uint32_t(4 + 3 * (5 - ring) + 6 * pulse);
        painter.ellipse(painter.solid(abgr(0xff963c, alpha)), circle(painter, ChartCenterX, ChartCenterY, radius));
    }

    // The ring's faint guide, dashed.
    std::vector<Painter::Segment> guide;

    for (int step = 0; step < 72; step += 2)
    {
        const float a0 = float(step) * 5.0f * 3.14159265f / 180.0f;
        const float a1 = float(step + 1) * 5.0f * 3.14159265f / 180.0f;
        guide.push_back({ChartCenterX + std::cos(a0) * RingRadiusX, ChartCenterY + std::sin(a0) * RingRadiusY,
            ChartCenterX + std::cos(a1) * RingRadiusX, ChartCenterY + std::sin(a1) * RingRadiusY});
    }

    painter.lines(guide, abgr(0xc87846, 0x38), 0.8f);

    struct MindView
    {
        const HiveMindMind *pMind = nullptr;
        MindPlace place;
        HiveMindServices::MindSummary summary;
    };

    std::vector<MindView> views;

    for (const HiveMindMind &mind : table.minds())
    {
        MindView view;
        view.pMind = &mind;
        view.place = placeOf(mind);

        if (mind.training)
        {
            const bool allowed = HiveMindServices::trainingQuote(party, memberIndex, table).allowed;
            view.summary.glow = allowed ? HiveMindServices::MindGlow::Glowing : HiveMindServices::MindGlow::Quiet;
            view.summary.available = allowed ? 1 : 0;
            view.summary.strands = 6;
        }
        else
        {
            view.summary = HiveMindServices::summarizeMind(party, memberIndex, mind, offersOf(context, mind));
        }

        views.push_back(view);
    }

    const size_t selected = std::min(screen(context).hiveMindMind, views.size() - 1);

    // The member's threads, from the active face: one to every mind learned from, more strands for more learned
    // there, coloured by the best rank; the Queen's (training) is ember. The selected mind's thread is lit.
    const size_t memberCount = party.memberCount();
    const float rootX = ChartCenterX
        - MemberSpacing * float(memberCount > 0 ? memberCount - 1 : 0) / 2.0f + MemberSpacing * float(memberIndex);

    for (size_t index = 0; index < views.size(); ++index)
    {
        const MindView &view = views[index];

        if (view.summary.strands == 0)
        {
            continue;
        }

        const uint32_t rgb = view.pMind->training ? 0xff9a4a : rankRgb(view.summary.bestRank);
        thread(painter, rootX, RootY - 16, view.place.x, view.place.y + view.place.radius, int(view.summary.strands),
            rgb, index == selected);
    }

    for (size_t index = 0; index < views.size(); ++index)
    {
        const MindView &view = views[index];
        const bool glowing = view.summary.glow == HiveMindServices::MindGlow::Glowing;
        const bool dark = view.summary.glow == HiveMindServices::MindGlow::Dark;
        const bool over = hovered(circle(painter, view.place.x, view.place.y, view.place.radius), pInput);

        if (glowing || index == selected || over)
        {
            const float halo = view.place.radius + (glowing ? 6.0f : 4.0f);
            painter.ellipse(painter.solid(glowing ? abgr(0xff8a3c, 0x58) : abgr(0xe3c185, 0x3c)),
                circle(painter, view.place.x, view.place.y, halo));
        }

        const uint32_t rim = index == selected ? abgr(0xf0d090) : dark ? abgr(0x4a4234) : abgr(0xb08a54);
        portrait(context, painter, view.pMind->portrait, view.pMind->name, view.place.x, view.place.y,
            view.place.radius, rim, dark);
        const float nameY = view.place.y + view.place.radius + 3.0f;
        // The labels lie over the threads: a dark shadow keeps them readable.
        const float nameHeight = view.pMind->training ? 12.0f : 9.5f;
        const std::string name = Engine::localize(view.pMind->name);
        painter.text(NameFont, nameHeight, abgr(0x0a0404, 0xd0), name, view.place.x + 0.8f, nameY + 0.8f, 1);
        painter.text(NameFont, nameHeight, index == selected ? abgr(0xf6d77a) : dark ? Dim : abgr(0xe8d1a4), name,
            view.place.x, nameY, 1);
        std::string subtitle = Engine::localize(view.pMind->title);

        if (view.pMind->training && pMember != nullptr)
        {
            const uint32_t limit = HiveMindServices::trainingLimit(party, table);
            subtitle = limit > 0
                ? Engine::tr("Training: level {level} of {limit}", {{"level", pMember->level}, {"limit", limit}})
                : Engine::tr("Training: level {level}", {{"level", pMember->level}});
        }

        const float subtitleY = nameY + (view.pMind->training ? 14.0f : 11.0f);
        painter.text(SmallFont, 7, abgr(0x0a0404, 0xd0), subtitle, view.place.x + 0.6f, subtitleY + 0.6f, 1);
        painter.text(SmallFont, 7, Muted, subtitle, view.place.x, subtitleY, 1);

        if (view.summary.available > 0)
        {
            const float badgeX = view.place.x + view.place.radius * 0.74f;
            const float badgeY = view.place.y - view.place.radius * 0.74f;
            painter.ellipse(painter.solid(abgr(0x2a1608)), circle(painter, badgeX, badgeY, 6.0f));
            painter.ellipse(painter.solid(abgr(0xe8b25a)), circle(painter, badgeX, badgeY, 5.0f));
            painter.text(SmallFont, 7, abgr(0x2a1608), std::to_string(view.summary.available), badgeX,
                badgeY - 3.5f, 1);
        }
    }

    // The roots: the party's faces under the chart; the active member's threads start at the middle.
    const size_t count = party.memberCount();
    const float firstX = ChartCenterX - MemberSpacing * float(count > 0 ? count - 1 : 0) / 2.0f;

    for (size_t index = 0; index < count; ++index)
    {
        const Character *pOther = party.member(index);
        const float x = firstX + MemberSpacing * float(index);
        const Rect face = painter.rect(x - 12, RootY - 16, 24, 28);

        if (index == memberIndex)
        {
            painter.ellipse(painter.solid(abgr(0xff9a50, 0x50)), painter.rect(x - 16, RootY - 20, 32, 36));
        }
        else if (hovered(face, pInput))
        {
            painter.ellipse(painter.solid(abgr(0xe3c185, 0x30)), painter.rect(x - 15, RootY - 19, 30, 34));
        }

        if (pOther != nullptr)
        {
            painter.face(*pOther, face, false);
        }
    }

    if (pMember != nullptr)
    {
        painter.text(SmallFont, 7, Body, Engine::tr("{name}, {class}", {{"name", pMember->displayName()},
            {"class", classText(pMember->className)}}), ChartCenterX, RootY + 14, 1);
    }
}

void renderQueenRail(GameplayScreenRuntime &context, const Painter &painter, const HiveMindTable &table,
    const GameplayInputFrame *pInput)
{
    const Party &party = *context.partyReadOnly();
    const Character *pMember = party.activeMember();

    if (pMember == nullptr)
    {
        return;
    }

    const HiveMindServices::TrainingQuote quote =
        HiveMindServices::trainingQuote(party, party.activeMemberIndex(), table);
    const float x = RailX + 12;
    const float width = RailWidth - 24;
    float y = RailBodyY;
    painter.text(NameFont, 10.5f, Ivory, painter.fitted(NameFont, 10.5f, Engine::tr("{name}, {class}, level {level}",
        {{"name", pMember->displayName()}, {"class", classText(pMember->className)}, {"level", pMember->level}}),
        width), x, y);
    y += 15;
    painter.text(SmallFont, 7.5f, Body, quote.experienceToSpare >= 0
            ? Engine::tr("Experience to spare: {experience}", {{"experience", thousands(quote.experienceToSpare)}})
            : Engine::tr("Experience still needed: {experience}", {{"experience", thousands(-quote.experienceToSpare)}}),
        x, y);
    y += 11;
    painter.text(SmallFont, 7.5f, Body, Engine::tr("To level {level}: {price} gold and a week",
        {{"level", pMember->level + 1}, {"price", thousands(quote.price)}}), x, y);
    y += 14;
    const int64_t cities = int64_t(HiveMindServices::purgedCities(party, table));
    const std::string limitLine = quote.limit == 0
        ? Engine::tr("Every city has fallen: the Queen trains you without limit.")
        : Engine::trn("With {count} city purged the Queen trains you up to level {level}.",
            "With {count} cities purged the Queen trains you up to level {level}.", uint64_t(cities),
            {{"count", cities}, {"level", quote.limit}});

    for (const std::string &line : painter.wrapped(SmallFont, 7.5f, limitLine, width))
    {
        painter.text(SmallFont, 7.5f, Body, line, x, y);
        y += 11;
    }

    painter.text(SmallFont, 7.5f, Muted, Engine::tr("Paid from your purse, then from the Hoard."), x, y);
    const Rect train = painter.rect(x, TrainY, 100, 20);
    painter.button(train, Engine::tr("Train"), false, quote.allowed, hovered(train, pInput),
        screen(context).hiveMindPressed == target(TargetKind::Train));
    y = TrainY + 24;

    if (!quote.allowed && !quote.reason.empty())
    {
        for (const std::string &line : painter.wrapped(SmallFont, 7.5f, quote.reason, width))
        {
            painter.text(SmallFont, 7.5f, Bad, line, x, y);
            y += 11;
        }
    }

    y = std::max(y + 6, TrainY + 46);
    painter.text(TitleFont, 12, Gold, Engine::tr("The party"), x, y);
    y += 16;

    for (size_t index = 0; index < party.memberCount(); ++index)
    {
        const Character *pOther = party.member(index);

        if (pOther == nullptr)
        {
            continue;
        }

        const HiveMindServices::TrainingQuote other = HiveMindServices::trainingQuote(party, index, table);
        const std::string line = other.experienceToSpare >= 0
            ? Engine::tr("{name}, level {level}: ready, {price} gold", {{"name", pOther->name},
                {"level", pOther->level}, {"price", thousands(other.price)}})
            : Engine::tr("{name}, level {level}", {{"name", pOther->name}, {"level", pOther->level}});
        painter.text(SmallFont, 7.5f, other.allowed ? Gold : Muted, painter.fitted(SmallFont, 7.5f, line, width), x,
            y);
        y += 11;
    }
}

void renderRail(GameplayScreenRuntime &context, const Painter &painter, const HiveMindTable &table,
    const GameplayInputFrame *pInput)
{
    panel(context, painter, RailX, PanelY, RailWidth, PanelHeight);
    const HiveMindMind &mind = selectedMind(context, table);
    const Party &party = *context.partyReadOnly();
    portrait(context, painter, mind.portrait, mind.name, RailX + 32, PanelY + 30, 19, Brass, false);
    painter.text(TitleFont, 15, Gold, painter.fitted(TitleFont, 15, Engine::localize(mind.name), RailWidth - 72),
        RailX + 58, PanelY + 14);
    std::string subtitle = Engine::localize(mind.title);

    if (!mind.training && party.activeMember() != nullptr)
    {
        subtitle = Engine::tr("{title}, teaching {name}",
            {{"title", subtitle}, {"name", party.activeMember()->displayName()}});
    }

    painter.text(SmallFont, 7, Muted, painter.fitted(SmallFont, 7, subtitle, RailWidth - 72), RailX + 58,
        PanelY + 33);
    float lineY = PanelY + 54;

    for (const std::string &line : painter.wrapped(NameFont, 8.5f, Engine::localize(mind.line), RailWidth - 24))
    {
        if (lineY > RailBodyY - 16)
        {
            break;
        }

        painter.text(NameFont, 8.5f, Body, line, RailX + 12, lineY);
        lineY += 10.5f;
    }

    painter.lines({{RailX + 12, RailBodyY - 6, RailX + RailWidth - 12, RailBodyY - 6}}, abgr(0x8c815f, 0x80), 0.6f);

    if (mind.training)
    {
        renderQueenRail(context, painter, table, pInput);
        return;
    }

    const std::vector<HiveMindServices::Offer> offers = offersOf(context, mind);
    const int pressed = screen(context).hiveMindPressed;
    float y = RailBodyY;
    bool spellHeading = false;

    if (!mind.skills.empty())
    {
        painter.text(TitleFont, 11, Gold, Engine::tr("Skills"), RailX + 12, y);
        y += 15;
    }

    for (size_t index = 0; index < offers.size(); ++index)
    {
        const HiveMindServices::Offer &offer = offers[index];

        if (offer.kind == HiveMindServices::OfferKind::Spell && !spellHeading)
        {
            spellHeading = true;
            y += mind.skills.empty() ? 0.0f : 3.0f;
            painter.text(TitleFont, 11, Gold, Engine::tr("Spells"), RailX + 12, y);
            y += 15;
        }

        if (y + RowHeight > PanelY + PanelHeight - 22)
        {
            break;
        }

        const Rect row = painter.rect(RailX + 10, y - 2, RailWidth - 20, RowHeight);
        const bool available = offer.state == HiveMindServices::OfferState::Available;
        const bool dim = offer.state == HiveMindServices::OfferState::Never
            || offer.state == HiveMindServices::OfferState::Later;

        if (available && (hovered(row, pInput) || pressed == target(TargetKind::Offer, index)))
        {
            painter.fill(row, abgr(0xe3c185, 0x30));
        }

        float x = RailX + 14;

        if (offer.kind == HiveMindServices::OfferKind::Spell)
        {
            painter.spellIcon(offer.spellId, painter.rect(x, y - 1, 11, 11), dim);
            x += 14;
        }

        painter.text(SmallFont, 7.5f, rankColor(offer.mastery), rankLetter(offer.mastery), x, y + 1);
        x += 9;
        painter.text(NameFont, 9, dim ? Dim : Ivory, painter.fitted(NameFont, 9, offerLabel(context, offer), 100), x,
            y);
        std::string right;
        uint32_t rightColor = Muted;

        switch (offer.state)
        {
            case HiveMindServices::OfferState::Available:
                right = Engine::tr("{price} gold", {{"price", thousands(offer.price)}});
                rightColor = Gold;
                break;
            case HiveMindServices::OfferState::Known:
                right = Engine::tr("Known");
                rightColor = abgr(0x40d8d0);
                break;
            case HiveMindServices::OfferState::Short:
                right = offer.reason;
                rightColor = Bad;
                break;
            default:
                right = offer.reason;
                break;
        }

        painter.text(SmallFont, 7, rightColor, painter.fitted(SmallFont, 7, right, 82), RailX + RailWidth - 14, y + 1,
            2);
        y += RowHeight;
    }

    painter.text(SmallFont, 7, Muted, Engine::tr("Click an offer to learn it."), RailX + 12,
        PanelY + PanelHeight - 18);
}

void renderDirectives(GameplayScreenRuntime &context, const Painter &painter, const HiveMindTable &table,
    const GameplayInputFrame *pInput)
{
    const Party &party = *context.partyReadOnly();
    const std::vector<const HiveMindDirective *> listed = listedDirectives(party, table);
    const std::vector<float> tops = listRowTops(listed);
    panel(context, painter, ListX, PanelY, ListWidth, PanelHeight);
    panel(context, painter, DetailX, PanelY, DetailWidth, PanelHeight);
    GameplayUiController::QuickReferenceScreenState &state = screen(context);
    state.hiveMindDirective = listed.empty() ? 0 : std::min(state.hiveMindDirective, listed.size() - 1);

    if (listed.empty())
    {
        painter.text(NameFont, 9, Muted, Engine::tr("The Queen has not spoken yet."), ListX + 14, PanelY + 16);
        return;
    }

    for (size_t index = 0; index < listed.size(); ++index)
    {
        const HiveMindDirective &directive = *listed[index];
        const float y = tops[index];

        if (y + ListRowHeight > PanelY + PanelHeight - 8)
        {
            break;
        }

        if (index == 0 || listed[index - 1]->group != directive.group)
        {
            painter.text(TitleFont, 11.5f, Gold, groupName(directive.group), ListX + 12, y - 17);
        }

        const Rect row = painter.rect(ListX + 8, y - 2, ListWidth - 16, ListRowHeight);

        if (index == state.hiveMindDirective)
        {
            painter.fill(row, abgr(0xe3c185, 0x2c));
            painter.fill(painter.rect(ListX + 8, y - 2, 1.5f, ListRowHeight), Gold);
        }
        else if (hovered(row, pInput) || state.hiveMindPressed == target(TargetKind::Directive, index))
        {
            painter.fill(row, abgr(0xe3c185, 0x18));
        }

        const HiveMindServices::DirectiveState directiveState = HiveMindServices::directiveState(party, directive);
        const bool done = directiveState == HiveMindServices::DirectiveState::Done;
        painter.text(NameFont, 9, done ? Dim : Ivory,
            painter.fitted(NameFont, 9, Engine::localize(directive.title), ListWidth - 92), ListX + 14, y);
        std::string badge = Engine::tr("in progress");
        uint32_t badgeColor = Muted;

        if (done)
        {
            badge = Engine::tr("done");
        }
        else if (directiveState == HiveMindServices::DirectiveState::Ready)
        {
            const bool report = directive.handIn == HiveMindHandIn::Report;
            badge = report ? Engine::tr("Report") : Engine::tr("Secretary");
            badgeColor = report ? Ember : Gold;
        }

        painter.text(SmallFont, 7, badgeColor, badge, ListX + ListWidth - 16, y + 1, 2);
    }

    const HiveMindDirective &directive = *listed[state.hiveMindDirective];
    const HiveMindMind *pGiver = directive.giver.empty() ? nullptr : table.findMind(directive.giver);
    const HiveMindMind *pFace = pGiver != nullptr ? pGiver : queenOf(table);
    const float x = DetailX + 14;
    const float width = DetailWidth - 28;
    float y = PanelY + 14;

    if (pFace != nullptr)
    {
        portrait(context, painter, pFace->portrait, pFace->name, x + 17, y + 17, 17, Brass, false);
    }

    painter.text(TitleFont, 16, Gold, painter.fitted(TitleFont, 16, Engine::localize(directive.title), width - 46),
        x + 44, y + 1);
    painter.text(SmallFont, 7, Muted, pGiver != nullptr
            ? Engine::tr("{group}, from {giver}", {{"group", groupName(directive.group)},
                {"giver", Engine::localize(pGiver->name)}})
            : groupName(directive.group),
        x + 44, y + 22);
    y += 46;

    for (const std::string &line : painter.wrapped(NameFont, 9.5f, Engine::localize(directive.text), width))
    {
        painter.text(NameFont, 9.5f, Body, line, x, y);
        y += 12;
    }

    y = std::max(y + 8, PanelY + 118);
    painter.text(TitleFont, 12, Gold, Engine::tr("Objectives"), x, y);
    y += 17;

    for (const HiveMindObjective &objective : directive.objectives)
    {
        const bool done = HiveMindServices::objectiveDone(party, objective);
        painter.frame(painter.rect(x, y, 9, 9), Brass);

        if (done)
        {
            painter.lines({{x + 1.8f, y + 4.6f, x + 3.8f, y + 7.0f}, {x + 3.8f, y + 7.0f, x + 7.6f, y + 1.8f}}, Good,
                1.2f);
        }

        std::string text = Engine::localize(objective.text);
        const uint32_t need = objective.itemId != 0 ? objective.count : objective.need;

        if (need > 1)
        {
            text = Engine::tr("{objective}: {done} of {need}", {{"objective", text},
                {"done", std::min(HiveMindServices::objectiveProgress(party, objective), need)}, {"need", need}});
        }

        painter.text(NameFont, 9, done ? Body : Ivory, painter.fitted(NameFont, 9, text, width - 16), x + 14, y - 1);
        y += 14;
    }

    y = std::max(y + 10, PanelY + 206);
    painter.text(TitleFont, 12, Gold, Engine::tr("Reward"), x, y);
    y += 17;
    float rewardX = x;

    if (directive.reward.gold > 0)
    {
        rewardX += painter.text(NameFont, 9.5f, Ivory, Engine::tr("{gold} gold", {{"gold",
            thousands(directive.reward.gold)}}), rewardX, y) + 14;
    }

    if (directive.reward.experience > 0)
    {
        rewardX += painter.text(NameFont, 9.5f, Ivory, Engine::tr("{experience} experience", {{"experience",
            thousands(directive.reward.experience)}}), rewardX, y) + 14;
    }

    if (!directive.promoteTo.empty())
    {
        painter.text(NameFont, 9.5f, Ember, Engine::tr("Promotion to {class}",
            {{"class", classText(directive.promoteTo)}}), rewardX, y);
    }

    y += 15;
    const ItemTable *pItems = context.itemTable();

    for (uint32_t itemId : directive.reward.items)
    {
        const ItemDefinition *pItem = pItems != nullptr ? pItems->get(itemId) : nullptr;

        if (pItem == nullptr)
        {
            continue;
        }

        const std::string itemName = Engine::localizeRecord(pItem->name, "item", pItem->itemId, "name", "item");
        painter.text(NameFont, 9, Ivory, directive.handIn == HiveMindHandIn::Report
                ? Engine::tr("{item}, in your mailbox", {{"item", itemName}})
                : Engine::tr("{item}, from the Secretary", {{"item", itemName}}),
            x, y);
        y += 13;
    }

    const HiveMindServices::DirectiveState directiveState = HiveMindServices::directiveState(party, directive);

    if (directiveState == HiveMindServices::DirectiveState::Ready && directive.handIn == HiveMindHandIn::Report)
    {
        const Rect report = painter.rect(x, ReportY, 110, 22);
        painter.button(report, Engine::tr("Report"), false, true, hovered(report, pInput),
            state.hiveMindPressed == target(TargetKind::Report));
        painter.text(SmallFont, 7, Muted, Engine::tr("Gold and experience at once."), x + 120, ReportY + 3);
        painter.text(SmallFont, 7, Muted, Engine::tr("Items wait in your mailbox at Ashfall."), x + 120,
            ReportY + 13);
        return;
    }

    std::string status = Engine::tr("In progress");
    uint32_t colour = Muted;

    if (directiveState == HiveMindServices::DirectiveState::Done)
    {
        status = Engine::tr("Done");
    }
    else if (directive.handIn == HiveMindHandIn::Secretary)
    {
        status = Engine::tr("Bring it to the Secretary at Ashfall.");
        colour = directiveState == HiveMindServices::DirectiveState::Ready ? Gold : Muted;
    }

    painter.text(NameFont, 10, colour, status, x, ReportY + 5);
}

int targetAt(GameplayScreenRuntime &context, const Painter &painter, const HiveMindTable &table, float px, float py)
{
    const Party &party = *context.partyReadOnly();
    const GameplayUiController::QuickReferenceScreenState &state = screen(context);

    if (pageRect(painter, LinksTab).contains(px, py))
    {
        return target(TargetKind::LinksTab);
    }

    if (pageRect(painter, DirectivesTab).contains(px, py))
    {
        return target(TargetKind::DirectivesTab);
    }

    if (pageRect(painter, CloseButton).contains(px, py))
    {
        return target(TargetKind::Close);
    }

    if (state.hiveMindDirectives)
    {
        const std::vector<const HiveMindDirective *> listed = listedDirectives(party, table);
        const std::vector<float> tops = listRowTops(listed);

        for (size_t index = 0; index < listed.size(); ++index)
        {
            if (tops[index] + ListRowHeight <= PanelY + PanelHeight - 8
                && painter.rect(ListX + 8, tops[index] - 2, ListWidth - 16, ListRowHeight).contains(px, py))
            {
                return target(TargetKind::Directive, index);
            }
        }

        if (!listed.empty() && painter.rect(DetailX + 14, ReportY, 110, 22).contains(px, py))
        {
            return target(TargetKind::Report);
        }

        return -1;
    }

    for (size_t index = 0; index < table.minds().size(); ++index)
    {
        const MindPlace place = placeOf(table.minds()[index]);
        const Rect box = circle(painter, place.x, place.y, place.radius);
        const float dx = (px - (box.x + box.width / 2)) / (box.width / 2);
        const float dy = (py - (box.y + box.height / 2)) / (box.height / 2);

        if (dx * dx + dy * dy <= 1.0f)
        {
            return target(TargetKind::Mind, index);
        }
    }

    const size_t count = party.memberCount();
    const float firstX = ChartCenterX - MemberSpacing * float(count > 0 ? count - 1 : 0) / 2.0f;

    for (size_t index = 0; index < count; ++index)
    {
        const float x = firstX + MemberSpacing * float(index);

        if (painter.rect(x - 12, RootY - 16, 24, 28).contains(px, py))
        {
            return target(TargetKind::Member, index);
        }
    }

    const HiveMindMind &mind = selectedMind(context, table);

    if (mind.training)
    {
        return painter.rect(RailX + 12, TrainY, 100, 20).contains(px, py) ? target(TargetKind::Train) : -1;
    }

    // The offer rows, as renderRail lays them out.
    const std::vector<HiveMindServices::Offer> offers = offersOf(context, mind);
    float y = RailBodyY + (mind.skills.empty() ? 0.0f : 15.0f);
    bool spellHeading = false;

    for (size_t index = 0; index < offers.size(); ++index)
    {
        if (offers[index].kind == HiveMindServices::OfferKind::Spell && !spellHeading)
        {
            spellHeading = true;
            y += (mind.skills.empty() ? 0.0f : 3.0f) + 15.0f;
        }

        if (y + RowHeight > PanelY + PanelHeight - 22)
        {
            break;
        }

        if (painter.rect(RailX + 10, y - 2, RailWidth - 20, RowHeight).contains(px, py))
        {
            return target(TargetKind::Offer, index);
        }

        y += RowHeight;
    }

    return -1;
}

void say(GameplayScreenRuntime &context, const std::string &message)
{
    if (!message.empty())
    {
        context.setStatusBarEvent(message, 4.0f, GameplayUiController::StatusBarEventPriority::High);
    }
}

void activate(GameplayScreenRuntime &context, const HiveMindTable &table, int clicked)
{
    GameplayUiController::QuickReferenceScreenState &state = screen(context);
    Party *pParty = context.party();

    if (pParty == nullptr)
    {
        return;
    }

    switch (targetKind(clicked))
    {
        case TargetKind::LinksTab:
            state.hiveMindDirectives = false;
            return;

        case TargetKind::DirectivesTab:
            state.hiveMindDirectives = true;
            return;

        case TargetKind::Close:
            context.closeQuickReferenceOverlay();
            return;

        case TargetKind::Mind:
            state.hiveMindMind = targetIndex(clicked);
            return;

        case TargetKind::Member:
            (void)context.trySelectPartyMember(targetIndex(clicked), false);
            return;

        case TargetKind::Directive:
            state.hiveMindDirective = targetIndex(clicked);
            return;

        case TargetKind::Offer:
        {
            const std::vector<HiveMindServices::Offer> offers = offersOf(context, selectedMind(context, table));
            const size_t index = targetIndex(clicked);

            if (index >= offers.size() || context.classSkillTable() == nullptr || context.npcDialogTable() == nullptr)
            {
                return;
            }

            if (offers[index].state != HiveMindServices::OfferState::Available)
            {
                say(context, offers[index].reason);
                return;
            }

            std::string message;
            HiveMindServices::learnOffer(*pParty, pParty->activeMemberIndex(), offers[index], table,
                *context.classSkillTable(), *context.npcDialogTable(), message);
            say(context, message);
            return;
        }

        case TargetKind::Train:
        {
            std::string message;
            HiveMindServices::trainActiveMember(*pParty, table, context.worldRuntime(), message);
            say(context, message);
            return;
        }

        case TargetKind::Report:
        {
            const std::vector<const HiveMindDirective *> listed = listedDirectives(*pParty, table);

            if (state.hiveMindDirective >= listed.size())
            {
                return;
            }

            const HiveMindServices::DirectiveResult result = HiveMindServices::reportDirective(*pParty, table,
                *listed[state.hiveMindDirective], context.activeHistoryContinentId());
            std::string message = result.message;

            // What follows the reported directive is given at once.
            if (result.succeeded)
            {
                for (const std::string &line :
                    HiveMindServices::updateDirectives(*pParty, table, context.currentMapFileName()))
                {
                    message += " " + line;
                }
            }

            say(context, message);
            return;
        }

        case TargetKind::None:
            return;
    }
}
}

bool available(const GameplayScreenRuntime &context)
{
    return tableOf(context) != nullptr;
}

std::string refusal(const GameplayScreenRuntime &context)
{
    const HiveMindTable *pTable = tableOf(context);

    if (pTable == nullptr)
    {
        return {};
    }

    const IGameplayWorldRuntime *pWorld = context.worldRuntime();
    const bool danger = (pWorld != nullptr && (partyHasYellowAlert(*pWorld) || pWorld->isUnderwaterMap()))
        || context.turnBasedCombatRuntime().active()
        || HiveMindServices::silenced(*context.partyReadOnly(), *pTable);
    return danger ? Engine::tr("The Hive is silent. Enemies are near.") : std::string();
}

void toggle(GameplayScreenRuntime &context)
{
    const GameplayUiController::QuickReferenceScreenState &state = context.quickReferenceScreenStateReadOnly();

    if (state.active && state.page == GameplayUiController::QuickReferencePage::HiveMind)
    {
        context.closeQuickReferenceOverlay();
        return;
    }

    if (!available(context))
    {
        return;
    }

    const std::string reason = refusal(context);

    if (!reason.empty())
    {
        context.setStatusBarEvent(reason, 3.0f, GameplayUiController::StatusBarEventPriority::High);
        return;
    }

    context.openQuickReferenceOverlay(GameplayUiController::QuickReferencePage::HiveMind);
}

bool reportWaiting(const GameplayScreenRuntime &context)
{
    const HiveMindTable *pTable = tableOf(context);
    return pTable != nullptr && HiveMindServices::anyDirectiveToReport(*context.partyReadOnly(), *pTable);
}

std::optional<GameplayResolvedHudLayoutElement> studRect(const GameplayScreenRuntime &context, int width, int height)
{
    const std::optional<GameplayResolvedHudLayoutElement> frame =
        context.resolveHudLayoutElement("OutdoorMinimapFrame", width, height, 0, 0);

    if (!frame)
    {
        return std::nullopt;
    }

    const MinimapCluster::Rect stud = MinimapCluster::hiveMindStud();
    GameplayResolvedHudLayoutElement placed;
    placed.x = frame->x + stud.x * frame->scale;
    placed.y = frame->y + stud.y * frame->scale;
    placed.width = stud.width * frame->scale;
    placed.height = stud.height * frame->scale;
    placed.scale = frame->scale;
    return placed;
}

void renderStud(GameplayScreenRuntime &context, int width, int height, float pointerX, float pointerY, bool danger)
{
    const std::optional<GameplayResolvedHudLayoutElement> stud = studRect(context, width, height);
    const Party *pParty = context.partyReadOnly();
    const HiveMindTable *pTable = tableOf(context);

    if (!stud || pParty == nullptr || pTable == nullptr)
    {
        return;
    }

    // The count of directives to report, kept while nothing it reads can have changed (no polling every frame).
    GameplayUiController::QuickReferenceScreenState &state = screen(context);
    const IGameplayWorldRuntime *pWorld = context.worldRuntime();
    const uint64_t hour = pWorld != nullptr ? uint64_t(std::max(0.0f, pWorld->gameMinutes()) / 60.0f) : 0;
    const uint64_t key = pParty->dialogueEligibilityRevision() * 1000003u + hour;

    if (state.hiveMindReportKey != key)
    {
        state.hiveMindReportKey = key;
        state.hiveMindReportCount = size_t(std::count_if(pTable->directives().begin(), pTable->directives().end(),
            [pParty](const HiveMindDirective &directive)
            {
                return directive.handIn == HiveMindHandIn::Report
                    && HiveMindServices::directiveState(*pParty, directive) == HiveMindServices::DirectiveState::Ready;
            }));
    }

    // The page is the stud's own box in units of a sixteenth of it.
    GameplayResolvedHudLayoutElement page = *stud;
    page.scale = stud->width / 16.0f;
    const Painter painter(context, page);
    const bool lit = !danger;
    const bool over = context.isPointerInsideResolvedElement(*stud, pointerX, pointerY);

    if (lit && state.hiveMindReportCount > 0)
    {
        painter.ellipse(painter.solid(abgr(0xff8c3c, 0x60)), painter.rect(-4, -4, 24, 24));
    }

    const float side = stud->width * MinimapCluster::StudArtCanvas;
    GameplayResolvedHudLayoutElement art = *stud;
    art.x = stud->x - (side - stud->width) * 0.5f;
    art.y = stud->y - (side - stud->height) * 0.5f;
    art.width = side;
    art.height = side;
    GameplayUiSkin::renderTexture(context, over && lit ? "obsidian_hud_stud_hover" : "obsidian_hud_stud", art);

    // The glyph: the Queen and her three minds, threads between them.
    const uint32_t thread = lit ? abgr(0xffd9a0) : abgr(0x7d7466);
    const uint32_t node = lit ? abgr(0xff9a4a) : abgr(0x6d665a);
    painter.lines({{8, 3.6f, 4, 11.6f}, {4, 11.6f, 12, 11.6f}, {12, 11.6f, 8, 3.6f}}, (thread & 0x00ffffffu) | 0xc0000000u,
        0.8f);
    painter.lines({{8, 3.6f, 8, 8}, {4, 11.6f, 8, 8}, {12, 11.6f, 8, 8}}, thread, 0.8f);

    for (const auto &[x, y, radius] : {std::tuple{8.0f, 3.6f, 1.5f}, std::tuple{4.0f, 11.6f, 1.5f},
             std::tuple{12.0f, 11.6f, 1.5f}, std::tuple{8.0f, 8.0f, 1.8f}})
    {
        painter.ellipse(painter.solid(node), painter.rect(x - radius, y - radius, radius * 2, radius * 2));
    }

    if (lit && state.hiveMindReportCount > 0)
    {
        painter.ellipse(painter.solid(abgr(0x3a1608)), painter.rect(10, -4, 10, 10));
        painter.ellipse(painter.solid(abgr(0xf0a040)), painter.rect(10.6f, -3.4f, 8.8f, 8.8f));
        painter.text(SmallFont, 7, abgr(0x2a1405), std::to_string(std::min<size_t>(state.hiveMindReportCount, 9)),
            15, -2.6f, 1);
    }
}

void render(GameplayScreenRuntime &context, int width, int height)
{
    const HiveMindTable *pTable = tableOf(context);

    if (pTable == nullptr || width <= 0 || height <= 0)
    {
        return;
    }

    context.prepareHudView(width, height);
    context.renderViewportSidePanels(width, height, "obsidian_reading_surface");
    const GameplayResolvedHudLayoutElement page = pageOf(width, height);
    const Painter painter(context, page);
    GameplayResolvedHudLayoutElement surface = page;
    surface.height = SurfaceHeight * page.scale;
    GameplayUiSkin::renderSurface(context, surface);
    const GameplayInputFrame *pInput = context.currentGameplayInputFrame();
    renderHeader(context, painter, *pTable, pInput);

    if (screen(context).hiveMindDirectives)
    {
        renderDirectives(context, painter, *pTable, pInput);
    }
    else
    {
        renderChart(context, painter, *pTable, pInput);
        renderRail(context, painter, *pTable, pInput);
    }
}

bool handleInput(GameplayScreenRuntime &context, const GameplayInputFrame &input)
{
    const HiveMindTable *pTable = tableOf(context);

    if (pTable == nullptr || input.screenWidth <= 0 || input.screenHeight <= 0)
    {
        return false;
    }

    const Painter painter(context, pageOf(input.screenWidth, input.screenHeight));
    GameplayUiController::QuickReferenceScreenState &state = screen(context);

    if (input.leftMouseButton.pressed)
    {
        state.hiveMindPressed = targetAt(context, painter, *pTable, input.pointerX, input.pointerY);
        return state.hiveMindPressed >= 0;
    }

    if (!input.leftMouseButton.released || state.hiveMindPressed < 0)
    {
        return false;
    }

    const int pressed = state.hiveMindPressed;
    state.hiveMindPressed = -1;

    if (targetAt(context, painter, *pTable, input.pointerX, input.pointerY) != pressed)
    {
        return false;
    }

    activate(context, *pTable, pressed);
    return true;
}
}
