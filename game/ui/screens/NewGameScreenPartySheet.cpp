// The party creation sheet: approach C2 of level_generation/ui/party_creation_study_20261101 (c2.html). Regions come
// from character_creation.yml; rows inside them are laid out here in the mockup's 1600x900 pixels.
#include "game/ui/screens/NewGameScreen.h"

#include "engine/Localization.h"
#include "engine/Utf8Text.h"
#include "game/gameplay/MasteryTeacherDialog.h"
#include "game/rules/GameRules.h"
#include "game/ui/AloneEmblems.h"
#include "game/ui/ClassInfoPanel.h"
#include "game/ui/GameplayUiSkin.h"

#include "game/StringUtils.h"

#include <algorithm>
#include <cmath>
#include <sstream>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
constexpr float BrowserToLogical = 8.0f / 15.0f;
// The mockup's Arrus and Lucida are the faithful TTFs at size-adjust 120%; Fondamento is unadjusted.
constexpr float FaithfulFontScale = 1.2f;
// The smallest share of its size a label is set at to fit its place (a longer language) before it is cut.
constexpr float MinimumFit = 0.6f;

// The voice lines a voice card plays.
constexpr std::array<std::pair<std::string_view, SpeechId>, 3> VoiceLines = {{
    {Engine::trNoop("Choose me"), SpeechId::SelectCharacter},
    {Engine::trNoop("Hello"), SpeechId::HelloDay},
    {Engine::trNoop("Yes"), SpeechId::Yes},
}};
// How long the pointer rests on a skill before its card opens (the right button opens it at once).
constexpr float SkillCardDelaySeconds = 0.35f;

// The body a paperdoll type draws (doll_types.txt), named on portraits that share a face (OY-564).
std::string_view portraitBodyName(uint32_t dollTypeId)
{
    switch (dollTypeId)
    {
        case 2:
            return Engine::trNoop("Minotaur");
        case 3:
            return Engine::trNoop("Troll");
        case 4:
            return Engine::trNoop("Dwarf");
        case 5:
            return Engine::trNoop("Dragon");
        default:
            return Engine::trNoop("Human");
    }
}

// Colours (ABGR) from c2.html.
constexpr uint32_t Ivory = 0xffc6dfeau;
constexpr uint32_t NameText = 0xffc2e3f1u;
constexpr uint32_t ClassText = 0xff94c9e1u;
constexpr uint32_t RaceText = 0xff9ab3aeu;
constexpr uint32_t WarnText = 0xff5fa3e8u;
constexpr uint32_t OkText = 0xff86cf8fu;
constexpr uint32_t CaptionText = 0xff7f9793u;
constexpr uint32_t Gold = 0xff8dc5e1u;
constexpr uint32_t HoverEdge = 0xffc0f0ffu;
constexpr uint32_t PortraitEdge = 0xff527a8du;
constexpr uint32_t MarkerGold = 0xff86bfd8u;
constexpr uint32_t PointsText = 0xff91cfe9u;
constexpr uint32_t StatUp = 0xff9be3b9u;
constexpr uint32_t StatDown = 0xff8fa5f0u;
constexpr uint32_t TrendUp = 0xff7fd59fu;
constexpr uint32_t TrendDown = 0xff7a8feeu;
constexpr uint32_t Separator = 0x12ffffffu;
constexpr uint32_t TagFill = 0xff8ad3b7u;
constexpr uint32_t TagText = 0xff12140du;
constexpr uint32_t CardFill = 0xf712140bu;
constexpr uint32_t CardEdge = 0xff5d8da4u;
constexpr uint32_t ChevronColour = 0xff7aa2b9u;
constexpr uint32_t TitleText = 0xffa8d1e6u;
constexpr std::array<std::string_view, 5> MasteryNames = {"", Engine::trNoop("Normal"), Engine::trNoop("Expert"),
    Engine::trNoop("Master"), Engine::trNoop("Grandmaster")};

// The opacity of a skill that is no choice now, only later from a teacher.
constexpr uint32_t LaterSkillAlpha = 0x78;

// The best mastery a skill reaches: grey Normal, white Expert, turquoise Master, gold Grandmaster.
uint32_t masteryColour(SkillMastery mastery)
{
    return ClassInfoPanel::masteryColour(mastery);
}

uint32_t mixColour(uint32_t from, uint32_t to, float t)
{
    uint32_t result = 0;

    for (int shift = 0; shift < 32; shift += 8)
    {
        const float a = float((from >> shift) & 0xff);
        const float b = float((to >> shift) & 0xff);
        result |= uint32_t(std::lround(a + (b - a) * t)) << shift;
    }

    return result;
}

// The first letters of a shown name ("Dwa" of "Dwarf"), whole characters of any language.
std::string firstLetters(const std::string &text, size_t count)
{
    size_t offset = 0;

    for (size_t letter = 0; letter < count && offset < text.size(); ++letter)
    {
        Engine::Utf8::next(text, offset);
    }

    return text.substr(0, offset);
}

// Capitals of the shown (translated) text: every letter, not only ASCII ones.
std::string upperCase(const std::string &text)
{
    return Engine::Utf8::upper(text);
}

std::string joinedNames(const std::vector<std::string> &names, const std::string &separator)
{
    std::string text;

    for (const std::string &name : names)
    {
        text += (text.empty() ? "" : separator) + name;
    }

    return text;
}

bool sameSkill(const std::vector<std::string> &skills, const std::string &skill)
{
    return std::find(skills.begin(), skills.end(), skill) != skills.end();
}
} // namespace

float NewGameScreen::sheetPx(float browserPixels) const
{
    return browserPixels * BrowserToLogical * designScale();
}

MenuScreenBase::Rect NewGameScreen::sheetRect(float x, float y, float width, float height) const
{
    return canvasRect(x * BrowserToLogical, y * BrowserToLogical, width * BrowserToLogical, height * BrowserToLogical);
}

void NewGameScreen::sheetText(const Rect &rect, const std::string &text, const std::string &font, float cssPixels,
                              uint32_t color, int align)
{
    float logicalSize = cssPixels * BrowserToLogical * (font == "fondamento" ? 1.0f : FaithfulFontScale);

    // A one-line label longer than its place (a longer language) is set smaller before it is cut with an ellipsis.
    if (text.find('\n') == std::string::npos && rect.height < logicalSize * designScale() * 1.9f)
    {
        const float full = measureTextWidth(font, text, designScale() * logicalSize / std::max(1, fontHeight(font)));

        if (full > rect.width && full > 0)
        {
            logicalSize *= std::max(MinimumFit, rect.width / full);
        }
    }

    if (align > 0)
    {
        const float width =
            measureTextWidth(font, text, designScale() * logicalSize / std::max(1, fontHeight(font)));
        const float shift = std::max(0.0f, rect.width - width);
        textInRect({rect.x + shift, rect.y, rect.width - shift, rect.height}, text, font, logicalSize, color);
        return;
    }

    textInRect(rect, text, font, logicalSize, color, align == 0);
}

float NewGameScreen::voiceLineSize(float rowWidth)
{
    const float u = sheetPx(1);
    float textWidth = 0;
    float fixedWidth = 0;

    for (const auto &[english, speech] : VoiceLines)
    {
        textWidth += sheetTextWidth(Engine::tr(english), "menu_lucida", 15);
        fixedWidth += 36 * u;
    }

    return textWidth + fixedWidth <= rowWidth || textWidth <= 0
        ? 15.0f
        : std::max(15.0f * MinimumFit, 15.0f * (rowWidth - fixedWidth) / textWidth);
}

float NewGameScreen::labelButtonWidth(const std::string &text, float minimum)
{
    // Buttons set their label in Fondamento at 13.87 logical pixels: 26 of the sheet's.
    return std::max(minimum, sheetTextWidth(text, "fondamento", 26) + sheetPx(34));
}

float NewGameScreen::sheetTextWidth(const std::string &text, const std::string &font, float cssPixels)
{
    const float logicalSize = cssPixels * BrowserToLogical * (font == "fondamento" ? 1.0f : FaithfulFontScale);
    return measureTextWidth(font, text, designScale() * logicalSize / std::max(1, fontHeight(font)));
}

void NewGameScreen::glyph(const std::string &name, const Rect &rect, uint32_t color)
{
    drawTextureColor("hud_x2/menus/omenu_glyph_" + name + ".png", rect, color);
}

void NewGameScreen::horizontalGradient(const Rect &rect, uint32_t left, uint32_t right)
{
    constexpr int Strips = 16;

    for (int strip = 0; strip < Strips; ++strip)
    {
        const float x0 = std::round(rect.x + rect.width * strip / Strips);
        const float x1 = std::round(rect.x + rect.width * (strip + 1) / Strips);
        drawSolidRect({x0, rect.y, x1 - x0, rect.height}, mixColour(left, right, (strip + 0.5f) / Strips));
    }
}

void NewGameScreen::verticalGradient(const Rect &rect, uint32_t top, uint32_t bottom)
{
    constexpr int Strips = 16;

    for (int strip = 0; strip < Strips; ++strip)
    {
        const float y0 = std::round(rect.y + rect.height * strip / Strips);
        const float y1 = std::round(rect.y + rect.height * (strip + 1) / Strips);
        drawSolidRect({rect.x, y0, rect.width, y1 - y0}, mixColour(top, bottom, (strip + 0.5f) / Strips));
    }
}

std::string NewGameScreen::voiceLabel(int voiceId) const
{
    // A named voice set (MM9's personalities) by its name, the others by number.
    if (m_pGameData != nullptr && voiceId >= 0)
    {
        const std::string name = m_pGameData->characterVoiceTable().voiceSetProperty(uint32_t(voiceId), "Name");

        if (!name.empty())
        {
            return Engine::localizeRecord(name, "voice", uint32_t(voiceId), "name", "voice");
        }
    }

    return Engine::tr("Voice {number}", {{"number", voiceDisplayNumber(voiceId)}});
}

int NewGameScreen::voiceDisplayNumber(int voiceId) const
{
    if (m_pGameData != nullptr)
    {
        uint32_t owner = 0;

        for (const auto &[id, entry] : m_pGameData->characterDollTable().characters())
        {
            if (int(entry.defaultVoiceId) == voiceId && (owner == 0 || id < owner))
            {
                owner = id;
            }
        }

        if (owner != 0)
        {
            return int(owner);
        }
    }

    return voiceId + 1;
}

void NewGameScreen::openSheetPopup(SheetPopup popup)
{
    endNameEditing(true);
    m_sheetPopup = popup;
    m_popupScroll = 0;
    m_popupContentHeight = 0;
    m_tableScroll = 0;
    m_tableContentHeight = 0;
    m_hoverSkill.clear();
    m_hoverSkillSeconds = 0;
}

void NewGameScreen::drawCharacterCreation(float deltaSeconds)
{
    initializeCharacterCreationForSelectedContinent();
    loadDesign("gameplay/character_creation");
    beginDesign("CharacterCreation");
    drawDesign();
    updateNameBackspaceRepeat(deltaSeconds);
    m_frameSeconds = deltaSeconds;
    m_help = {};
    const bool wasEditing = m_state.nameEditing;

    if (m_escapePressed && !modalOpen() && m_startDialog == StartDialog::None)
    {
        m_escapePressed = false;

        if (m_sheetPopup != SheetPopup::None)
        {
            m_sheetPopup = SheetPopup::None;
        }
        else if (wasEditing)
        {
            endNameEditing(true);
        }
        else
        {
            cancelCreation();
            return;
        }
    }

    if (m_returnPressed && wasEditing)
    {
        endNameEditing(true);
    }

    // "Saved." stays until the next click.
    m_startSaved = m_startSaved && !leftMouseJustPressed();

    // The naming dialog reads its own Enter and Escape.
    if (m_startDialog == StartDialog::None)
    {
        m_returnPressed = false;
        m_escapePressed = false;
    }

    const bool input = m_sheetPopup == SheetPopup::None && m_startDialog == StartDialog::None && !modalOpen();
    drawCreationHeader();
    drawCreationRoster(input);
    drawCreationIdentity(input);
    drawCreationAttributes(input);
    drawCreationRaceCard(input);
    drawCreationSkills(input, deltaSeconds);
    drawCreationDoll(input);
    saveActivePartyState();

    if (!drawCreationFooter(input))
    {
        return;
    }

    if (input && !m_hoverSkill.empty() && (m_hoverSkillSeconds >= SkillCardDelaySeconds || rightMouseDown()))
    {
        drawCreationSkillCard(m_hoverSkillSlot, m_hoverSkill, m_hoverSkillAnchor);
    }

    drawCreationHelp();

    switch (m_sheetPopup)
    {
    case SheetPopup::Portrait:
        drawPortraitPicker();
        break;
    case SheetPopup::Voice:
        drawVoicePicker();
        break;
    case SheetPopup::Class:
        drawClassPicker();
        break;
    case SheetPopup::MasteryTable:
        drawMasteryTablePopup();
        break;
    case SheetPopup::PartyBoard:
        drawPartyBoard();
        break;
    case SheetPopup::StartingAlone:
        drawStartingAlonePopup();
        break;
    case SheetPopup::ReadyParties:
        drawReadyParties();
        break;
    case SheetPopup::None:
        break;
    }

    if (m_startDialog != StartDialog::None)
    {
        drawStartDialog();
    }

    drawConfirmation();
}

void NewGameScreen::drawCreationHeader()
{
    std::string adventure = Engine::localizeKnown(m_selectedContinent.name) + " · "
        + Engine::localize(chosenRulesetDefinition().name);
    if (m_ruleset.options.scenario != AdventureScenario::Original)
    {
        adventure += " · " + Engine::tr(adventureScenarioName(m_ruleset.options.scenario));
    }
    label("CharacterCreationContinent", adventure);
    size_t ready = 0;

    for (size_t slotIndex = 0; slotIndex < m_partySize; ++slotIndex)
    {
        ready += stateComplete(slotIndex == m_activePartySlot ? m_state : m_partyStates[slotIndex]) ? 1 : 0;
    }

    std::string summary;

    if (m_pGameData != nullptr && !isGodLichSelected())
    {
        const CreationPartyCoverage coverage = ruledPartyCoverage(creationPartyMembers());
        summary = Engine::tr("Party covers {covered} of {reachable} reachable skills · {grandmaster} to Grandmaster",
                             {{"covered", coverage.covered}, {"reachable", coverage.reachable},
                              {"grandmaster", coverage.grandmaster}})
            + " · ";
    }

    label("CharacterCreationPartySummary",
          summary + Engine::tr("{size} / 6 adventurers · {ready} ready", {{"size", m_partySize}, {"ready", ready}}));
}

void NewGameScreen::drawCreationRoster(bool input)
{
    const Rect roster = designRect("CharacterCreationRoster");
    const float u = sheetPx(1);
    const bool godLich = isGodLichSelected();
    // Up to four adventurers have tall cards; five and six have lower ones, so that six, or five and the button that
    // adds the sixth, fit the column (694 high).
    const bool lowCards = m_partySize > 4;
    const float pitch = lowCards ? 116.0f : 137.0f;
    const float cardHeight = lowCards ? 110.0f : 130.0f;
    const float portraitWidth = lowCards ? 69.0f : 82.0f;

    for (size_t slotIndex = 0; slotIndex < m_partySize && slotIndex < m_partyStates.size(); ++slotIndex)
    {
        const CreationState &state = slotIndex == m_activePartySlot ? m_state : m_partyStates[slotIndex];
        const bool selected = slotIndex == m_activePartySlot;
        const Rect card{roster.x, roster.y + slotIndex * pitch * u, roster.width, cardHeight * u};
        const Rect portrait{card.x + 7 * u, card.y + 7 * u, portraitWidth * u, (cardHeight - 14) * u};
        const Hotspot cardInput = hotspot("card-" + std::to_string(slotIndex), card, input);
        skin(selected ? "save_row_selected" : "save_row", card, true);

        if (cardInput.hovered && !selected)
        {
            outline(card, 0xff6a8a9au);
        }

        drawSolidRect(portrait, 0xff10110au);

        if (const CharacterDollEntry *pEntry = characterEntryForState(state); pEntry != nullptr && !state.lostPortrait)
        {
            drawTexture(portraitTextureNameForEntry(*pEntry), portrait);
        }

        outline(portrait, state.lostPortrait ? WarnText : PortraitEdge);

        // The selected adventurer's portrait opens the portrait grid.
        const bool portraitHover = selected && input && !godLich && pointerInside(portrait);

        if (portraitHover)
        {
            const Rect bar{portrait.x, portrait.y + portrait.height - 17 * u, portrait.width, 17 * u};
            drawSolidRect(bar, 0xcc0e100bu);
            sheetText(bar, Engine::tr("change"), "menu_lucida", 13, NameText, 0);
        }

        const float textX = card.x + (portraitWidth + 15) * u;
        const float textWidth = card.x + card.width - textX - 30 * u;
        sheetText({textX, card.y + (lowCards ? 4 : 7) * u, textWidth, 26 * u}, state.name, "menu_arrus", 20, NameText);
        const std::string className = classNameForState(state);

        if (state.lostClassName.empty())
        {
            drawTexture(classIconTextureName(className), {textX, card.y + (lowCards ? 30 : 36) * u, 20 * u, 20 * u});
            sheetText({textX + 24 * u, card.y + (lowCards ? 28 : 34) * u, textWidth + 4 * u, 24 * u},
                      Engine::localize(displayClassName(className), "class"), "fondamento", 17, ClassText);
        }
        else
        {
            sheetText({textX, card.y + (lowCards ? 28 : 34) * u, textWidth + 28 * u, 24 * u},
                      Engine::tr("was {class}",
                          {{"class", Engine::localize(displayClassName(state.lostClassName), "class")}}),
                      "fondamento", 17, RaceText);
        }

        const CharacterDollEntry *pEntry = characterEntryForState(state);
        const bool female = pEntry != nullptr && pEntry->defaultSex == 1;
        sheetText({textX, card.y + (lowCards ? 52 : 60) * u, card.x + card.width - textX - 6 * u, 18 * u},
                  raceDisplayName(candidateForState(state).raceName) + " · "
                      + (female ? Engine::tr("female") : Engine::tr("male")),
                  "menu_lucida", 13, RaceText);

        const int pool = bonusPoolForState(state);
        const size_t required = requiredSkillCount(state);
        const size_t skillsLeft = required - std::min(required, state.selectedOptionalSkills.size());
        const Rect status{textX, card.y + (lowCards ? 72 : 90) * u, card.x + card.width - textX - 6 * u, 34 * u};

        if (stateComplete(state))
        {
            glyph("check", {textX, status.y + status.height / 2 - 6 * u, 12 * u, 12 * u}, OkText);
            sheetText({textX + 16 * u, status.y, status.width - 16 * u, status.height}, Engine::tr("ready"),
                      "menu_lucida", 13, OkText);
        }
        else
        {
            std::vector<std::string> parts;

            if (pool > 0)
            {
                parts.push_back(Engine::tr("{points} pts", {{"points", pool}}));
            }

            if (skillsLeft > 0)
            {
                parts.push_back(Engine::trn("{count} skill", "{count} skills", skillsLeft, {{"count", skillsLeft}}));
            }

            sheetText(status,
                      state.lostPortrait ? Engine::tr("choose a portrait")
                      : !state.lostClassName.empty() ? Engine::tr("choose a class")
                      : parts.empty() ? Engine::tr("needs a name")
                                    : Engine::tr("{left} to go", {{"left", joinedNames(parts, " · ")}}),
                      "menu_lucida", 13, WarnText);
        }

        if (selected)
        {
            glyph("play", {card.x + card.width + 1 * u, card.y + card.height / 2 - 9 * u, 10 * u, 18 * u}, Gold);
        }

        // The corner minus removes this adventurer.
        if (m_partySize > 1 && !godLich)
        {
            const Rect remove{card.x + card.width - 28 * u, card.y + 4 * u, 24 * u, 24 * u};
            const Hotspot removeInput = hotspot("remove-" + std::to_string(slotIndex), remove, input);
            drawSolidRect(remove, 0xe614160eu);
            outline(remove, removeInput.hovered ? 0xff7582eeu : 0xff4a5a5bu);
            glyph("minus", {remove.x + 5 * u, remove.y + 5 * u, 14 * u, 14 * u},
                  removeInput.hovered ? 0xff7582eeu : 0xff9ab0b8u);

            if (removeInput.activated)
            {
                removePartySlotAt(slotIndex);
                return;
            }
        }

        if (cardInput.activated)
        {
            if (selected && !godLich && pointerInside(portrait))
            {
                openSheetPopup(SheetPopup::Portrait);
            }
            else
            {
                switchActivePartySlot(slotIndex);
            }

            return;
        }
    }

    // How a party of one starts: the rows are one choice, and only an open party can add adventurers.
    const bool alone = m_partySize == 1 && !godLich;
    if (!alone || (m_aloneStyle == AloneStyle::LoneHero && m_ruleset.id != MawRulesetId))
    {
        setAloneStyle(AloneStyle::OpenParty);
    }

    if (m_partySize < Party::MaxMembers && !godLich)
    {
        const bool open = m_aloneStyle == AloneStyle::OpenParty;
        const Rect add{roster.x, roster.y + m_partySize * pitch * u, roster.width, 70 * u};
        const Hotspot addInput = hotspot("add-adventurer", add, input && open);
        skin("save_row", add, true);
        outline(add, addInput.hovered ? Gold : 0xff4a5649u);
        sheetText(add, Engine::tr("+ Add adventurer"), "fondamento", 22,
                  !open ? 0xff4e5d61u : addInput.hovered ? HoverEdge : 0xff93aeb6u, 0);

        if (addInput.activated)
        {
            addPartySlot();
            return;
        }
    }

    if (alone)
    {
        drawAloneStyles(roster, roster.y + 220 * u, input);
    }
}

bool NewGameScreen::drawAloneStyles(const Rect &roster, float top, bool input)
{
    struct Row
    {
        AloneStyle style;
        const char *pId;
        std::string name;
        std::string text;
        const char *pEmblem;
    };

    const bool maw = m_ruleset.id == MawRulesetId;
    std::vector<Row> rows = {
        {AloneStyle::OpenParty, "alone-open", Engine::tr("Open party"), Engine::tr("Recruit companions on the way."),
            nullptr},
        {AloneStyle::SoloRun, "solo-run", Engine::tr("Solo run"),
            maw ? Engine::tr("First person, action bar and talents. No companions.")
                : Engine::tr("First person with an action bar. No companions."),
            AloneEmblems::SoloRun}};

    if (maw)
    {
        rows.push_back({AloneStyle::LoneHero, "alone-lone-hero", Engine::tr("Lone hero"),
            Engine::tr("MAW challenge in first person: double base HP and SP, a fifth of the XP. No companions."),
            AloneEmblems::LoneHero});
    }

    const float u = sheetPx(1);
    const float textSize = 13 * BrowserToLogical * FaithfulFontScale;
    sheetText({roster.x, top, roster.width, 20 * u}, Engine::tr("Starting alone"), "menu_lucida", 12, CaptionText);
    float y = top + 21 * u;

    for (const Row &row : rows)
    {
        // As tall as its text needs, in any language.
        const bool chosen = m_aloneStyle == row.style;
        const float textWidth = roster.width - 44 * u;
        const float textHeight = textBlockHeight(row.text, "menu_lucida", textSize, textWidth);
        const Rect rect{roster.x, y, roster.width, 32 * u + textHeight + 9 * u};
        const Hotspot rowInput = hotspot(row.pId, rect, input);
        skin(chosen ? "save_row_selected" : "save_row", rect, true);
        outline(rect, rowInput.hovered || chosen ? Gold : 0xff4a5649u);
        glyph(chosen ? "dot" : "ring", {rect.x + 12 * u, rect.y + 11 * u, 16 * u, 16 * u}, chosen ? Gold : 0xff9ab0b8u);
        const float emblem = row.pEmblem != nullptr ? 28 * u : 0.0f;
        sheetText({rect.x + 37 * u, rect.y + 5 * u, textWidth - emblem, 26 * u}, row.name, "fondamento", 21,
                  rowInput.hovered || chosen ? HoverEdge : 0xffd8e6ecu);

        if (row.pEmblem != nullptr)
        {
            drawTexture(row.pEmblem, {rect.x + rect.width - 35 * u, rect.y + 4 * u, emblem, emblem});
        }

        textInRect({rect.x + 37 * u, rect.y + 32 * u, textWidth, textHeight}, row.text, "menu_lucida", textSize,
                   0xffa2bec6u);
        y += rect.height + 7 * u;

        if (rowInput.activated)
        {
            setAloneStyle(row.style);
            return true;
        }
    }

    if (button("alone-compare", {roster.x, y + 4 * u, roster.width, 36 * u}, Engine::tr("Compare"), "button_small",
            input))
    {
        openSheetPopup(SheetPopup::StartingAlone);
        return true;
    }

    return false;
}

void NewGameScreen::drawStartingAlonePopup()
{
    const bool maw = m_ruleset.id == MawRulesetId;
    const size_t columns = maw ? 3 : 2;
    constexpr float LabelWidth = 170;
    constexpr float ColumnWidth = 250;
    const float width = 88 + LabelWidth + ColumnWidth * columns;
    const float x = (1600 - width) / 2;
    constexpr float Y = 130;
    const float H = maw ? 540.0f : 360.0f;

    if (!drawPopupFrame(Engine::tr("Starting alone"), x, Y, width, H))
    {
        return;
    }

    enum class Tone
    {
        Plain,
        Gain,
        Cost
    };
    struct Cell
    {
        std::string text;
        Tone tone = Tone::Plain;
    };
    struct Row
    {
        std::string name;
        std::array<Cell, 3> cells;
    };

    const std::string none = Engine::tr("None");
    const std::string normal = Engine::trc("starting alone", "Normal");
    const std::string firstPerson = Engine::tr("First person, action bar");
    std::vector<Row> rows = {
        {Engine::tr("Companions"), {{{Engine::tr("Recruit any time")}, {none}, {none}}}},
        {Engine::tr("View"),
            {{{Engine::tr("Classic party view")}, {firstPerson, Tone::Gain}, {firstPerson, Tone::Gain}}}}};

    if (maw)
    {
        rows.push_back({Engine::tr("Talents"), {{{none}, {Engine::tr("Yes"), Tone::Gain}, {none}}}});
        rows.push_back({Engine::tr("Base HP and SP"), {{{normal}, {normal}, {Engine::tr("Double"), Tone::Gain}}}});
        rows.push_back({Engine::tr("Training points"), {{{normal}, {normal}, {Engine::tr("Double"), Tone::Gain}}}});
        rows.push_back({Engine::tr("Recovery time"), {{{normal}, {"85 %", Tone::Gain}, {"70 %", Tone::Gain}}}});
        rows.push_back({Engine::tr("Experience"), {{{Engine::tr("Full, split as the party grows")},
            {Engine::trc("starting alone", "Full")}, {Engine::tr("A fifth, as in a party of five"), Tone::Cost}}}});
    }

    rows.push_back({Engine::tr("Later"), {{{maw ? Engine::tr("Can become a solo run while alone")
                                                : Engine::tr("Stays an open party")},
        {Engine::tr("Stays a solo run")}, {Engine::tr("Can become a solo run")}}}});

    const float u = sheetPx(1);
    const float textSize = 16 * BrowserToLogical * FaithfulFontScale;
    const Rect table = sheetRect(x + 44, Y + 92, width - 88, H - 130);
    const std::array<std::string, 3> names = {
        Engine::tr("Open party"), Engine::tr("Solo run"), Engine::tr("Lone hero")};
    const std::array<const char *, 3> emblems = {nullptr, AloneEmblems::SoloRun, AloneEmblems::LoneHero};
    drawSolidRect({table.x + (LabelWidth + ColumnWidth * float(m_aloneStyle)) * u, table.y, ColumnWidth * u,
                   table.height}, 0x3048768au);
    const auto cellX = [&](size_t column) { return table.x + (LabelWidth + ColumnWidth * column + 12) * u; };

    for (size_t column = 0; column < columns; ++column)
    {
        const float emblem = emblems[column] != nullptr ? 36 * u : 0.0f;
        if (emblems[column] != nullptr)
        {
            drawTexture(emblems[column], {cellX(column), table.y + 5 * u, 28 * u, 28 * u});
        }
        sheetText({cellX(column) + emblem, table.y + 5 * u, (ColumnWidth - 20) * u - emblem, 30 * u}, names[column],
                  "fondamento", 23, TitleText);
    }

    float y = table.y + 42 * u;

    for (const Row &row : rows)
    {
        float height = textBlockHeight(row.name, "menu_lucida", textSize, (LabelWidth - 12) * u);
        for (size_t column = 0; column < columns; ++column)
        {
            height = std::max(height, textBlockHeight(row.cells[column].text, "menu_lucida", textSize,
                                                      (ColumnWidth - 20) * u));
        }

        drawSolidRect({table.x, y, table.width, std::max(1.0f, designScale() * 0.5f)}, Separator);
        const float top = y + 8 * u;
        textInRect({table.x, top, (LabelWidth - 12) * u, height}, row.name, "menu_lucida", textSize, CaptionText);

        for (size_t column = 0; column < columns; ++column)
        {
            const Cell &cell = row.cells[column];
            textInRect({cellX(column), top, (ColumnWidth - 20) * u, height}, cell.text, "menu_lucida", textSize,
                       cell.tone == Tone::Gain ? GameplayUiSkin::Bonus
                       : cell.tone == Tone::Cost ? GameplayUiSkin::Penalty : 0xffb5cfd9u);
        }

        y = top + height + 8 * u;
    }
}

void NewGameScreen::drawCreationIdentity(bool input)
{
    const float u = sheetPx(1);
    const bool godLich = isGodLichSelected();
    const Rect nameRect = designRect("CharacterCreationNameField");

    if (m_state.nameEditing && (keyPressed(SDL_SCANCODE_TAB) || (leftMouseJustPressed() && !pointerInside(nameRect))))
    {
        endNameEditing(true);
    }

    if (button("name", nameRect, "", "text_field", input && !godLich))
    {
        beginNameEditing();
    }

    sheetText({nameRect.x + 10 * u, nameRect.y, nameRect.width - 20 * u, nameRect.height},
              m_state.nameEditing ? m_state.nameEditBuffer + "_" : m_state.name, "menu_arrus", 23, NameText);
    setTextEditing(m_state.nameEditing || m_startDialog != StartDialog::None);

    const Rect classRect = designRect("CharacterCreationClassValue");
    const bool classEnabled = input && !godLich && !selectedCandidate().availableClassIds.empty();

    if (button("class", classRect, "", "button_quiet", classEnabled))
    {
        m_classPreviewId = m_state.selectedClassId;
        openSheetPopup(SheetPopup::Class);
    }

    if (m_state.lostClassName.empty())
    {
        drawTexture(classIconTextureName(selectedClassName()),
                    {classRect.x + 10 * u, classRect.y + (classRect.height - 34 * u) / 2, 34 * u, 34 * u});
        sheetText({classRect.x + 54 * u, classRect.y, classRect.width - 90 * u, classRect.height},
                  Engine::localize(displayClassName(selectedClassName()), "class"), "fondamento", 27,
                  pointerInside(classRect) && classEnabled
                      ? HoverEdge : 0xffa6d5ecu);
    }
    else
    {
        outline(classRect, WarnText);
        sheetText({classRect.x + 14 * u, classRect.y, classRect.width - 50 * u, classRect.height},
                  Engine::tr("Choose a class"), "fondamento", 27, WarnText);
    }

    drawTextureColor("hud_x2/menus/omenu_chevron_down.png",
                     {classRect.x + classRect.width - 28 * u, classRect.y + classRect.height / 2 - 5 * u, 15 * u,
                      10 * u}, ChevronColour);

    if (rightMouseDown() && input && pointerInside(classRect) && m_pGameData != nullptr
        && m_state.lostClassName.empty())
    {
        if (const ClassInspectEntry *pHelp = m_pGameData->characterInspectTable().getClass(selectedClassName()))
        {
            m_help.title = Engine::localize(pHelp->name);
            m_help.body = Engine::localize(pHelp->description);
            m_help.anchor = classRect;

            if (creationRules().classes.showsCreationSkillMatrix())
            {
                m_help.lines = creationSkillMatrixLines(buildCharacter());
            }
        }
    }

    // The voice card: the title opens the voice picker, the lines play the voice.
    const Rect voice = designRect("CharacterCreationVoiceCard");
    drawSolidRect(voice, 0xff171910u);
    outline(voice, 0xff4d5b53u);
    const Rect title{voice.x + 8 * u, voice.y + 5 * u, voice.width - 16 * u, 30 * u};
    const Hotspot titleInput = hotspot("voice", title, input && !godLich);
    sheetText({title.x + 2 * u, title.y, title.width - 30 * u, title.height},
              voiceLabel(m_state.selectedVoiceId), "fondamento", 22,
              titleInput.hovered ? HoverEdge : 0xffa3d3eau);
    drawTextureColor("hud_x2/menus/omenu_chevron_down.png",
                     {title.x + title.width - 22 * u, title.y + title.height / 2 - 5 * u, 15 * u, 10 * u},
                     titleInput.hovered ? HoverEdge : ChevronColour);

    if (titleInput.activated)
    {
        openSheetPopup(SheetPopup::Voice);
    }

    float x = voice.x + 10 * u;
    const float lineSize = voiceLineSize(voice.width - 20 * u);

    for (const auto &[english, speech] : VoiceLines)
    {
        const std::string text = Engine::tr(english);
        const float width = sheetTextWidth(text, "menu_lucida", lineSize) + 30 * u;
        const Rect line{x, voice.y + 42 * u, width, 30 * u};
        const Hotspot lineInput = hotspot("line-" + std::string(english), line, input);
        drawSolidRect(line, 0xff1b1d12u);
        outline(line, lineInput.hovered ? PointsText : 0xff50615au);
        glyph("play", {line.x + 7 * u, line.y + line.height / 2 - 5 * u, 9 * u, 10 * u}, 0xff84bdd6u);
        sheetText({line.x + 20 * u, line.y, width - 24 * u, line.height}, text, "menu_lucida", lineSize,
                  lineInput.hovered ? HoverEdge : 0xffb5cfd9u);

        if (lineInput.activated)
        {
            playCreationVoiceLine(m_state.selectedVoiceId, speech);
        }

        x += width + 6 * u;
    }
}

void NewGameScreen::drawCreationAttributes(bool input)
{
    const float u = sheetPx(1);
    const Rect area = designRect("CharacterCreationAttributes");
    const bool godLich = isGodLichSelected();
    const int pool = currentBonusPool();
    sheetText({area.x, area.y, area.width, 22 * u},
              godLich ? Engine::tr("Preset")
                      : Engine::trn("{count} bonus point left", "{count} bonus points left",
                                    uint64_t(std::max(0, pool)), {{"count", pool}}),
              "menu_lucida", 18, pool == 0 || godLich ? OkText : PointsText, 1);
    const std::array<RaceStatLine, CreationStatCount> lines = raceStatLinesForState(m_state);
    const Character preset = godLich ? buildCharacter() : Character{};

    for (size_t index = 0; index < CreationStatCount; ++index)
    {
        const Rect row{area.x, area.y + (22 + index * 34) * u, area.width, 34 * u};
        const Rect plus{row.x + row.width - 44 * u, row.y + 1.5f * u, 44 * u, 31 * u};
        const Rect value{plus.x - 46 * u, row.y, 40 * u, row.height};
        const Rect minus{value.x - 50 * u, plus.y, 44 * u, 31 * u};
        const Rect trend{minus.x - 20 * u, row.y + row.height / 2 - 6 * u, 12 * u, 12 * u};
        const Rect name{row.x, row.y, trend.x - row.x - 4 * u, row.height};
        sheetText(name, Engine::tr(creationStatNames()[index]), "menu_arrus", 21, Ivory);

        if (raceStatTrend(lines[index]) > 0)
        {
            glyph("up", trend, TrendUp);
        }
        else if (raceStatTrend(lines[index]) < 0)
        {
            glyph("down", trend, TrendDown);
        }

        const int current = m_state.currentStats[index];
        const int base = m_state.baseStats[index];
        const std::array<uint32_t, 7> presetValues = {preset.might, preset.intellect, preset.personality,
                                                      preset.endurance, preset.accuracy, preset.speed, preset.luck};
        sheetText(value, std::to_string(godLich ? int(presetValues[index]) : current), "menu_arrus", 23,
                  current > base ? StatUp : current < base ? StatDown : Ivory, 0);

        if (button("dec-" + std::to_string(index), minus, "", "button_square", input && !godLich))
        {
            tryDecreaseStat(StatId(index));
        }

        sheetText(minus, "-", "menu_arrus", 24, input && !godLich ? Ivory : 0xff6b777au, 0);

        if (button("inc-" + std::to_string(index), plus, "", "button_square", input && !godLich && pool > 0))
        {
            tryIncreaseStat(StatId(index));
        }

        sheetText(plus, "+", "menu_arrus", 24, input && !godLich && pool > 0 ? Ivory : 0xff6b777au, 0);

        if (rightMouseDown() && input && pointerInside(name) && m_pGameData != nullptr)
        {
            if (const StatInspectEntry *pHelp =
                    m_pGameData->characterInspectTable().getStat(creationStatNames()[index]))
            {
                m_help.title = Engine::localize(pHelp->name);
                m_help.body = Engine::localize(pHelp->description);
                m_help.anchor = name;
                m_help.lines.emplace_back(
                    Engine::tr("{race}: {base}, {trend}, max {maximum}",
                               {{"race", raceDisplayName(selectedCandidate().raceName)},
                                {"base", lines[index].base}, {"trend", raceStatTrendText(lines[index])},
                                {"maximum", lines[index].maximum}}),
                    GameplayUiSkin::Low);
            }
        }
    }
}

void NewGameScreen::drawCreationRaceCard(bool input)
{
    if (m_pGameData == nullptr)
    {
        return;
    }

    const float u = sheetPx(1);
    const Rect card = designRect("CharacterCreationRaceCard");
    verticalGradient(card, 0xe01c2a1bu, 0xe014170fu);
    outline(card, 0xff4c6b5du);
    const Character character = buildCharacter();
    const std::string raceName = m_pGameData->mergedCharacterSelectionTable().raceNameForId(character.raceId).value_or(
        selectedCandidate().raceName);
    sheetText({card.x + 12 * u, card.y + 4 * u, card.width - 24 * u, 32 * u}, raceDisplayName(raceName),
              "fondamento", 26,
              0xffb7e7d9u);
    const std::vector<RaceCardLine> lines =
        raceCardLines(raceStatLinesForState(m_state), creationStatNames(),
                      m_pGameData->mergedRaceSkillTable().overrides(), character.raceId,
                      m_pGameData->classSkillTable(), creationRules().classes.raceNotes(character));
    const float textSize = 14 * BrowserToLogical * FaithfulFontScale;

    if (m_raceCardRaceId != character.raceId)
    {
        m_raceCardRaceId = character.raceId;
        m_raceCardScroll = 0;
    }

    // The lines below the race name; a race with more rules than fit scrolls them, and the text then leaves room
    // for the scrollbar.
    const Rect viewport{card.x + 1 * u, card.y + 38 * u, card.width - 2 * u, card.height - 39 * u};
    const auto contentHeight = [&](float textWidth)
    {
        float height = 0;

        for (const RaceCardLine &line : lines)
        {
            height += 8 * u + textBlockHeight(line.text, "menu_lucida", textSize, textWidth);
        }

        return height;
    };
    float textWidth = card.width - 44 * u;
    const bool scrolls = contentHeight(textWidth) > viewport.height;

    if (scrolls)
    {
        textWidth -= 12 * designScale();
    }

    scrollViewport(viewport, contentHeight(textWidth) / designScale(), m_raceCardScroll, 30, input);
    const float ruleWidth = card.width - 24 * u - (scrolls ? 12 * designScale() : 0);
    float y = viewport.y - m_raceCardScroll * designScale();
    setDesignClip(viewport);

    for (const RaceCardLine &line : lines)
    {
        const float height = textBlockHeight(line.text, "menu_lucida", textSize, textWidth);
        drawSolidRect({card.x + 12 * u, y, ruleWidth, std::max(1.0f, designScale() * 0.5f)}, Separator);
        y += 4 * u;
        uint32_t color = 0xff6c766fu;
        const Rect mark{card.x + 13 * u, y + 1 * u, 12 * u, 12 * u};

        switch (line.kind)
        {
        case RaceCardLine::Kind::Even:
            sheetText({mark.x, y, 14 * u, 14 * u}, "=", "menu_lucida", 14, color, 0);
            break;
        case RaceCardLine::Kind::Strong:
            color = 0xff87dca8u;
            glyph("up", mark, color);
            break;
        case RaceCardLine::Kind::Weak:
            color = 0xff8ba0f0u;
            glyph("down", mark, color);
            break;
        case RaceCardLine::Kind::Skill:
            color = 0xff8ad3b7u;
            glyph("star", mark, color);
            break;
        case RaceCardLine::Kind::Note:
            color = 0xffe0cf9fu;
            glyph("spark", mark, color);
            break;
        }

        textInRect({card.x + 32 * u, y, textWidth, height}, line.text, "menu_lucida", textSize, color);
        y += height + 4 * u;
    }

    setDesignClip(std::nullopt);
}

void NewGameScreen::drawCreationSkills(bool input, float deltaSeconds)
{
    const float u = sheetPx(1);
    const Rect panel = designRect("CharacterCreationSkills");
    skin("world_card", panel, true);
    const bool godLich = isGodLichSelected();

    // Header: the title again over the panel, picks, the legend and the two tables.
    label("CharacterCreationSkillsTitle", Engine::tr("Skills"));
    const Rect title = designRect("CharacterCreationSkillsTitle");

    if (!m_state.lostClassName.empty())
    {
        m_hoverSkill.clear();
        m_hoverSkillSeconds = 0;
        sheetText(panel, Engine::tr("The skills come with the class."), "menu_lucida", 16, RaceText, 0);
        return;
    }

    float x = title.x + sheetTextWidth(Engine::tr("Skills"), "fondamento", 25) + 12 * u;
    const size_t required = requiredSkillCount(m_state);

    if (!godLich)
    {
        const std::string picks = required == 0 ? Engine::tr("no choices")
            : Engine::tr("{picked} of {required} picked",
                         {{"picked", m_state.selectedOptionalSkills.size()}, {"required", required}});
        const bool done = m_state.selectedOptionalSkills.size() >= required;
        sheetText({x, title.y, 120 * u, title.height}, picks, "menu_lucida", 15, done ? OkText : PointsText);
        x += sheetTextWidth(picks, "menu_lucida", 15) + 16 * u;
        // The legend: what the marks mean and the mastery colours, set smaller when a longer language would run it
        // under the buttons at the panel's right.
        struct LegendItem
        {
            const char *pGlyph = nullptr;
            std::string text;
            uint32_t color = 0;
        };
        std::vector<LegendItem> items = {{"diamond", Engine::tr("starting"), 0xff9aa9a9u},
                                         {"ring", Engine::tr("can pick"), 0xff9aa9a9u}};

        for (size_t level = 1; level < MasteryNames.size(); ++level)
        {
            items.push_back({nullptr, Engine::tr(MasteryNames[level]), masteryColour(SkillMastery(level))});
        }

        float textWidth = 0;
        float fixedWidth = 0;

        for (const LegendItem &item : items)
        {
            textWidth += sheetTextWidth(item.text, "menu_lucida", 13);
            fixedWidth += (item.pGlyph != nullptr ? 13 * u : 0) + 9 * u;
        }

        const float available = designRect("CharacterCreationMasteryTableButton").x - 8 * u - x;
        const float size = textWidth + fixedWidth <= available || textWidth <= 0
            ? 13.0f
            : std::max(13.0f * 0.5f, 13.0f * (available - fixedWidth) / textWidth);

        for (const LegendItem &item : items)
        {
            if (item.pGlyph != nullptr)
            {
                glyph(item.pGlyph, {x, title.y + title.height / 2 - 5 * u, 10 * u, 10 * u}, MarkerGold);
                x += 13 * u;
            }

            const float width = sheetTextWidth(item.text, "menu_lucida", size);
            sheetText({x, title.y, width + 2 * u, title.height}, item.text, "menu_lucida", size, item.color);
            x += width + 9 * u;
        }
    }

    if (action("CharacterCreationMasteryTableButton", input && !godLich))
    {
        openSheetPopup(SheetPopup::MasteryTable);
    }

    if (action("CharacterCreationPartyBoardButton", input && !godLich))
    {
        openSheetPopup(SheetPopup::PartyBoard);
    }

    const Rect list{panel.x + 12 * u, panel.y + 44 * u, panel.width - 24 * u, 368 * u};

    if (godLich)
    {
        sheetText(list,
                  Engine::tr("All skills - Grandmaster\n"
                             "Every skill is granted at level 200 and all spells are learned."),
                  "menu_lucida", 16, Ivory, 0);
        m_hoverSkill.clear();
        return;
    }

    if (m_pGameData == nullptr)
    {
        return;
    }

    // The skills this class line can learn, grouped; a group header stays with its first skill.
    struct Item
    {
        std::string text;
        bool header = false;
        CreationSkillState state = CreationSkillState::Never;
        CreationSkillReach reach;
    };
    std::vector<Item> items;
    size_t rowCount = 0;
    const ClassSkillTable &table = m_pGameData->classSkillTable();
    const std::string className = selectedClassName();
    const uint32_t raceId = selectedCandidate().raceId;

    for (const CreationSkillGroup &group : creationSkillGroups())
    {
        bool headerAdded = false;

        for (const std::string &skill : group.skills)
        {
            const CreationSkillReach reach = ruledSkillReach(className, raceId, skill);
            const CreationSkillState state = creationSkillState(
                m_state.defaultSkills, m_state.optionalSkills, m_state.selectedOptionalSkills, reach, skill);

            if (state == CreationSkillState::Never)
            {
                continue;
            }

            if (!headerAdded)
            {
                items.push_back({upperCase(Engine::tr(group.title)), true});
                headerAdded = true;
            }

            items.push_back({skill, false, state, reach});
            ++rowCount;
        }
    }

    // Rows tighten for long lists (up to 37 skills in MAW) so three columns always fit.
    const float rowHeight = rowCount > 30 ? 25 : rowCount > 25 ? 28 : 34;
    const float headerHeight = rowCount > 30 ? 18 : 20;
    const float fontSize = rowCount > 30 ? 16.5f : rowCount > 25 ? 17.5f : 19;
    const float columnGap = 16;
    const float columnWidth = (list.width / u - 2 * columnGap) / 3;
    const auto height = [&](const Item &item)
    {
        return item.header ? headerHeight : rowHeight;
    };
    float total = 0;

    for (const Item &item : items)
    {
        total += height(item);
    }

    // The shortest column height that fits the list in three columns.
    std::vector<int> columnOf(items.size(), 0);

    for (float target = std::ceil(total / 3);; target += 1)
    {
        int column = 0;
        float y = 0;

        for (size_t index = 0; index < items.size(); ++index)
        {
            const float need = height(items[index]) + (items[index].header ? rowHeight : 0);

            if (y > 0 && y + need > target)
            {
                ++column;
                y = 0;
            }

            columnOf[index] = column;
            y += height(items[index]);
        }

        if (column < 3 || target > list.height / u)
        {
            break;
        }
    }

    std::array<float, 3> columnY = {0, 0, 0};
    std::string hovered;
    Rect hoveredRect;

    for (size_t index = 0; index < items.size(); ++index)
    {
        const Item &item = items[index];
        const int column = std::min(columnOf[index], 2);
        const Rect rect{list.x + column * (columnWidth + columnGap) * u, list.y + columnY[size_t(column)] * u,
                        columnWidth * u, height(item) * u};
        columnY[size_t(column)] += height(item);

        if (item.header)
        {
            sheetText({rect.x, rect.y, rect.width, rect.height - 2 * u}, item.text, "menu_lucida", 12, CaptionText);
            drawSolidRect({rect.x, rect.y + rect.height - 1 * u, rect.width, std::max(1.0f, designScale() * 0.5f)},
                          0x1affffffu);
            continue;
        }

        const Rect row{rect.x, rect.y + 1 * u, rect.width, rect.height - 2 * u};
        const Hotspot rowInput = hotspot("skill-" + item.text, row, input);

        switch (item.state)
        {
        case CreationSkillState::Fixed:
            skin("assigned_skill", row, true);
            glyph("diamond", {row.x + 8 * u, row.y + row.height / 2 - 6 * u, 12 * u, 12 * u}, MarkerGold);
            break;
        case CreationSkillState::Chosen:
            skin("skill_selected", row, true);
            glyph("check", {row.x + 7 * u, row.y + row.height / 2 - 7 * u, 14 * u, 14 * u}, MarkerGold);
            break;
        case CreationSkillState::Option:
            skin("skill", row, true);
            glyph("ring", {row.x + 8 * u, row.y + row.height / 2 - 6 * u, 12 * u, 12 * u}, MarkerGold);
            break;
        case CreationSkillState::Later:
        case CreationSkillState::Never:
            drawSolidRect({row.x, row.y + row.height, row.width, std::max(1.0f, designScale() * 0.5f)}, 0x0bffffffu);
            break;
        }

        if (rowInput.hovered
            && (item.state == CreationSkillState::Option || item.state == CreationSkillState::Chosen))
        {
            outline(row, HoverEdge);
        }

        const std::string name = Engine::localize(displaySkillName(item.text));
        const float nameX = row.x + 28 * u;
        const float tagWidth = creationRaceChangesSkill(table, className, raceId, item.text) ? 38 * u : 0;
        // A skill a teacher can teach later is not a choice now: faded, keeping its mastery colour (user,
        // 2026-11-02).
        const auto faded = [&item](uint32_t colour)
        {
            return item.state == CreationSkillState::Later ? (colour & 0x00ffffffu) | (LaterSkillAlpha << 24) : colour;
        };
        sheetText({nameX, row.y, row.width - 34 * u - tagWidth, row.height}, name, "menu_arrus", fontSize,
                  faded(masteryColour(item.reach.best)));

        if (tagWidth > 0)
        {
            const std::string tag = firstLetters(raceDisplayName(selectedCandidate().raceName), 3);
            const float tagX = std::min(nameX + sheetTextWidth(name, "menu_arrus", fontSize) + 5 * u,
                                        row.x + row.width - tagWidth);
            const Rect tagRect{tagX, row.y + row.height / 2 - 8 * u, 33 * u, 16 * u};
            drawSolidRect(tagRect, faded(TagFill));
            sheetText(tagRect, tag, "menu_lucida", 12, faded(TagText), 0);
        }

        if (rowInput.hovered)
        {
            hovered = item.text;
            hoveredRect = row;
        }

        if (rowInput.activated)
        {
            switch (item.state)
            {
            case CreationSkillState::Option:
            case CreationSkillState::Chosen:
                tryToggleOptionalSkill(item.text);
                break;
            case CreationSkillState::Fixed:
                m_state.statusMessage =
                    Engine::tr("{skill} is a starting skill of the {class}.",
                               {{"skill", name}, {"class", Engine::localize(displayClassName(className), "class")}});
                break;
            case CreationSkillState::Later:
                m_state.statusMessage = item.reach.now > SkillMastery::None
                    ? Engine::tr("{skill} is not a starting choice; a teacher can teach it later.", {{"skill", name}})
                    : Engine::tr("{skill} opens after a promotion.", {{"skill", name}});
                break;
            case CreationSkillState::Never:
                break;
            }
        }
    }

    // A popup (the party board) owns the hover state while it is open.
    if (!input)
    {
        return;
    }

    if (hovered != m_hoverSkill || m_hoverSkillSlot != m_activePartySlot)
    {
        m_hoverSkill = hovered;
        m_hoverSkillSlot = m_activePartySlot;
        m_hoverSkillSeconds = 0;
    }
    else
    {
        m_hoverSkillSeconds += deltaSeconds;
    }

    m_hoverSkillAnchor = hoveredRect;
}

void NewGameScreen::drawCreationDoll(bool input)
{
    const float u = sheetPx(1);
    const bool godLich = isGodLichSelected();
    skin("world_card", designRect("CharacterCreationDollColumn"), true);
    const Rect box = designRect("CharacterCreationDoll");
    drawSolidRect(box, 0xff0d1110u);
    const Hotspot dollInput = hotspot("doll", box, input && !godLich);

    if (const CharacterDollEntry *pEntry = selectedCharacterEntry(); pEntry != nullptr && !m_state.lostPortrait)
    {
        const std::string compositeKey = std::to_string(pEntry->id) + ":" + pEntry->bodyAsset;

        if (compositeKey != m_creationPreviewDollCacheKey)
        {
            m_creationPreviewDollPixels = buildCreationPreviewDollPixels(
                *pEntry, m_pGameData->characterDollTable().getDollType(pEntry->dollTypeId));
            m_creationPreviewDollCacheKey = compositeKey;
        }

        if (m_creationPreviewDollPixels)
        {
            const TexturePixelsBgra &pixels = *m_creationPreviewDollPixels;
            const float fit = std::min(box.width / pixels.logicalWidth, box.height / pixels.logicalHeight);
            const Rect doll{box.x + (box.width - pixels.logicalWidth * fit) / 2,
                            box.y + (box.height - pixels.logicalHeight * fit) / 2, pixels.logicalWidth * fit,
                            pixels.logicalHeight * fit};
            drawPixelsBgra("new_game_creation_doll:" + compositeKey, pixels.physicalWidth, pixels.physicalHeight,
                           pixels.pixels, doll);
        }
    }

    outline(box, dollInput.hovered ? Gold : 0xff475a5du);

    if (dollInput.hovered)
    {
        const Rect bar{box.x, box.y + box.height - 22 * u, box.width, 22 * u};
        drawSolidRect(bar, 0xcc0e100bu);
        sheetText(bar, Engine::tr("change portrait"), "menu_lucida", 15, NameText, 0);
    }

    if (dollInput.activated || action("CharacterCreationChangePortraitButton", input && !godLich))
    {
        openSheetPopup(SheetPopup::Portrait);
    }

    if (action("CharacterCreationResetCharacterButton", input))
    {
        resetCurrentState(true);
    }

    if (action("CharacterCreationRemoveCharacterButton", input && m_partySize > 1 && !godLich))
    {
        removePartySlotAt(m_activePartySlot);
    }
}

bool NewGameScreen::drawCreationFooter(bool input)
{
    if (action("CharacterCreationCancelButton", input))
    {
        cancelCreation();
        return false;
    }

    // The first adventurer who is not ready, and what they still need.
    size_t ready = 0;
    std::string pending;

    for (size_t slotIndex = 0; slotIndex < m_partySize; ++slotIndex)
    {
        const CreationState &state = slotIndex == m_activePartySlot ? m_state : m_partyStates[slotIndex];

        if (stateComplete(state))
        {
            ++ready;
            continue;
        }

        if (!pending.empty())
        {
            continue;
        }

        std::vector<std::string> needs;
        const int pool = bonusPoolForState(state);
        const size_t required = requiredSkillCount(state);
        const size_t skillsLeft = required - std::min(required, state.selectedOptionalSkills.size());

        if (pool > 0)
        {
            needs.push_back(
                Engine::trn("{count} bonus point", "{count} bonus points", uint64_t(pool), {{"count", pool}}));
        }

        if (skillsLeft > 0)
        {
            needs.push_back(
                Engine::trn("{count} skill choice", "{count} skill choices", skillsLeft, {{"count", skillsLeft}}));
        }

        const std::string name = state.name.empty() ? Engine::tr("An adventurer") : state.name;

        if (state.lostPortrait)
        {
            pending = Engine::tr("{name} needs a portrait", {{"name", name}});
        }
        else if (!state.lostClassName.empty())
        {
            pending = Engine::tr("{name} needs a class that {continent} offers",
                {{"name", name}, {"continent", Engine::localizeKnown(m_selectedContinent.name)}});
        }
        else if (needs.empty())
        {
            pending = Engine::tr("{name} needs a name", {{"name", name}});
        }
        else if (needs.size() == 1)
        {
            pending = Engine::tr("{name} still needs {need}", {{"name", name}, {"need", needs[0]}});
        }
        else
        {
            pending = Engine::tr("{name} still needs {need} and {otherNeed}",
                                 {{"name", name}, {"need", needs[0]}, {"otherNeed", needs[1]}});
        }
    }

    std::string message = m_state.statusMessage;

    if (message.empty())
    {
        message = ready == m_partySize
            ? Engine::tr("Your party is ready.")
            : Engine::tr("{pending}. ({count} not ready)", {{"pending", pending}, {"count", m_partySize - ready}});
    }

    if (m_startSaved && m_state.statusMessage.empty())
    {
        label("CharacterCreationReadiness", Engine::tr("Saved. Find it under New Game, Saved Starts."), OkText);
    }
    else
    {
        label("CharacterCreationReadiness", message);
    }

    if (!m_readyParties.empty() && !isGodLichSelected())
    {
        // Gold while nobody has touched the screen: the quick way for a new player.
        const bool fresh = m_partyFresh && !partyChanged();

        if (button("ready-parties", designRect("CharacterCreationReadyPartyButton"), "",
                fresh ? "button_primary" : "button_quiet", input))
        {
            openSheetPopup(SheetPopup::ReadyParties);
        }

        label("CharacterCreationReadyPartyButton", Engine::tr("Ready-made party…"), fresh ? 0xfface4ffu : 0);
    }

    if (!m_startsFolder.empty() && !isGodLichSelected()
        && action("CharacterCreationSaveStartButton", input && ready == m_partySize))
    {
        endNameEditing(true);
        saveActivePartyState();
        openStartDialog(StartDialog::Save, suggestedStartName(currentStart()));
    }

    if (action("CharacterCreationConfirmButton", input && (ready == m_partySize || isGodLichSelected())))
    {
        confirmCreation();
    }

    return true;
}

void NewGameScreen::drawCreationSkillCard(size_t slotIndex, const std::string &skill, const Rect &anchor)
{
    if (m_pGameData == nullptr || slotIndex >= m_partyStates.size())
    {
        return;
    }

    const SkillInspectEntry *pHelp = m_pGameData->characterInspectTable().getSkill(skill);

    if (pHelp == nullptr)
    {
        return;
    }

    const CreationState &state = slotIndex == m_activePartySlot ? m_state : m_partyStates[slotIndex];
    const Character character = buildCharacterFromState(state);
    // skill_des.txt is English; the card shows it in the interface language.
    SkillTooltipText text = {Engine::localize(pHelp->description),
                             {Engine::localize(pHelp->normalDescription), Engine::localize(pHelp->expertDescription),
                              Engine::localize(pHelp->masterDescription),
                              Engine::localize(pHelp->grandmasterDescription)}};

    // The ruleset's own text (MAW: a class school's perks with the new character's numbers).
    if (const GameRules &rules = creationRules(); &rules != &standardGameRules())
    {
        PartySeed seed = {};
        seed.members = {character};
        Party party = {};
        party.seed(seed);
        party.setItemTable(&m_pGameData->itemTable());
        party.setRules(&rules);
        text = rules.skills.skillTooltip(party, *party.member(0), skill, text);
    }

    if (const std::string need = secondMasteryRequirementText(
            creationRules().skills, character, canonicalSkillName(skill), SkillMastery::Grandmaster);
        !need.empty())
    {
        text.masteryLines[3] += " (" + need + ")";
    }

    const ClassSkillTable &table = m_pGameData->classSkillTable();
    const std::string className = classNameForState(state);
    const uint32_t raceId = candidateForState(state).raceId;
    const CreationSkillReach reach = ruledSkillReach(className, raceId, skill);
    const CreationSkillState skillState = creationSkillState(
        state.defaultSkills, state.optionalSkills, state.selectedOptionalSkills, reach, skill);
    const float u = sheetPx(1);
    const float width = 470 * u;
    const float pad = 16 * u;
    const float inner = width - 2 * pad;
    const float bodySize = 15 * BrowserToLogical * FaithfulFontScale;
    const float levelWidth = 122 * u;
    const float reachWidth = 112 * u;
    const float descriptionWidth = inner - levelWidth - reachWidth - 8 * u;

    std::string stateText;

    switch (skillState)
    {
    case CreationSkillState::Fixed:
        stateText = Engine::tr("Fixed starting skill");
        break;
    case CreationSkillState::Chosen:
        stateText = Engine::tr("Chosen starting skill");
        break;
    case CreationSkillState::Option:
        stateText = Engine::tr("Can be chosen as a starting skill");
        break;
    case CreationSkillState::Later:
        stateText = reach.now > SkillMastery::None ? Engine::tr("Learnable later from a teacher")
                                                   : Engine::tr("Learnable after promotion");
        break;
    case CreationSkillState::Never:
        stateText = Engine::tr("Never learnable for this class");
        break;
    }

    // Each mastery: its name, what it does, and when this adventurer reaches it.
    struct LevelRow
    {
        SkillMastery mastery;
        std::string description;
        std::string reach;
        int availability = 0;
        float height = 0;
    };
    std::vector<LevelRow> rows;
    float height = pad + 32 * u;
    height += textBlockHeight(text.description, "menu_lucida", bodySize, inner) + 12 * u;
    height += 20 * u;

    for (int level = 1; level <= 4; ++level)
    {
        LevelRow row;
        row.mastery = SkillMastery(level);
        row.description = text.masteryLines[size_t(level - 1)];
        row.availability = masteryAvailability(reach, row.mastery);

        if (row.availability == 0)
        {
            row.reach = Engine::tr("now");
        }
        else if (row.availability == 1)
        {
            std::vector<std::string> promotions;

            for (const std::string &promotion :
                 table.getClosestPromotionClassesWithEffectiveCap(className, raceId, skill, row.mastery))
            {
                promotions.push_back(Engine::localize(displayClassName(promotion), "class"));
            }

            row.reach = promotions.empty() ? Engine::tr("promotion") : joinedNames(promotions, " / ");
        }
        else
        {
            row.reach = Engine::tr("never");
        }

        row.height = std::max({textBlockHeight(row.description, "menu_lucida", bodySize, descriptionWidth),
                               textBlockHeight(row.reach, "menu_lucida", 13 * BrowserToLogical * FaithfulFontScale,
                                               reachWidth),
                               bodySize * designScale()})
            + 8 * u;
        height += row.height;
        rows.push_back(row);
    }

    std::vector<std::string> holders;

    for (size_t index = 0; index < std::min(m_partySize, m_partyStates.size()); ++index)
    {
        const CreationState &member = index == m_activePartySlot ? m_state : m_partyStates[index];

        if (sameSkill(member.defaultSkills, skill) || sameSkill(member.selectedOptionalSkills, skill))
        {
            holders.push_back(member.name);
        }
    }

    height += 26 * u + pad;
    const float x = anchor.x + anchor.width + 12 * u + width < frameWidth()
        ? anchor.x + anchor.width + 12 * u
        : anchor.x - width - 12 * u;
    const Rect panel{std::clamp(x, 8 * u, std::max(8 * u, frameWidth() - width - 8 * u)),
                     std::clamp(anchor.y - 20 * u, 8 * u, std::max(8 * u, frameHeight() - height - 8 * u)), width,
                     height};
    drawSolidRect(panel, CardFill);
    outline(panel, CardEdge);
    outline({panel.x + 2 * u, panel.y + 2 * u, panel.width - 4 * u, panel.height - 4 * u}, 0xff090a05u);

    float y = panel.y + pad;
    sheetText({panel.x + pad, y, inner * 0.6f, 30 * u}, Engine::localize(displaySkillName(skill)), "fondamento", 27,
              TitleText);
    sheetText({panel.x + pad, y, inner, 30 * u},
              upperCase(state.name + " · " + Engine::localize(displayClassName(className), "class")),
              "menu_lucida", 12, CaptionText, 1);
    y += 32 * u;
    const float descriptionHeight = textBlockHeight(text.description, "menu_lucida", bodySize, inner);
    textInRect({panel.x + pad, y, inner, descriptionHeight}, text.description, "menu_lucida", bodySize, 0xffb1c7cfu);
    y += descriptionHeight + 12 * u;
    sheetText({panel.x + pad, y, inner, 16 * u}, upperCase(stateText), "menu_lucida", 12, CaptionText);
    y += 20 * u;

    for (const LevelRow &row : rows)
    {
        const bool never = row.availability == 2;
        const uint32_t textColour = GameplayUiSkin::masteryAvailabilityColor(row.availability, 0xffb5cfd9u);
        drawSolidRect({panel.x + pad, y, inner, std::max(1.0f, designScale() * 0.5f)}, Separator);
        const float top = y + 4 * u;
        sheetText({panel.x + pad, top, levelWidth, bodySize * designScale()},
                  Engine::tr(MasteryNames[size_t(row.mastery)]),
                  "menu_lucida", 15, never ? GameplayUiSkin::MasteryNever : masteryColour(row.mastery));
        const float descriptionHeightRow =
            textBlockHeight(row.description, "menu_lucida", bodySize, descriptionWidth);
        textInRect({panel.x + pad + levelWidth, top, descriptionWidth, descriptionHeightRow}, row.description,
                   "menu_lucida", bodySize, textColour);
        const Rect reachRect{panel.x + pad + inner - reachWidth, top, reachWidth, bodySize * designScale()};

        if (row.availability == 0)
        {
            const float textW = sheetTextWidth(row.reach, "menu_lucida", 13);
            glyph("check", {reachRect.x + reachRect.width - textW - 15 * u, top + 1 * u, 11 * u, 11 * u}, Ivory);
            sheetText(reachRect, row.reach, "menu_lucida", 13, Ivory, 1);
        }
        else
        {
            // Promotion names wrap in their column.
            const float reachSize = 13 * BrowserToLogical * FaithfulFontScale;
            textInRect({reachRect.x, top, reachWidth, textBlockHeight(row.reach, "menu_lucida", reachSize,
                                                                      reachWidth)},
                       row.reach, "menu_lucida", reachSize, textColour);
        }

        y += row.height;
    }

    drawSolidRect({panel.x + pad, y, inner, std::max(1.0f, designScale() * 0.5f)}, Separator);
    y += 6 * u;
    sheetText({panel.x + pad, y, 60 * u, 18 * u}, upperCase(Engine::tr("Party")), "menu_lucida", 12, CaptionText);
    sheetText({panel.x + pad + 56 * u, y, inner - 56 * u, 18 * u},
              holders.empty() ? Engine::tr("nobody yet") : joinedNames(holders, ", "), "menu_lucida", 14,
              0xff99aeb3u);
}

void NewGameScreen::drawCreationHelp()
{
    if (m_help.body.empty())
    {
        return;
    }

    const float scale = designScale();
    const float width = 425 * scale;
    const float horizontalPadding = 32 * scale;
    const float bodyTop = 56 * scale;
    const float lineHeight = (fontHeight("SMALLNUM") + 2) * scale;
    const float bodyWidth = width - 2 * horizontalPadding;
    const std::vector<std::string> lines = wrapTextToWidth("SMALLNUM", m_help.body, bodyWidth, scale);
    const float bottomPadding = creationRules().classes.showsCreationSkillMatrix() ? 40 : 28;
    float height = bodyTop + bottomPadding * scale + lines.size() * lineHeight;
    std::vector<std::pair<std::vector<std::string>, uint32_t>> extraLines;

    for (const auto &[text, color] : m_help.lines)
    {
        extraLines.emplace_back(wrapTextToWidth("SMALLNUM", text, bodyWidth, scale), color);
        height += extraLines.back().first.size() * lineHeight + 6 * scale;
    }

    if (!extraLines.empty())
    {
        height += 8 * scale;
    }

    const Rect &anchor = m_help.anchor;
    const float x = anchor.x + anchor.width + width + 12 * scale < frameWidth()
        ? anchor.x + anchor.width + 12 * scale
        : anchor.x - width - 12 * scale;
    const Rect panel{std::clamp(x, 8 * scale, std::max(8 * scale, frameWidth() - width - 8 * scale)),
                     std::clamp(anchor.y + (anchor.height - height) / 2, 8 * scale,
                                std::max(8 * scale, frameHeight() - height - 8 * scale)),
                     width, height};
    skin("modal", panel);
    drawText("Create", m_help.title, panel.x + (width - measureTextWidth("Create", m_help.title, scale)) / 2,
             panel.y + 22 * scale, GameplayUiSkin::Gold, scale);
    float textY = panel.y + bodyTop;

    for (const std::string &line : lines)
    {
        drawText("SMALLNUM", line, panel.x + horizontalPadding, textY, GameplayUiSkin::Ivory, scale);
        textY += lineHeight;
    }

    textY += 8 * scale;

    for (const auto &[wrappedLines, color] : extraLines)
    {
        textY += 6 * scale;

        for (const std::string &line : wrappedLines)
        {
            drawText("SMALLNUM", line, panel.x + horizontalPadding, textY, color, scale);
            textY += lineHeight;
        }
    }
}

bool NewGameScreen::drawPopupFrame(const std::string &title, float x, float y, float width, float height)
{
    drawTexture("hud_x2/menus/omenu_modal_veil.png", {0, 0, float(frameWidth()), float(frameHeight())});
    const Rect panel = sheetRect(x, y, width, height);
    drawTexture("hud_x2/menus/omenu_party_frame.png", panel);
    sheetText(sheetRect(x + 44, y + 30, width * 0.4f, 50), title, "fondamento", 32, TitleText);

    if (button("popup-close", sheetRect(x + width - 44 - 100, y + 32, 100, 40), Engine::tr("Close"), "button_quiet"))
    {
        m_sheetPopup = SheetPopup::None;
        return false;
    }

    return true;
}

void NewGameScreen::drawPortraitPicker()
{
    constexpr float X = 70;
    constexpr float Y = 40;
    constexpr float W = 1460;
    constexpr float H = 820;

    if (!drawPopupFrame(Engine::tr("Choose Portrait"), X, Y, W, H) || m_pGameData == nullptr)
    {
        return;
    }

    const float u = sheetPx(1);
    const std::array<std::string_view, 3> filters = {Engine::trNoop("All"), Engine::trNoop("Male"),
        Engine::trNoop("Female")};

    for (size_t index = 0; index < filters.size(); ++index)
    {
        const Rect rect = sheetRect(X + 330 + index * 92, Y + 38, 84, 34);

        if (button("filter-" + std::string(filters[index]), rect, Engine::tr(filters[index]), "button_small"))
        {
            m_portraitFilter = int(index);
            m_popupScroll = 0;
        }

        if (m_portraitFilter == int(index))
        {
            outline(rect, Gold);
        }
    }

    // World filter: the worlds whose portraits are offered here, named after their new-game cards' short titles (a
    // world's card is the continent whose start map is in it), in the cards' order. Custom, last, holds the portraits
    // of no world.
    struct PortraitWorld
    {
        std::optional<std::string> worldId;
        std::string label;
    };
    std::vector<PortraitWorld> worlds = {{std::nullopt, Engine::tr("All worlds")}};
    std::vector<const MergedCharacterSelectionContinent *> cards;
    for (const MergedCharacterSelectionContinent &continent : m_pGameData->mergedCharacterSelectionTable().continents())
    {
        if (continent.hasCard)
        {
            cards.push_back(&continent);
        }
    }
    std::stable_sort(cards.begin(), cards.end(),
                     [](const MergedCharacterSelectionContinent *pLeft, const MergedCharacterSelectionContinent *pRight)
                     {
                         return pLeft->cardOrder < pRight->cardOrder;
                     });
    for (const MergedCharacterSelectionContinent *pCard : cards)
    {
        const MergedContinentSettingEntry *pSetting =
            m_pGameData->mergedContinentSettingTable().findById(pCard->id);
        const MapStatsEntry *pMap =
            pSetting != nullptr ? m_pGameData->mapStats().findByFileName(pSetting->deathMap1) : nullptr;
        const bool known = pMap == nullptr || std::any_of(worlds.begin(), worlds.end(),
            [pMap](const PortraitWorld &world) { return world.worldId == pMap->worldId; });
        if (!known && !pMap->worldId.empty())
        {
            worlds.push_back({pMap->worldId, Engine::localize(pCard->cardShortTitle)});
        }
    }
    worlds.push_back({std::string(), Engine::tr("Custom")});
    // A button fits its label: Fondamento at the button's 13.87 logical size, plus its padding. The buttons sit between
    // the World caption and Close; when they do not fit there (more worlds, longer translations), they drop their
    // minimum width and part of the padding, and when even that is too wide they take a row of their own under the
    // header, which moves the caption line and the portraits down.
    struct WorldButton
    {
        const PortraitWorld *pWorld = nullptr;
        float labelWidth = 0.0f;
    };
    std::vector<WorldButton> worldButtons;

    for (const PortraitWorld &world : worlds)
    {
        bool offered = !world.worldId.has_value();

        for (size_t index = 0; index < candidateCount() && !offered; ++index)
        {
            const CharacterDollEntry *pEntry =
                m_pGameData->characterDollTable().getCharacter(candidateAt(index).characterDataId);
            offered = pEntry != nullptr && pEntry->worldId == world.worldId;
        }

        if (offered)
        {
            const float textWidth = measureTextWidth("fondamento", world.label,
                                                     designScale() * 13.8667f / std::max(1, fontHeight("fondamento")));
            worldButtons.push_back({&world, textWidth / sheetPx(1)});
        }
    }

    constexpr float WorldGap = 8;
    constexpr float WorldCaptionWidth = 56;
    float padding = 30;
    float minWidth = 104;
    const auto rowWidth = [&worldButtons, &padding, &minWidth]()
    {
        float total = 0;

        for (const WorldButton &worldButton : worldButtons)
        {
            total += std::max(minWidth, worldButton.labelWidth + padding) + WorldGap;
        }

        return total - WorldGap;
    };
    const float closeLeft = X + W - 44 - 100;
    float worldX = X + 676;
    float worldY = Y + 38;
    float headerDrop = 0;

    if (worldX + rowWidth() > closeLeft - WorldGap)
    {
        padding = 16;
        minWidth = 0;
    }

    if (worldX + rowWidth() > closeLeft - WorldGap)
    {
        worldX = X + 44 + WorldCaptionWidth;
        worldY = Y + 80;
        headerDrop = 42;
    }

    sheetText(sheetRect(worldX - WorldCaptionWidth, worldY, 50, 34), upperCase(Engine::tr("World")), "menu_lucida", 11,
              CaptionText);

    for (const WorldButton &worldButton : worldButtons)
    {
        const std::optional<std::string> &worldId = worldButton.pWorld->worldId;
        const std::string buttonId = !worldId ? "all" : worldId->empty() ? "custom" : *worldId;
        const float width = std::max(minWidth, worldButton.labelWidth + padding);
        const Rect rect = sheetRect(worldX, worldY, width, 34);

        if (button("world-" + buttonId, rect, worldButton.pWorld->label, "button_small"))
        {
            m_portraitWorldFilter = worldId;
            m_popupScroll = 0;
        }

        if (m_portraitWorldFilter == worldId)
        {
            outline(rect, Gold);
        }

        worldX += width + WorldGap;
    }

    sheetText(sheetRect(X + 44, Y + 74 + headerDrop, 760, 16),
              upperCase(Engine::tr("The portrait sets the race · the voice shown is its own")), "menu_lucida", 11,
              CaptionText);

    const Rect viewport = sheetRect(X + 44, Y + 92 + headerDrop, W - 88, H - 126 - headerDrop);
    scrollViewport(viewport, m_popupContentHeight, m_popupScroll, 60);
    setDesignClip(viewport);
    const float top = viewport.y - m_popupScroll * designScale();
    float y = top;

    // Races in the order their portraits come.
    std::vector<uint32_t> raceOrder;

    for (size_t index = 0; index < candidateCount(); ++index)
    {
        const uint32_t raceId = candidateAt(index).raceId;

        if (std::find(raceOrder.begin(), raceOrder.end(), raceId) == raceOrder.end())
        {
            raceOrder.push_back(raceId);
        }
    }

    constexpr float TileWidth = 92;
    constexpr float TileHeight = 116;
    constexpr float TilePitchX = 102;
    constexpr float TilePitchY = 148;
    const int perRow = std::max(1, int((W - 88 + 10) / TilePitchX));
    const uint32_t selectedId = selectedCandidate().characterDataId;

    for (const uint32_t raceId : raceOrder)
    {
        std::vector<size_t> members;

        for (size_t index = 0; index < candidateCount(); ++index)
        {
            const CreationCandidate &candidate = candidateAt(index);
            const CharacterDollEntry *pEntry =
                m_pGameData->characterDollTable().getCharacter(candidate.characterDataId);

            if (candidate.raceId != raceId || pEntry == nullptr)
            {
                continue;
            }

            if ((m_portraitFilter == 1 && pEntry->defaultSex != 0)
                || (m_portraitFilter == 2 && pEntry->defaultSex != 1)
                || (m_portraitWorldFilter && pEntry->worldId != *m_portraitWorldFilter))
            {
                continue;
            }

            members.push_back(index);
        }

        if (members.empty())
        {
            continue;
        }

        // The race header: its attribute trends and skill rules.
        const CreationCandidate &first = candidateAt(members.front());
        const std::string raceName = raceDisplayName(first.raceName);
        sheetText({viewport.x, y, 200 * u, 34 * u}, raceName, "fondamento", 24, 0xffa8d1e6u);
        float x = viewport.x + sheetTextWidth(raceName, "fondamento", 24) + 14 * u;
        CreationState probe = {};
        probe.selectedCandidateIndex = members.front();
        probe.baseStats = statsForRace(first.raceName);
        const std::array<RaceStatLine, CreationStatCount> stats = raceStatLinesForState(probe);

        for (size_t stat = 0; stat < CreationStatCount; ++stat)
        {
            const int trend = raceStatTrend(stats[stat]);

            if (trend == 0)
            {
                continue;
            }

            const uint32_t color = trend > 0 ? TrendUp : TrendDown;
            glyph(trend > 0 ? "up" : "down", {x, y + 12 * u, 10 * u, 10 * u}, color);
            const std::string name = firstLetters(Engine::tr(creationStatNames()[stat]), 3);
            sheetText({x + 12 * u, y, 60 * u, 34 * u}, name, "menu_lucida", 14, color);
            x += 12 * u + sheetTextWidth(name, "menu_lucida", 14) + 10 * u;
        }

        y += 38 * u;

        // Faces two portraits of the group share (MMerge's dwarf liches and zombies wear the human ones): each is
        // labelled with its body (OY-564).
        std::unordered_map<std::string, int> faceUses;

        for (const size_t candidateIndex : members)
        {
            if (const CharacterDollEntry *pEntry =
                    m_pGameData->characterDollTable().getCharacter(candidateAt(candidateIndex).characterDataId))
            {
                ++faceUses[toLowerCopy(pEntry->facePicturesPrefix)];
            }
        }

        for (size_t tile = 0; tile < members.size(); ++tile)
        {
            const size_t candidateIndex = members[tile];
            const CreationCandidate &candidate = candidateAt(candidateIndex);
            const CharacterDollEntry *pEntry =
                m_pGameData->characterDollTable().getCharacter(candidate.characterDataId);
            const Rect rect{viewport.x + (tile % size_t(perRow)) * TilePitchX * u,
                            y + (tile / size_t(perRow)) * TilePitchY * u, TileWidth * u, TileHeight * u};
            const Hotspot tileInput =
                hotspot("portrait-" + std::to_string(candidateIndex), rect, pointerInside(viewport));
            drawSolidRect(rect, 0xff10110au);
            drawTexture(portraitTextureNameForEntry(*pEntry), rect);
            const bool current = candidate.characterDataId == selectedId;

            if (faceUses[toLowerCopy(pEntry->facePicturesPrefix)] > 1)
            {
                const Rect band{rect.x, rect.y + rect.height - 20 * u, rect.width, 20 * u};
                drawSolidRect(band, 0xc0101010u);
                sheetText(band, Engine::tr(portraitBodyName(pEntry->dollTypeId)), "menu_lucida", 12, 0xffe6d8b0u, 0);
            }

            outline(rect, current ? Gold : tileInput.hovered ? HoverEdge : PortraitEdge);

            if (current)
            {
                outline({rect.x - 2 * u, rect.y - 2 * u, rect.width + 4 * u, rect.height + 4 * u}, Gold);
            }

            // Another adventurer already uses this portrait.
            for (size_t slotIndex = 0; slotIndex < m_partySize; ++slotIndex)
            {
                const CreationState &state = slotIndex == m_activePartySlot ? m_state : m_partyStates[slotIndex];

                if (slotIndex != m_activePartySlot && candidateForState(state).characterDataId
                    == candidate.characterDataId)
                {
                    const Rect badge{rect.x + 3 * u, rect.y + 3 * u, 18 * u, 18 * u};
                    drawSolidRect(badge, 0xff4cc9f2u);
                    sheetText(badge, std::to_string(slotIndex + 1), "menu_lucida", 12, TagText, 0);
                }
            }

            sheetText({rect.x - 4 * u, rect.y + rect.height + 2 * u, rect.width + 8 * u, 20 * u},
                      voiceLabel(int(pEntry->defaultVoiceId)),
                      "menu_lucida", 13, 0xff9fb6bdu, 0);

            if (tileInput.activated)
            {
                chooseCandidateForActiveSlot(candidateIndex);
                playCreationVoiceLine(m_state.selectedVoiceId, SpeechId::SelectCharacter);
                m_sheetPopup = SheetPopup::None;
            }
        }

        y += ((members.size() + size_t(perRow) - 1) / size_t(perRow)) * TilePitchY * u + 6 * u;
    }

    m_popupContentHeight = (y - top) / designScale();
    setDesignClip(std::nullopt);
}

void NewGameScreen::drawVoicePicker()
{
    constexpr float X = 70;
    constexpr float Y = 40;
    constexpr float W = 1460;
    constexpr float H = 820;

    if (!drawPopupFrame(Engine::tr("Choose Voice"), X, Y, W, H) || m_pGameData == nullptr)
    {
        return;
    }

    const float u = sheetPx(1);
    sheetText(sheetRect(X + 330, Y + 38, 800, 34),
              upperCase(Engine::tr("Voices of the portrait's sex, its race first · play a line to hear it")),
              "menu_lucida",
              12, CaptionText);
    const Rect viewport = sheetRect(X + 44, Y + 92, W - 88, H - 126);
    scrollViewport(viewport, m_popupContentHeight, m_popupScroll, 60);
    setDesignClip(viewport);
    const float top = viewport.y - m_popupScroll * designScale();
    const std::vector<int> voices = availableVoiceIdsForSelectedCandidate();
    const float cardWidth = (viewport.width / u - 24 - 14) / 2;
    constexpr float CardHeight = 128;
    constexpr float CardPitch = 138;

    for (size_t index = 0; index < voices.size(); ++index)
    {
        const int voiceId = voices[index];
        const Rect card{viewport.x + (index % 2) * (cardWidth + 14) * u, top + (index / 2) * CardPitch * u,
                        cardWidth * u, CardHeight * u};
        const bool current = voiceId == m_state.selectedVoiceId;
        skin(current ? "save_row_selected" : "save_row", card, true);
        sheetText({card.x + 14 * u, card.y + 8 * u, 300 * u, 36 * u},
                  voiceLabel(voiceId), "fondamento", 26,
                  TitleText);

        if (current)
        {
            sheetText({card.x + 150 * u, card.y + 8 * u, 200 * u, 36 * u}, Engine::tr("current"), "menu_lucida", 13,
                      CaptionText);
        }

        // The portraits whose own voice it is.
        float x = card.x + 14 * u;

        for (size_t candidateIndex = 0; candidateIndex < candidateCount() && x < card.x + card.width * 0.6f;
             ++candidateIndex)
        {
            const CharacterDollEntry *pEntry =
                m_pGameData->characterDollTable().getCharacter(candidateAt(candidateIndex).characterDataId);

            if (pEntry != nullptr && int(pEntry->defaultVoiceId) == voiceId)
            {
                const Rect thumb{x, card.y + 46 * u, 30 * u, 38 * u};
                drawTexture(portraitTextureNameForEntry(*pEntry), thumb);
                outline(thumb, PortraitEdge);
                x += 36 * u;
            }
        }

        x = card.x + 14 * u;
        const float lineSize = voiceLineSize(card.width * 0.75f);

        for (const auto &[english, speech] : VoiceLines)
        {
            const std::string text = Engine::tr(english);
            const float width = sheetTextWidth(text, "menu_lucida", lineSize) + 30 * u;
            const Rect line{x, card.y + 90 * u, width, 28 * u};
            const Hotspot lineInput = hotspot("voice-" + std::to_string(voiceId) + std::string(english), line,
                                              pointerInside(viewport));
            drawSolidRect(line, 0xff1b1d12u);
            outline(line, lineInput.hovered ? PointsText : 0xff50615au);
            glyph("play", {line.x + 7 * u, line.y + line.height / 2 - 5 * u, 9 * u, 10 * u}, 0xff84bdd6u);
            sheetText({line.x + 20 * u, line.y, width - 24 * u, line.height}, text, "menu_lucida", lineSize,
                      lineInput.hovered ? HoverEdge : 0xffb5cfd9u);

            if (lineInput.activated)
            {
                playCreationVoiceLine(voiceId, speech);
            }

            x += width + 6 * u;
        }

        const std::string useLabel = current ? Engine::tr("Keep") : Engine::tr("Use");
        const float useWidth = labelButtonWidth(useLabel, 86 * u);

        if (button("use-voice-" + std::to_string(voiceId),
                   {card.x + card.width - 14 * u - useWidth, card.y + 12 * u, useWidth, 36 * u}, useLabel,
                   "button_quiet", pointerInside(viewport)))
        {
            m_state.selectedVoiceId = voiceId;
            playCreationVoiceLine(voiceId, SpeechId::SelectCharacter);
            m_sheetPopup = SheetPopup::None;
        }
    }

    m_popupContentHeight = (((voices.size() + 1) / 2) * CardPitch) * BrowserToLogical;
    setDesignClip(std::nullopt);
}

// The class detail panel (ClassInfoPanel.h) on the sheet: its CSS pixels are the mockup's, as sheetRect and sheetText
// take them.
class NewGameScreenClassCanvas final : public ClassInfoCanvas
{
public:
    explicit NewGameScreenClassCanvas(NewGameScreen &screen)
        : m_screen(screen)
    {
    }

    void text(const ClassInfoRect &box, const std::string &value, ClassInfoFont font, float size, uint32_t colour,
        int align) override
    {
        m_screen.sheetText(rect(box), value, fontName(font), size, colour, align);
    }

    float textWidth(const std::string &value, ClassInfoFont font, float size) override
    {
        return m_screen.sheetTextWidth(value, fontName(font), size) / m_screen.sheetPx(1);
    }

    void paragraph(const ClassInfoRect &box, const std::string &value, ClassInfoFont font, float size,
        uint32_t colour, bool centred) override
    {
        m_screen.textInRect(rect(box), value, fontName(font), logicalSize(font, size), colour, centred);
    }

    float paragraphHeight(const std::string &value, ClassInfoFont font, float size, float width) override
    {
        const float u = m_screen.sheetPx(1);
        return m_screen.textBlockHeight(value, fontName(font), logicalSize(font, size), width * u) / u;
    }

    void fill(const ClassInfoRect &box, uint32_t colour) override
    {
        m_screen.drawSolidRect(rect(box), colour);
    }

    void texture(const std::string &name, const ClassInfoRect &box, uint32_t tint) override
    {
        if (tint == 0xffffffffu)
        {
            m_screen.drawTexture(name, rect(box));
        }
        else
        {
            m_screen.drawTextureColor(name, rect(box), tint);
        }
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

    // A CSS size in logical pixels, as sheetText sets it.
    static float logicalSize(ClassInfoFont font, float size)
    {
        return size * BrowserToLogical * (font == ClassInfoFont::Title ? 1.0f : FaithfulFontScale);
    }

    MenuScreenBase::Rect rect(const ClassInfoRect &box) const
    {
        return m_screen.sheetRect(box.x, box.y, box.width, box.height);
    }

    NewGameScreen &m_screen;
};

void NewGameScreen::drawClassPicker()
{
    constexpr float X = 70;
    constexpr float Y = 40;
    constexpr float W = 1460;
    constexpr float H = 820;

    if (!drawPopupFrame(Engine::tr("Choose Class"), X, Y, W, H) || m_pGameData == nullptr)
    {
        return;
    }

    const float u = sheetPx(1);
    const CreationCandidate &candidate = selectedCandidate();
    const std::vector<uint32_t> &classIds = candidate.availableClassIds;
    sheetText(sheetRect(X + 310, Y + 38, 700, 34),
              upperCase(raceDisplayName(candidate.raceName) + " · "
                        + Engine::tr("{count} classes · the table shows this race", {{"count", classIds.size()}})),
              "menu_lucida", 12, CaptionText);

    if (std::find(classIds.begin(), classIds.end(), m_classPreviewId) == classIds.end())
    {
        m_classPreviewId = m_state.selectedClassId;
    }

    // The classes: two columns of cards with the skills each takes to Grandmaster.
    const Rect list = sheetRect(X + 44, Y + 92, 720, H - 126);
    scrollViewport(list, m_popupContentHeight, m_popupScroll, 60);
    setDesignClip(list);
    const float top = list.y - m_popupScroll * designScale();
    const ClassSkillTable &table = m_pGameData->classSkillTable();
    constexpr float CardWidth = 346;
    constexpr float CardHeight = 92;

    for (size_t index = 0; index < classIds.size(); ++index)
    {
        const std::string className = table.classNameForId(classIds[index]).value_or("");
        const Rect card{list.x + (index % 2) * (CardWidth + 12) * u, top + (index / 2) * (CardHeight + 10) * u,
                        CardWidth * u, CardHeight * u};
        const Hotspot cardInput = hotspot("class-" + std::to_string(classIds[index]), card, pointerInside(list));
        const bool previewed = classIds[index] == m_classPreviewId;
        skin(previewed ? "save_row_selected" : "save_row", card, true);

        if (cardInput.hovered && !previewed)
        {
            outline(card, 0xff6a8a9au);
        }

        drawTexture(classIconTextureName(className), {card.x + 10 * u, card.y + (card.height - 34 * u) / 2, 34 * u,
                                                      34 * u});
        const std::string shownClass = Engine::localize(displayClassName(className), "class");
        sheetText({card.x + 56 * u, card.y + 6 * u, 260 * u, 32 * u}, shownClass, "fondamento", 24,
                  previewed ? HoverEdge : TitleText);

        if (classIds[index] == m_state.selectedClassId && m_state.lostClassName.empty())
        {
            sheetText({card.x + 56 * u + sheetTextWidth(shownClass, "fondamento", 24) + 8 * u, card.y + 6 * u,
                       100 * u, 32 * u},
                      Engine::tr("current"), "menu_lucida", 13, CaptionText);
        }

        std::vector<std::string> grandmaster;

        for (const CreationSkillGroup &group : creationSkillGroups())
        {
            for (const std::string &skill : group.skills)
            {
                if (ruledSkillReach(className, candidate.raceId, skill).best == SkillMastery::Grandmaster)
                {
                    grandmaster.push_back(Engine::localize(displaySkillName(skill)));
                }
            }
        }

        const size_t shown = std::min<size_t>(grandmaster.size(), 5);
        std::string skills = joinedNames({grandmaster.begin(), grandmaster.begin() + std::ptrdiff_t(shown)}, ", ");

        if (grandmaster.size() > shown)
        {
            skills += " +" + std::to_string(grandmaster.size() - shown);
        }

        const std::string summary = Engine::tr("GM: {skills}", {{"skills", skills}});

        textInRect({card.x + 56 * u, card.y + 38 * u, card.width - 66 * u, 46 * u}, grandmaster.empty() ? "" : summary,
                   "menu_lucida", 13 * BrowserToLogical * FaithfulFontScale, 0xff9ab3aeu);

        if (cardInput.activated)
        {
            m_classPreviewId = classIds[index];
            m_tableScroll = 0;
        }
    }

    m_popupContentHeight = ((classIds.size() + 1) / 2) * (CardHeight + 10) * BrowserToLogical;
    setDesignClip(std::nullopt);

    // The previewed class (ClassInfoPanel.h): its picture and name, then its description, traits and line's mastery
    // table for this race, which scroll together.
    const std::string previewName = table.classNameForId(m_classPreviewId).value_or(selectedClassName());
    const float panelX = X + 790;
    const float panelWidth = W - 790 - 44;
    NewGameScreenClassCanvas canvas(*this);
    const ClassInfoPanel::Content content =
        ClassInfoPanel::classContent(m_pGameData->characterInspectTable(), previewName);
    ClassInfoPanel::drawTitle(canvas, content, panelX, Y + 92, 360);
    const std::string &previewClass = content.name;
    const bool keep = m_classPreviewId == m_state.selectedClassId && m_state.lostClassName.empty();

    if (button("class-choose", sheetRect(panelX + panelWidth - 250, Y + 96, 250, 40),
               keep ? Engine::tr("Keep {class}", {{"class", previewClass}})
                    : Engine::tr("Choose {class}", {{"class", previewClass}}),
               "button_primary"))
    {
        if (!keep)
        {
            m_state.selectedClassId = m_classPreviewId;
            m_state.lostClassName.clear();
            refreshSkillChoices(true);
        }

        m_sheetPopup = SheetPopup::None;
        return;
    }

    constexpr float DetailTop = Y + 148;
    constexpr float TableGap = 10;
    const Rect viewport = sheetRect(panelX, DetailTop, panelWidth, Y + H - 34 - DetailTop);
    scrollViewport(viewport, m_tableContentHeight, m_tableScroll, 50);
    setDesignClip(viewport);
    const float detailY = DetailTop - m_tableScroll / BrowserToLogical;
    const float textHeight = ClassInfoPanel::drawText(canvas, content, panelX, detailY, panelWidth - 14);
    const float tableHeight = ClassInfoPanel::drawLineTable(canvas, table,
        {previewName, candidate.raceId, previewName, {}, ruledClassReach(candidate.raceId)}, panelX,
        detailY + textHeight + TableGap, panelWidth - 14);
    m_tableContentHeight = (textHeight + TableGap + tableHeight) * BrowserToLogical;
    setDesignClip(std::nullopt);
}

void NewGameScreen::drawMasteryTablePopup()
{
    constexpr float X = 70;
    constexpr float Y = 40;
    constexpr float W = 1460;
    constexpr float H = 820;

    if (!drawPopupFrame(Engine::tr("Mastery Table"), X, Y, W, H))
    {
        return;
    }

    sheetText(sheetRect(X + 330, Y + 38, 900, 34),
              upperCase(raceDisplayName(selectedCandidate().raceName) + " · "
                        + Engine::localize(displayClassName(selectedClassName()), "class") + " · "
                        + Engine::tr("starting class and its promotions, shaded where a promotion adds rank")),
              "menu_lucida", 12, CaptionText);
    const float tableTop = Y + 96;
    const Rect viewport = sheetRect(X + 44, tableTop, W - 88, H - 130);
    scrollViewport(viewport, m_popupContentHeight, m_popupScroll, 60);
    setDesignClip(viewport);
    NewGameScreenClassCanvas canvas(*this);
    const float height = m_pGameData == nullptr ? 0.0f
        : ClassInfoPanel::drawLineTable(canvas, m_pGameData->classSkillTable(),
              {selectedClassName(), selectedCandidate().raceId, selectedClassName(), {},
                  ruledClassReach(selectedCandidate().raceId)}, X + 44,
              tableTop - m_popupScroll / BrowserToLogical, W - 88 - 20);
    m_popupContentHeight = height * BrowserToLogical;
    setDesignClip(std::nullopt);
}

void NewGameScreen::drawPartyBoard()
{
    constexpr float X = 56;
    constexpr float Y = 26;
    constexpr float W = 1488;
    constexpr float H = 848;

    if (!drawPopupFrame(Engine::tr("Party Skills"), X, Y, W, H) || m_pGameData == nullptr)
    {
        return;
    }

    const float u = sheetPx(1);
    const std::vector<CreationPartyMember> members = creationPartyMembers();
    const CreationPartyCoverage coverage = ruledPartyCoverage(members);
    sheetText(sheetRect(X + 300, Y + 38, 900, 34),
              upperCase(Engine::tr("Party covers {covered} of {reachable} reachable skills · {grandmaster} to "
                                   "Grandmaster",
                                   {{"covered", coverage.covered}, {"reachable", coverage.reachable},
                                    {"grandmaster", coverage.grandmaster}})
                        + " · " + Engine::tr("click a circle to choose")),
              "menu_lucida", 12, CaptionText);

    const std::array<std::vector<std::string>, 2> halves = {{{"Weapons", "Armour", "Racial"}, {"Magic", "Misc"}}};
    const float halfWidth = (W - 88 - 20) / 2;
    std::string hovered;
    size_t hoveredSlot = 0;
    Rect hoveredRect;

    for (size_t half = 0; half < halves.size(); ++half)
    {
        const float left = X + 44 + half * (halfWidth + 20);
        constexpr float SkillColumn = 180;
        constexpr float PartyColumn = 56;
        const float memberColumn = (halfWidth - SkillColumn - PartyColumn) / std::max<size_t>(1, members.size());
        float y = Y + 96;

        // The member columns: portrait and class.
        for (size_t slot = 0; slot < members.size(); ++slot)
        {
            const CreationState &state = slot == m_activePartySlot ? m_state : m_partyStates[slot];
            const float cx = left + SkillColumn + slot * memberColumn + memberColumn / 2;

            if (const CharacterDollEntry *pEntry = characterEntryForState(state);
                pEntry != nullptr && !state.lostPortrait)
            {
                const Rect thumb = sheetRect(cx - 18, y, 36, 46);
                drawTexture(portraitTextureNameForEntry(*pEntry), thumb);
                outline(thumb, slot == m_activePartySlot ? Gold : PortraitEdge);
            }

            sheetText(sheetRect(cx - memberColumn / 2, y + 48, memberColumn, 18),
                      members[slot].className.empty()
                          ? Engine::tr("choose a class")
                          : Engine::localize(displayClassName(members[slot].className), "class"),
                      "menu_lucida", 11, members[slot].className.empty() ? WarnText : 0xff92abb2u, 0);
        }

        sheetText(sheetRect(left + halfWidth - PartyColumn, y + 30, PartyColumn, 18), upperCase(Engine::tr("Party")),
                  "menu_lucida", 11,
                  CaptionText, 0);
        y += 72;

        for (const CreationSkillGroup &group : creationSkillGroups())
        {
            if (std::find(halves[half].begin(), halves[half].end(), group.title) == halves[half].end())
            {
                continue;
            }

            bool headerDrawn = false;

            for (const std::string &skill : group.skills)
            {
                std::vector<CreationSkillReach> reaches;
                std::vector<CreationSkillState> states;
                SkillMastery partyBest = SkillMastery::None;
                SkillMastery coveredBest = SkillMastery::None;
                bool covered = false;

                for (const CreationPartyMember &member : members)
                {
                    reaches.push_back(ruledSkillReach(member.className, member.raceId, skill));
                    states.push_back(creationSkillState(member.fixedSkills, member.optionalSkills, member.chosenSkills,
                                                        reaches.back(), skill));
                    partyBest = std::max(partyBest, reaches.back().best);

                    if (states.back() == CreationSkillState::Fixed || states.back() == CreationSkillState::Chosen)
                    {
                        covered = true;
                        coveredBest = std::max(coveredBest, reaches.back().best);
                    }
                }

                if (partyBest == SkillMastery::None)
                {
                    continue;
                }

                if (!headerDrawn)
                {
                    sheetText(sheetRect(left, y + 4, halfWidth, 16), upperCase(Engine::tr(group.title)), "menu_lucida",
                              11,
                              CaptionText);
                    y += 22;
                    headerDrawn = true;
                }

                constexpr float RowHeight = 23;
                const Rect row = sheetRect(left, y, halfWidth, RowHeight);
                drawSolidRect({row.x, row.y + row.height - 1 * u, row.width, std::max(1.0f, designScale() * 0.5f)},
                              0x09ffffffu);

                if (covered)
                {
                    glyph("diamond", sheetRect(left + 2, y + 8, 7, 7), MarkerGold);
                }

                sheetText(sheetRect(left + 14, y, SkillColumn - 16, RowHeight),
                          Engine::localize(displaySkillName(skill)), "menu_arrus", 16,
                          covered ? 0xffcce8f3u : 0xff858f8fu);

                for (size_t slot = 0; slot < members.size(); ++slot)
                {
                    const Rect cell = sheetRect(left + SkillColumn + slot * memberColumn + 2, y + 1, memberColumn - 4,
                                                RowHeight - 2);
                    const CreationSkillState state = states[slot];
                    const uint32_t colour = masteryColour(reaches[slot].best);

                    if (slot == m_activePartySlot)
                    {
                        drawSolidRect(cell, 0x147ec2e2u);
                    }

                    const bool choosable = state == CreationSkillState::Option || state == CreationSkillState::Chosen;
                    const Hotspot cellInput = hotspot("board-" + std::to_string(slot) + skill, cell,
                                                      state != CreationSkillState::Never);
                    const Rect mark{cell.x + cell.width / 2 - 6 * u, cell.y + cell.height / 2 - 6 * u, 12 * u, 12 * u};

                    switch (state)
                    {
                    case CreationSkillState::Fixed:
                        drawSolidRect(cell, 0x802a4b5au);
                        glyph("diamond", mark, colour);
                        break;
                    case CreationSkillState::Chosen:
                        outline(cell, 0xff9ed2e6u);
                        glyph("check", mark, colour);
                        break;
                    case CreationSkillState::Option:
                        outline(cell, cellInput.hovered ? HoverEdge : 0xff556c6fu);
                        glyph("ring", mark, colour);
                        break;
                    case CreationSkillState::Later:
                        glyph("dot", {mark.x + 3 * u, mark.y + 3 * u, 6 * u, 6 * u}, colour);
                        break;
                    case CreationSkillState::Never:
                        break;
                    }

                    if (cellInput.hovered)
                    {
                        hovered = skill;
                        hoveredSlot = slot;
                        hoveredRect = cell;
                    }

                    if (cellInput.activated && choosable)
                    {
                        toggleOptionalSkillForSlot(slot, skill);
                    }
                }

                const Rect party = sheetRect(left + halfWidth - PartyColumn, y, PartyColumn, RowHeight);

                if (covered)
                {
                    glyph("diamond", {party.x + party.width / 2 - 6 * u, party.y + party.height / 2 - 6 * u, 12 * u,
                                      12 * u},
                          masteryColour(coveredBest));
                }
                else
                {
                    sheetText(party, "-", "menu_lucida", 14, 0xff4a504au, 0);
                }

                y += RowHeight;
            }
        }
    }

    sheetText(sheetRect(X + 44, Y + H - 62, W - 88, 22),
              Engine::tr("Diamond: starts with it · tick: chosen · circle: can pick · dot: a teacher later · colour: "
                         "the best mastery it reaches (grey Normal, white Expert, turquoise Master, gold Grandmaster)"),
              "menu_lucida", 12, CaptionText, 0);

    if (hovered != m_hoverSkill || hoveredSlot != m_hoverSkillSlot)
    {
        m_hoverSkill = hovered;
        m_hoverSkillSlot = hoveredSlot;
        m_hoverSkillSeconds = 0;
    }
    else if (!hovered.empty())
    {
        m_hoverSkillSeconds += m_frameSeconds;
    }

    if (!hovered.empty() && (m_hoverSkillSeconds >= SkillCardDelaySeconds || rightMouseDown()))
    {
        drawCreationSkillCard(hoveredSlot, hovered, hoveredRect);
    }
}
} // namespace OpenYAMM::Game
