#include "game/ui/GameplayBuffHud.h"

#include "game/party/WorldSpells.h"
#include "engine/Localization.h"
#include "game/ui/GameplaySoloHud.h"
#include "game/ui/GameplayUiSkin.h"
#include "game/ui/MinimapClusterLayout.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/party/SkillData.h"
#include "game/rules/GameRules.h"
#include "game/tables/SpellTable.h"
#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
const std::array<const char *, CharacterBuffCount> GameplayPersonalBuffNames = {{
    Engine::trNoop("Bless").data(), Engine::trNoop("Fate").data(), Engine::trNoop("Preservation").data(),
    Engine::trNoop("Regeneration").data(), Engine::trNoop("Hammerhands").data(),
    Engine::trNoop("Pain Reflection").data(), Engine::trNoop("Fire Aura").data(),
    Engine::trNoop("Vampiric Weapon").data(), Engine::trNoop("Mistform").data(), Engine::trNoop("Glamour").data(),
    Engine::trNoop("Haste").data(), Engine::trNoop("Heroism").data(), Engine::trNoop("Shield").data(),
    Engine::trNoop("Stoneskin").data(), Engine::trNoop("Water Breathing").data(), Engine::trNoop("Temp Might").data(),
    Engine::trNoop("Temp Intellect").data(), Engine::trNoop("Temp Personality").data(),
    Engine::trNoop("Temp Endurance").data(), Engine::trNoop("Temp Speed").data(),
    Engine::trNoop("Temp Accuracy").data(), Engine::trNoop("Temp Luck").data(),
    Engine::trNoop("Fire Resistance").data(), Engine::trNoop("Air Resistance").data(),
    Engine::trNoop("Water Resistance").data(), Engine::trNoop("Earth Resistance").data(),
    Engine::trNoop("Mind Resistance").data(), Engine::trNoop("Body Resistance").data()
}};

std::vector<GameplayAuraLine> gameplayUnslottedAuraLines(
    const Party &party,
    const Character &member,
    const SpellTable *pSpellTable)
{
    const SpellRules &rules = gameRulesFor(&party).spells;
    std::vector<GameplayAuraLine> lines;

    for (const uint32_t spellId : rules.heldAurasWithoutBuffSlot(party))
    {
        const SpellEntry *pSpell = pSpellTable != nullptr ? pSpellTable->findById(int(spellId)) : nullptr;
        lines.push_back({pSpell != nullptr ? Engine::localize(partySpellName(&party, member, *pSpell), "spell")
                                    : Engine::tr("Aura"),
            rules.heldBuffText(party, spellId).value_or(Engine::tr("Held"))});
    }

    return lines;
}

std::vector<GameplayPotionEffectLine> gameplayPotionEffectLines(const Character &member, const SpellTable *pSpellTable)
{
    static constexpr std::array<std::string_view, size_t(CharacterCondition::Count)> ConditionNames = {
        Engine::trNoop("Curse"), Engine::trNoop("Weakness"), Engine::trNoop("Sleep"), Engine::trNoop("Fear"),
        Engine::trNoop("Drunkenness"), Engine::trNoop("Insanity"), Engine::trNoop("Poison"),
        Engine::trNoop("Disease"), Engine::trNoop("Poison"), Engine::trNoop("Disease"), Engine::trNoop("Poison"),
        Engine::trNoop("Disease"), Engine::trNoop("Paralysis"), Engine::trNoop("Unconsciousness"),
        Engine::trNoop("Death"), Engine::trcNoop("condition", "Stone"), Engine::trNoop("Eradication"),
        Engine::trNoop("Zombie"),
    };
    std::vector<GameplayPotionEffectLine> lines;
    std::vector<std::string_view> immuneNames;
    std::string immunities;
    float immunitySeconds = 0;
    uint32_t firstImmunity = 0;

    for (const TimedPotionEffect &effect : member.rulesetState.potionEffects)
    {
        if (effect.remainingSeconds <= 0)
        {
            continue;
        }

        switch (effect.kind)
        {
            case TimedPotionEffect::Kind::Immunity:
                // Poison and disease stages read as one immunity each.
                if (effect.key < ConditionNames.size()
                    && std::find(immuneNames.begin(), immuneNames.end(), ConditionNames[effect.key])
                        == immuneNames.end())
                {
                    firstImmunity = immuneNames.empty() ? effect.key : firstImmunity;
                    immuneNames.push_back(ConditionNames[effect.key]);
                    immunities += (immunities.empty() ? "" : Engine::tr(", "))
                        + Engine::localize(ConditionNames[effect.key], "condition");
                }

                immunitySeconds = std::max(immunitySeconds, effect.remainingSeconds);
                break;
            case TimedPotionEffect::Kind::Aura:
            {
                const SpellEntry *pSpell = pSpellTable != nullptr ? pSpellTable->findById(int(effect.key)) : nullptr;
                const std::string effectName =
                    pSpell != nullptr ? Engine::localize(pSpell->name, "spell") : Engine::tr("Aura");
                lines.push_back({Engine::tr("{effect} (potion)", {{"effect", effectName}}),
                    effect.remainingSeconds, effect.kind, effect.key});
                break;
            }
            case TimedPotionEffect::Kind::SkillBonus:
            {
                const std::optional<std::string> skill = skillNameForSkillId(effect.key);
                const std::string skillName =
                    skill ? Engine::localize(displaySkillName(*skill), "skill") : Engine::tr("Skill");
                lines.push_back({Engine::tr("{skill} +{amount} (potion)",
                                     {{"skill", skillName}, {"amount", int64_t(effect.amount)}}),
                    effect.remainingSeconds, effect.kind, effect.key});
                break;
            }
            case TimedPotionEffect::Kind::Regeneration:
                lines.push_back(
                    {Engine::tr("Regeneration (potion)"), effect.remainingSeconds, effect.kind, effect.key});
                break;
        }
    }

    if (!immunities.empty())
    {
        lines.push_back({Engine::tr("Immune to {conditions}", {{"conditions", immunities}}), immunitySeconds,
            TimedPotionEffect::Kind::Immunity, firstImmunity});
    }

    return lines;
}

std::string gameplayBuffShortTime(float remainingSeconds)
{
    const int seconds = static_cast<int>(std::ceil(remainingSeconds));
    return seconds >= 3600 ? std::to_string((seconds + 3599) / 3600) + "h"
        : seconds >= 60 ? std::to_string((seconds + 59) / 60) + "m" : std::to_string(seconds) + "s";
}

bool gameplayBuffMedallionShown(const Party &party, GameplayBuffPresentation presentation)
{
    for (size_t i = 0; i < PartyBuffCount; ++i)
    {
        if (GameplayBuffHudDefinitions[i].presentation == presentation
            && party.hasPartyBuff(static_cast<PartyBuffId>(i)))
        {
            return true;
        }
    }
    return false;
}

std::optional<PartyBuffId> gameplayBuffMedallionExpiring(const Party &party, GameplayBuffPresentation presentation)
{
    std::optional<PartyBuffId> soonest;
    for (size_t i = 0; i < PartyBuffCount; ++i)
    {
        const PartyBuffId id = static_cast<PartyBuffId>(i);
        const PartyBuffState *pBuff = party.partyBuff(id);
        // A held aura (MAW) lasts while it is held: it never warns.
        if (GameplayBuffHudDefinitions[i].presentation != presentation || pBuff == nullptr
            || pBuff->remainingSeconds > GameplayBuffExpiryWarningSeconds
            || gameRulesFor(&party).spells.heldBuffText(party, pBuff->spellId))
        {
            continue;
        }
        if (!soonest || pBuff->remainingSeconds < party.partyBuff(*soonest)->remainingSeconds)
        {
            soonest = id;
        }
    }
    return soonest;
}

namespace
{
// A medallion's well: the circle its panel layers are clipped to (half the ring further out, under the rim), and the
// panel's 128-unit box over it.
struct MedallionWell
{
    GameplayUiViewportRect clip;
    GameplayResolvedHudLayoutElement panel;
};

MedallionWell medallionWell(const GameplayResolvedHudLayoutElement &medallion)
{
    const float diameter = medallion.width;
    const float ring = diameter * MinimapCluster::MedallionRing;
    const float inner = diameter - 2 * ring;
    const float clip = inner + ring;
    const float box = inner * MinimapCluster::MedallionPanelOverscan;
    const float centerX = medallion.x + diameter * 0.5f;
    const float centerY = medallion.y + medallion.height * 0.5f;
    return {{centerX - clip * 0.5f, centerY - clip * 0.5f, clip, clip},
        {centerX - box * 0.5f, centerY - box * 0.5f, box, box, medallion.scale}};
}

GameplayResolvedHudLayoutElement medallionArt(const GameplayResolvedHudLayoutElement &medallion)
{
    const float side = medallion.width * MinimapCluster::MedallionArtCanvas;
    return {medallion.x - (side - medallion.width) * 0.5f, medallion.y - (side - medallion.height) * 0.5f, side, side,
        medallion.scale};
}

// One atlas cell at its place in the panel's 128-unit box, clipped to the well's circle.
void renderBuffLayer(GameplayScreenRuntime &context, const char *pAsset, const GameplayBuffHudRegion &uv,
    const GameplayBuffHudRegion &placement, const MedallionWell &well)
{
    const std::optional<GameplayHudTextureHandle> texture = context.gameplayUiRuntime().ensureHudTextureLoaded(pAsset);
    if (!texture || placement.width <= 0 || placement.height <= 0)
    {
        return;
    }
    const float unit = well.panel.width / 128;
    const float layerX = well.panel.x + placement.x * unit;
    const float layerY = well.panel.y + placement.y * unit;
    const float uPerPixel = uv.width / (placement.width * unit);
    const float vPerPixel = uv.height / (placement.height * unit);
    const GameplayUiViewportRect &clip = well.clip;
    context.gameplayUiRuntime().submitHudTexturedEllipseCropped(texture->textureHandle, clip,
        uv.x + (clip.x - layerX) * uPerPixel, uv.y + (clip.y - layerY) * vPerPixel,
        uv.x + (clip.x + clip.width - layerX) * uPerPixel, uv.y + (clip.y + clip.height - layerY) * vPerPixel,
        uv.x, uv.y, uv.x + uv.width, uv.y + uv.height);
}

void renderBuffLayer(GameplayScreenRuntime &context, const GameplayBuffHudLayer &layer, const MedallionWell &well)
{
    renderBuffLayer(context, layer.pAsset, layer.uv, layer.placement, well);
}

// The expiry tag under a medallion: its soonest buff's icon and time on a small ember plate.
void renderMedallionTag(GameplayScreenRuntime &context, const Party &party,
    const GameplayResolvedHudLayoutElement &medallion, PartyBuffId id)
{
    const float scale = medallion.scale;
    const MinimapCluster::Rect unitRect = MinimapCluster::medallionTag(
        {0, 0, MinimapCluster::MedallionDiameter, MinimapCluster::MedallionDiameter});
    const GameplayResolvedHudLayoutElement tag = {medallion.x + unitRect.x * scale, medallion.y + unitRect.y * scale,
        unitRect.width * scale, unitRect.height * scale, scale};
    const std::optional<GameplayHudPaletteColor> fill = context.gameplayUiRuntime().ensureHudPaletteColor(0xe6061228u);
    const std::optional<GameplayHudPaletteColor> edge = context.gameplayUiRuntime().ensureHudPaletteColor(0xff2a78c7u);
    if (fill && edge)
    {
        const float stroke = std::max(1.0f, scale * 0.35f);
        context.submitHudQuadBatch({gameplayHudPaletteQuad(*fill, tag.x, tag.y, tag.width, tag.height),
            gameplayHudPaletteQuad(*edge, tag.x, tag.y, tag.width, stroke),
            gameplayHudPaletteQuad(*edge, tag.x, tag.y + tag.height - stroke, tag.width, stroke),
            gameplayHudPaletteQuad(*edge, tag.x, tag.y, stroke, tag.height),
            gameplayHudPaletteQuad(*edge, tag.x + tag.width - stroke, tag.y, stroke, tag.height)});
    }
    const float icon = 5.6f * scale;
    GameplayUiSkin::renderTexture(context, GameplayBuffHudDefinitions[size_t(id)].pIcon,
        {tag.x + 1.2f * scale, tag.y + (tag.height - icon) * 0.5f, icon, icon, scale});
    UiLayoutManager::LayoutElement label;
    label.fontName = "Lucida";
    label.textColorAbgr = 0xffa8d9ffu;
    label.textScale = 0.5f;
    label.textAlignX = UiLayoutManager::TextAlignX::Center;
    label.textAlignY = UiLayoutManager::TextAlignY::Middle;
    const float textX = tag.x + 1.2f * scale + icon;
    context.renderLayoutLabel(label, {textX, tag.y, tag.x + tag.width - textX, tag.height, scale},
        gameplayBuffShortTime(party.partyBuff(id)->remainingSeconds));
}

// Today's skull or armour-doll panel inside a brass medallion on the minimap's left rim (MinimapClusterLayout.h),
// while a buff of its own is active: the same layers in the same order, clipped to the round well.
void renderBuffMedallion(GameplayScreenRuntime &context, const Party &party, GameplayBuffPresentation presentation,
    int width, int height)
{
    const char *pId = gameplayBuffPanelLayoutId(presentation);
    if (pId == nullptr || !gameplayBuffMedallionShown(party, presentation))
    {
        return;
    }
    const UiLayoutManager::LayoutElement *pLayout = context.findHudLayoutElement(pId);
    const std::optional<GameplayResolvedHudLayoutElement> rect =
        context.resolveHudLayoutElement(pId, width, height, 0, 0);
    if (pLayout == nullptr || !rect)
    {
        return;
    }
    const MedallionWell well = medallionWell(*rect);
    GameplayUiSkin::renderTexture(context, "obsidian_hud_medallion", medallionArt(*rect));
    const GameplayBuffHudLayer *pBase = nullptr;
    // Light and clouds sit behind the skull; Stoneskin replaces the base without covering those effects.
    for (size_t i = 0; i < PartyBuffCount; ++i)
    {
        const GameplayBuffHudDefinition &definition = GameplayBuffHudDefinitions[i];
        // Wizard Eye's layer blinks in its last minutes (gameplayBuffIndicatorLit, OY-508).
        if (definition.presentation != presentation || !party.hasPartyBuff(static_cast<PartyBuffId>(i))
            || !gameplayBuffIndicatorLit(party, static_cast<PartyBuffId>(i)))
        {
            continue;
        }
        if (definition.pLayer != nullptr)
        {
            if (definition.pLayer->pass == GameplayBuffHudLayerPass::Underlay)
            {
                renderBuffLayer(context, *definition.pLayer, well);
            }
            else if (definition.pLayer->pass == GameplayBuffHudLayerPass::Base)
            {
                pBase = definition.pLayer;
            }
        }
    }
    if (pBase != nullptr)
    {
        renderBuffLayer(context, *pBase, well);
    }
    else
    {
        renderBuffLayer(context, pLayout->primaryAsset.c_str(), {0, 0, 1, 1}, {0, 0, 128, 128}, well);
    }
    for (size_t i = 0; i < PartyBuffCount; ++i)
    {
        const GameplayBuffHudDefinition &definition = GameplayBuffHudDefinitions[i];
        if (definition.presentation == presentation && definition.pLayer != nullptr
            && definition.pLayer->pass == GameplayBuffHudLayerPass::Overlay
            && party.hasPartyBuff(static_cast<PartyBuffId>(i))
            && gameplayBuffIndicatorLit(party, static_cast<PartyBuffId>(i)))
        {
            renderBuffLayer(context, *definition.pLayer, well);
        }
    }
    // Badges (Glamour) keep the panel's direction from its centre, pulled in to lie whole inside the well.
    for (size_t i = 0; i < PartyBuffCount; ++i)
    {
        const GameplayBuffHudDefinition &definition = GameplayBuffHudDefinitions[i];
        if (definition.presentation == presentation && definition.pLayer == nullptr && definition.cornerBadge
            && party.hasPartyBuff(static_cast<PartyBuffId>(i)))
        {
            // The panel element is 60 units with a 12-unit badge: 25.6 of the 128-unit box.
            const float size = well.panel.width * 0.2f;
            const float directionX = definition.badgeX + 6 - 30;
            const float directionY = definition.badgeY + 6 - 30;
            const float length = std::max(1.0f, std::hypot(directionX, directionY));
            const float reach = well.clip.width * 0.5f - size * 0.8f;
            const float centerX = well.clip.x + well.clip.width * 0.5f + directionX / length * reach;
            const float centerY = well.clip.y + well.clip.height * 0.5f + directionY / length * reach;
            const GameplayResolvedHudLayoutElement badge = {centerX - size * 0.5f, centerY - size * 0.5f, size, size,
                rect->scale};
            GameplayUiSkin::renderTexture(context, "obsidian_hud_buff_normal", badge);
            GameplayUiSkin::renderTexture(context, definition.pIcon, badge);
        }
    }
    // The rim over the layers; amber while one of its buffs ends within ten minutes, with the soonest one's tag.
    const std::optional<PartyBuffId> expiring = gameplayBuffMedallionExpiring(party, presentation);
    GameplayUiSkin::renderTexture(context, expiring ? "obsidian_hud_medallion_rim_warn" : "obsidian_hud_medallion_rim",
        medallionArt(*rect));
    if (expiring)
    {
        renderMedallionTag(context, party, *rect, *expiring);
    }
}
}

std::vector<GameplayBuffHudEntry> gameplayBuffHudEntries(GameplayScreenRuntime &context, int width, int height)
{
    std::vector<GameplayBuffHudEntry> result;
    const Party *pParty = context.partyReadOnly();
    if (pParty == nullptr)
    {
        return result;
    }
    const std::vector<PartyBuffId> ids = sortedGameplaySpecialBuffs(*pParty);
    const std::optional<GameplayResolvedHudLayoutElement> first =
        context.resolveHudLayoutElement("ObsidianPartyBuff1", width, height, 0, 0);
    if (!first)
    {
        return result;
    }
    for (size_t i = 0; i < std::min(ids.size(), size_t{4}); ++i)
    {
        GameplayResolvedHudLayoutElement rect = *first;
        rect.x += i * 29.333333f * rect.scale;
        result.push_back({ids[i], rect});
    }
    if (context.interactionState().partyBuffPopupOpen && ids.size() > 4)
    {
        for (size_t i = 4; i < ids.size(); ++i)
        {
            GameplayResolvedHudLayoutElement rect = *first;
            rect.x += (8.0f + (i - 4) % 6 * 29.333333f) * rect.scale;
            rect.y += (45.0f + (i - 4) / 6 * 35.0f) * rect.scale;
            result.push_back({ids[i], rect});
        }
    }
    return result;
}

void renderGameplayBuffHud(GameplayScreenRuntime &context, int width, int height)
{
    const Party *pParty = context.partyReadOnly();
    if (pParty == nullptr)
    {
        return;
    }
    // A solo run shows its buffs in the unit frame's rows (GameplaySoloHud).
    if (context.soloHud())
    {
        return;
    }
    renderBuffMedallion(context, *pParty, GameplayBuffPresentation::Skull, width, height);
    renderBuffMedallion(context, *pParty, GameplayBuffPresentation::Hero, width, height);
    const std::vector<PartyBuffId> ids = sortedGameplaySpecialBuffs(*pParty);
    const std::vector<GameplayBuffHudEntry> entries = gameplayBuffHudEntries(context, width, height);
    if (entries.empty())
    {
        context.interactionState().partyBuffPopupOpen = false;
        return;
    }
    if (entries.size() > 4)
    {
        const GameplayResolvedHudLayoutElement &first = entries.front().rect;
        GameplayUiSkin::renderPanel(context, {first.x - 3 * first.scale, first.y + 34 * first.scale,
            194 * first.scale, (25 + std::ceil((ids.size() - 4) / 6.0f) * 35) * first.scale, first.scale});
    }
    for (const GameplayBuffHudEntry &entry : entries)
    {
        const GameplayResolvedHudLayoutElement &rect = entry.rect;
        const PartyBuffState *pBuff = pParty->partyBuff(entry.id);
        GameplayUiSkin::renderTexture(context, "obsidian_hud_buff_normal", rect);
        GameplayUiSkin::renderTexture(context, GameplayBuffHudDefinitions[size_t(entry.id)].pIcon,
            {rect.x + 3.2f * rect.scale, rect.y + 1.6f * rect.scale, 19.2f * rect.scale,
                19.2f * rect.scale, rect.scale});
        const int seconds = static_cast<int>(std::ceil(pBuff->remainingSeconds));
        const std::string duration = gameplayBuffShortTime(pBuff->remainingSeconds);
        UiLayoutManager::LayoutElement timer;
        timer.fontName = "SMALLNUM";
        timer.textColorAbgr = seconds < 30 ? GameplayUiSkin::Low : GameplayUiSkin::Ivory;
        timer.textScale = 0.34285714f;
        timer.textAlignX = UiLayoutManager::TextAlignX::Center;
        timer.textAlignY = UiLayoutManager::TextAlignY::Middle;
        context.renderLayoutLabel(timer, {rect.x, rect.y + 22.4f * rect.scale,
            rect.width, 6.4f * rect.scale, rect.scale}, duration);
    }
    if (ids.size() > 4)
    {
        const std::optional<GameplayResolvedHudLayoutElement> rect =
            context.resolveHudLayoutElement("ObsidianPartyBuffOverflow", width, height, 0, 0);
        const UiLayoutManager::LayoutElement *pLayout = context.findHudLayoutElement("ObsidianPartyBuffOverflow");
        if (rect && pLayout != nullptr)
        {
            GameplayUiSkin::renderTexture(context, pLayout->primaryAsset, *rect);
            context.renderLayoutLabel(*pLayout, *rect, "+" + std::to_string(ids.size() - 4));
        }
    }
}

std::optional<GameplayResolvedHudLayoutElement> gameplayBuffMedallionAt(GameplayScreenRuntime &context,
    const Party &party, GameplayBuffPresentation presentation, int width, int height, float x, float y)
{
    const char *pId = gameplayBuffPanelLayoutId(presentation);
    const std::optional<GameplayResolvedHudLayoutElement> rect = pId != nullptr
        && gameplayBuffMedallionShown(party, presentation)
        ? context.resolveHudLayoutElement(pId, width, height, 0, 0) : std::nullopt;
    if (!rect || std::hypot(x - rect->x - rect->width * 0.5f, y - rect->y - rect->height * 0.5f) > rect->width * 0.5f)
    {
        return std::nullopt;
    }
    return rect;
}

std::optional<GameplayBuffHudEntry> gameplayMovementBuffAtPoint(GameplayScreenRuntime &context,
    int width, int height, float x, float y)
{
    const Party *pParty = context.partyReadOnly();
    if (pParty == nullptr)
    {
        return std::nullopt;
    }
    for (const GameplayMovementIndicator &indicator : gameplayMovementIndicators(*pParty))
    {
        const std::optional<GameplayResolvedHudLayoutElement> rect =
            context.resolveHudLayoutElement(indicator.pLayoutId, width, height, 0, 0);
        if (rect && GameplayHudCommon::isPointerInsideResolvedElement(*rect, x, y))
        {
            return GameplayBuffHudEntry{indicator.buff, *rect};
        }
    }
    return std::nullopt;
}

GameplayHudPointerTarget gameplayBuffHudTarget(GameplayScreenRuntime &context,
    int width, int height, float x, float y)
{
    const Party *pParty = context.partyReadOnly();
    if (pParty == nullptr)
    {
        return {};
    }
    const bool gameplay = context.currentHudScreenState() == GameplayHudScreenState::Gameplay;
    for (size_t i = 0; i < pParty->members().size(); ++i)
    {
        const std::string id = std::string(gameplay ? "ObsidianPc" : "ObsidianOverlayPc")
            + std::to_string(i + 1) + "PersonalBuffs";
        const std::optional<GameplayResolvedHudLayoutElement> rect =
            context.resolveHudLayoutElement(id, width, height, 0, 0);
        if (rect && GameplayHudCommon::isPointerInsideResolvedElement(*rect, x, y))
        {
            for (size_t b = 0; b < CharacterBuffCount; ++b)
            {
                if (pParty->hasCharacterBuff(i, static_cast<CharacterBuffId>(b)))
                {
                    return {GameplayHudPointerTargetType::PersonalBuffs, i};
                }
            }

            if (!gameplayPotionEffectLines(pParty->members()[i], nullptr).empty()
                || !gameplayUnslottedAuraLines(*pParty, pParty->members()[i], nullptr).empty())
            {
                return {GameplayHudPointerTargetType::PersonalBuffs, i};
            }
        }
    }
    if (gameplay)
    {
        const std::optional<GameplayBuffHudEntry> movement = gameplayMovementBuffAtPoint(context, width, height, x, y);
        if (movement)
        {
            return {GameplayHudPointerTargetType::PartyBuff, size_t(movement->id)};
        }
        if (context.soloHud())
        {
            return GameplaySoloHud::buffTargetAt(context, width, height, x, y).value_or(GameplayHudPointerTarget{});
        }
        for (GameplayBuffPresentation panel : {GameplayBuffPresentation::Hero, GameplayBuffPresentation::Skull})
        {
            if (gameplayBuffMedallionAt(context, *pParty, panel, width, height, x, y))
            {
                return {GameplayHudPointerTargetType::PartyBuffPanel, size_t(panel)};
            }
        }
        const std::vector<PartyBuffId> ids = sortedGameplaySpecialBuffs(*pParty);
        const std::optional<GameplayResolvedHudLayoutElement> rect =
            context.resolveHudLayoutElement("ObsidianPartyBuffOverflow", width, height, 0, 0);
        if (ids.size() > 4 && rect && GameplayHudCommon::isPointerInsideResolvedElement(*rect, x, y))
        {
            return {GameplayHudPointerTargetType::BuffOverflow};
        }
        for (const GameplayBuffHudEntry &entry : gameplayBuffHudEntries(context, width, height))
        {
            if (GameplayHudCommon::isPointerInsideResolvedElement(entry.rect, x, y))
            {
                return {GameplayHudPointerTargetType::PartyBuff, size_t(entry.id)};
            }
        }
    }
    return {};
}
}
