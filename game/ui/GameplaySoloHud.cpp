#include "game/ui/GameplaySoloHud.h"

#include "game/rules/SoloTalents.h"

#include "engine/Localization.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/PartyHostileAlert.h"
#include "game/gameplay/SummoningSpellCasts.h"
#include "game/gameplay/TurnBasedCombatRuntime.h"
#include "game/items/QuickItemSlots.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SkillData.h"
#include "game/party/SpellIds.h"
#include "game/party/SummonerPets.h"
#include "game/gameplay/ClassAbilityLooks.h"
#include "game/rules/ClassAbilities.h"
#include "game/rules/ClassResources.h"
#include "game/rules/GameRules.h"
#include "game/tables/ItemTable.h"
#include "game/tables/SpellTable.h"
#include "game/ui/AloneEmblems.h"
#include "game/ui/GameplayBuffHud.h"
#include "game/ui/GameplayHudCommon.h"
#include "game/ui/GameplayMapProgressBar.h"
#include "game/ui/GameplayObsidianPainter.h"
#include "game/ui/GameplayPetHud.h"
#include "game/ui/GameplayPortraitGems.h"
#include "game/ui/GameplayUiRuntime.h"
#include "game/ui/GameplayUiSkin.h"
#include "game/ui/SoloHudLayout.h"

#include <SDL3/SDL_scancode.h>
#include <SDL3/SDL_timer.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
using GameplayObsidianColors::abgr;

constexpr uint32_t NameGold = abgr(0xf2d27a);
constexpr uint32_t Ivory = abgr(0xefe0bc);
constexpr uint32_t Muted = abgr(0xb8b49c);
constexpr uint32_t Dark = abgr(0x040708);
constexpr uint32_t BoxRule = abgr(0xa8925f, 0x66);
constexpr uint32_t Brass = abgr(0x8a7a52);
constexpr uint32_t Backing = abgr(0x161d1c);
constexpr uint32_t SlotFill = abgr(0x0b1012);
constexpr uint32_t EmptyFill = abgr(0x0a0e0f);
constexpr uint32_t EmptyEdge = abgr(0x4a4434);
constexpr uint32_t ManaText = abgr(0xa8d0ff);
constexpr uint32_t RecoveryShade = abgr(0x040608, 0x9c);
// A talent's cooldown shade, and the gold frame of a talent whose effect runs.
constexpr uint32_t CooldownShade = abgr(0x040608, 0xbc);
constexpr uint32_t TalentGold = abgr(0xf2d27a);
constexpr uint32_t NoManaVeil = abgr(0x2050c0, 0x60);
// The Arms path's rage: the veil on an ability it cannot pay yet.
constexpr uint32_t NoRageVeil = abgr(0xb5392f, 0x60);
// The rage arc round the medallion's right side: how far outside the ring it runs, its stroke, and its sweep from
// the foot up to the crown (degrees as the party frame's arcs: 90 is down, negative sweeps run up the right side).
constexpr float RageArcOut = 3.8f;
constexpr float RageArcStroke = 3.4f;
constexpr float RageArcStart = 85.0f;
constexpr float RageArcSweep = -165.0f;
constexpr uint32_t DebuffEdge = abgr(0xc6473a);
constexpr uint32_t TileEdge = abgr(0xa58f5f);
constexpr uint32_t TrailFill = abgr(0xe4c793);
constexpr uint32_t ShieldLine = abgr(0x4ad2f0);
// A buff tile's rim as it runs out (soloBuffExpiry): amber under an hour, red in its last ten minutes (game time).
constexpr uint32_t ExpirySoonEdge = abgr(0xf2b54a);
constexpr uint32_t ExpiryEndingEdge = abgr(0xff4a36);
constexpr uint32_t TextOutline = abgr(0x050708);
constexpr uint32_t ClassText = abgr(0xd9d2b6);

// The bar's keys: rebindable actions, the number keys 1-0 by default.
constexpr size_t BarKeyCount = 10;

KeyboardAction barAction(size_t slot)
{
    return KeyboardAction(size_t(KeyboardAction::ActionBar1) + slot);
}

// The Obsidian painter with its ellipse open to the solo HUD.
class SoloPainter : public GameplayObsidianPainter
{
public:
    using GameplayObsidianPainter::GameplayObsidianPainter;

    void oval(uint32_t colour, const Rect &box) const
    {
        ellipse(solid(colour), box);
    }

    Rect at(const SoloHudRect &rect) const
    {
        return this->rect(rect.x, rect.y, rect.width, rect.height);
    }
};

GameplayResolvedHudLayoutElement resolved(const GameplayObsidianRect &rect, float scale)
{
    return {rect.x, rect.y, rect.width, rect.height, scale};
}

// A brass ring drawn round a box, as the party frame's rims are.
void ring(GameplayScreenRuntime &context, const GameplayObsidianRect &box, float scale, float stroke)
{
    GameplayUiSkin::renderArc(context, resolved(box, scale), stroke, 0, 360, GameplayUiSkin::ArcMaterial::NormalRim);
}

// Text in a one-pixel dark outline, readable over the bright meter fills.
void outlinedText(const SoloPainter &painter, const std::string &font, float height, uint32_t colour,
    const std::string &value, float x, float y, int align = 0)
{
    const float pixel = 1.0f / std::max(0.01f, painter.scale());
    constexpr std::array<std::array<float, 2>, 8> Offsets = {{{-1, 0}, {1, 0}, {0, -1}, {0, 1}, {-1, -1}, {1, -1},
        {-1, 1}, {1, 1}}};
    // The eight copies together: two draws, not sixteen.
    std::vector<SoloPainter::Label> copies;
    copies.reserve(Offsets.size());
    for (const std::array<float, 2> &offset : Offsets)
    {
        copies.push_back({value, x + offset[0] * pixel, y + offset[1] * pixel, align});
    }
    painter.texts(font, height, TextOutline, copies);
    painter.text(font, height, colour, value, x, y, align);
}

// The alert glow's art: white, clear inside an oval at `inner` of the half size, brightest at its edge and fading out
// to the texture's border.
std::optional<GameplayHudTextureHandle> glowTexture(GameplayUiRuntime &ui, float inner)
{
    const std::string name = "__solo_alert_glow_" + std::to_string(int(std::lround(inner * 100)));
    const std::string signature = "v1";
    if (const std::optional<GameplayHudTextureHandle> cached = ui.findCachedDynamicHudTexture(name, signature))
    {
        return cached;
    }
    constexpr int Side = 128;
    constexpr float Ramp = 0.04f;
    std::vector<uint8_t> pixels(size_t(Side) * Side * 4, 255);
    for (int y = 0; y < Side; ++y)
    {
        for (int x = 0; x < Side; ++x)
        {
            const float dx = (x + 0.5f) / Side * 2 - 1;
            const float dy = (y + 0.5f) / Side * 2 - 1;
            const float radius = std::sqrt(dx * dx + dy * dy);
            float alpha = 0;
            if (radius >= 1)
            {
                alpha = 0;
            }
            else if (radius >= inner)
            {
                const float fade = 1 - (radius - inner) / (1 - inner);
                alpha = fade * fade;
            }
            else if (radius > inner - Ramp)
            {
                alpha = (radius - (inner - Ramp)) / Ramp;
            }
            pixels[(size_t(y) * Side + x) * 4 + 3] = uint8_t(std::lround(alpha * 255));
        }
    }
    const std::optional<GameplayHudTextureHandle> texture = ui.ensureDynamicHudTexture(name, Side, Side, pixels);
    if (texture)
    {
        ui.setDynamicHudTextureContentSignature(name, signature);
    }
    return texture;
}

// A soft glow round an oval (`band` wide), 0xrrggbb `colour` at `strength`: the medallion's alert and Frenzy.
void renderOvalGlow(GameplayScreenRuntime &context, const GameplayResolvedHudLayoutElement &oval, float band,
    uint32_t colour, float strength)
{
    if (oval.width <= 0 || oval.height <= 0 || band <= 0)
    {
        return;
    }
    const std::optional<GameplayHudTextureHandle> texture =
        glowTexture(context.gameplayUiRuntime(), oval.width / (oval.width + 2 * band));
    if (!texture)
    {
        return;
    }
    GameplayHudBatchQuad quad;
    quad.textureHandle = texture->textureHandle;
    quad.x = oval.x - band;
    quad.y = oval.y - band;
    quad.width = oval.width + 2 * band;
    quad.height = oval.height + 2 * band;
    quad.tintAbgr = abgr(colour, uint8_t(std::lround(255 * std::clamp(strength, 0.0f, 1.0f))));
    context.submitHudQuadBatch({quad});
}

// One tile of the buff rows: what it shows and where it points.
struct BuffTile
{
    uint32_t key = 0;
    std::string icon;
    std::optional<uint32_t> spellIcon;
    float remainingSeconds = 0;
    bool debuff = false;
    GameplayHudPointerTarget target;
    // A solo run's talent state (Onslaught, Cheat Death): an item icon (the talents' own), a count in the corner
    // (stacks), and a cooldown the tile shows dimmed. Their timers are seconds long, so their rims do not warn
    // (`expiryRim`): Onslaught would pulse all the time.
    std::string itemIcon;
    std::string corner;
    float cooldownSeconds = 0;
    bool expiryRim = true;
};

void drawItemIcon(GameplayScreenRuntime &context, const std::string &iconName, const GameplayObsidianRect &icon);
// The Upkeep slot's icon: the potion button's flask.
constexpr char UpkeepSlotIcon[] = "item178";

const char *characterBuffIcon(CharacterBuffId id)
{
    switch (id)
    {
        case CharacterBuffId::Bless: return "obsidian_buff_sbs02a";
        case CharacterBuffId::Fate: return "obsidian_buff_sbs03a";
        case CharacterBuffId::Preservation: return "obsidian_buff_sbl08a";
        case CharacterBuffId::Regeneration: return "obsidian_buff_sbb07a";
        case CharacterBuffId::FireAura: return "obsidian_buff_sbf08a";
        case CharacterBuffId::PainReflection:
        case CharacterBuffId::VampiricWeapon:
        case CharacterBuffId::Hammerhands: return "obsidian_buff_sbdk07a";
        case CharacterBuffId::Mistform: return "obsidian_buff_sba08a";
        case CharacterBuffId::Glamour: return "obsidian_buff_sbde01a";
        case CharacterBuffId::Haste: return "obsidian_buff_sbf05a";
        case CharacterBuffId::Heroism: return "obsidian_buff_sbs07a";
        case CharacterBuffId::Shield: return "obsidian_buff_sba06a";
        case CharacterBuffId::Stoneskin: return "obsidian_buff_sbe05a";
        case CharacterBuffId::WaterBreathing: return "obsidian_buff_sbw05a";
        case CharacterBuffId::FireResistance: return "obsidian_buff_sbf03a";
        case CharacterBuffId::AirResistance: return "obsidian_buff_sba03a";
        case CharacterBuffId::WaterResistance: return "obsidian_buff_sbw03a";
        case CharacterBuffId::EarthResistance: return "obsidian_buff_sbe03a";
        case CharacterBuffId::MindResistance: return "obsidian_buff_sbm03a";
        case CharacterBuffId::BodyResistance: return "obsidian_buff_sbb03a";
        default: return "obsidian_buff_sbl09a";
    }
}

// A timed potion effect's icon, as the buff it matches shows it: an aura potion as that buff (Haste, Heroism, Bless ...),
// regeneration as Regeneration, an immunity as the spell that cures its first condition; a skill bonus keeps the
// generic potion art.
BuffTile potionTile(const GameplayPotionEffectLine &line)
{
    BuffTile tile;
    tile.icon = "obsidian_buff_combat";
    switch (line.kind)
    {
        case TimedPotionEffect::Kind::Aura:
        {
            std::optional<CharacterBuffId> buff;
            switch (spellIdFromValue(line.key))
            {
                case SpellId::Haste: buff = CharacterBuffId::Haste; break;
                case SpellId::Heroism: buff = CharacterBuffId::Heroism; break;
                case SpellId::Bless: buff = CharacterBuffId::Bless; break;
                case SpellId::Fate: buff = CharacterBuffId::Fate; break;
                case SpellId::Shield: buff = CharacterBuffId::Shield; break;
                case SpellId::StoneSkin: buff = CharacterBuffId::Stoneskin; break;
                case SpellId::Preservation: buff = CharacterBuffId::Preservation; break;
                case SpellId::Regeneration: buff = CharacterBuffId::Regeneration; break;
                case SpellId::FireResistance: buff = CharacterBuffId::FireResistance; break;
                case SpellId::AirResistance: buff = CharacterBuffId::AirResistance; break;
                case SpellId::WaterResistance: buff = CharacterBuffId::WaterResistance; break;
                case SpellId::EarthResistance: buff = CharacterBuffId::EarthResistance; break;
                case SpellId::MindResistance: buff = CharacterBuffId::MindResistance; break;
                case SpellId::BodyResistance: buff = CharacterBuffId::BodyResistance; break;
                default: break;
            }
            if (buff)
            {
                tile.icon = characterBuffIcon(*buff);
            }
            else if (line.key != 0)
            {
                tile.spellIcon = line.key;
            }
            break;
        }
        case TimedPotionEffect::Kind::Regeneration:
            tile.icon = characterBuffIcon(CharacterBuffId::Regeneration);
            break;
        case TimedPotionEffect::Kind::Immunity:
        {
            std::optional<SpellId> cure;
            switch (CharacterCondition(line.key))
            {
                case CharacterCondition::Cursed: cure = SpellId::RemoveCurse; break;
                case CharacterCondition::Weak: cure = SpellId::CureWeakness; break;
                case CharacterCondition::Asleep: cure = SpellId::Awaken; break;
                case CharacterCondition::Fear: cure = SpellId::RemoveFear; break;
                case CharacterCondition::Insane: cure = SpellId::CureInsanity; break;
                case CharacterCondition::Paralyzed: cure = SpellId::CureParalysis; break;
                case CharacterCondition::PoisonWeak:
                case CharacterCondition::PoisonMedium:
                case CharacterCondition::PoisonSevere: cure = SpellId::CurePoison; break;
                case CharacterCondition::DiseaseWeak:
                case CharacterCondition::DiseaseMedium:
                case CharacterCondition::DiseaseSevere: cure = SpellId::CureDisease; break;
                default: break;
            }
            if (cure)
            {
                tile.spellIcon = spellIdValue(*cure);
            }
            break;
        }
        case TimedPotionEffect::Kind::SkillBonus:
            break;
    }
    return tile;
}

// The conditions the rows show (the medallion greys the face for the incapacitating ones): an icon each, from the
// enemy bars' debuff set, or the curing spell's icon where that set has none (poison, disease).
std::optional<BuffTile> conditionTile(CharacterCondition condition)
{
    BuffTile tile;
    tile.key = 300 + uint32_t(condition);
    tile.debuff = true;
    switch (condition)
    {
        case CharacterCondition::Cursed: tile.icon = "obsidian_debuff_dark_grasp"; break;
        case CharacterCondition::Weak: tile.icon = "obsidian_debuff_slow"; break;
        case CharacterCondition::Asleep: tile.icon = "obsidian_debuff_stun"; break;
        case CharacterCondition::Fear: tile.icon = "obsidian_debuff_fear"; break;
        case CharacterCondition::Drunk: tile.icon = "obsidian_debuff_charm"; break;
        case CharacterCondition::Insane: tile.icon = "obsidian_debuff_berserk"; break;
        case CharacterCondition::Paralyzed: tile.icon = "obsidian_debuff_paralyze"; break;
        case CharacterCondition::PoisonWeak:
        case CharacterCondition::PoisonMedium:
        case CharacterCondition::PoisonSevere: tile.spellIcon = spellIdValue(SpellId::CurePoison); break;
        case CharacterCondition::DiseaseWeak:
        case CharacterCondition::DiseaseMedium:
        case CharacterCondition::DiseaseSevere: tile.spellIcon = spellIdValue(SpellId::CureDisease); break;
        default: return std::nullopt;
    }
    return tile;
}

// The rows' contents, read from the party where they are drawn: party buffs (the movement ones keep their animated
// indicators), the member's own buffs and timed potion effects, then the conditions.
std::pair<std::vector<BuffTile>, std::vector<BuffTile>> buffTiles(const Party &party, size_t memberIndex,
    const Character &member)
{
    std::vector<BuffTile> buffs;
    std::vector<BuffTile> debuffs;
    for (size_t index = 0; index < PartyBuffCount; ++index)
    {
        const PartyBuffId id = PartyBuffId(index);
        const PartyBuffState *pBuff = party.partyBuff(id);
        const GameplayBuffHudDefinition &definition = GameplayBuffHudDefinitions[index];
        if (pBuff == nullptr || definition.presentation == GameplayBuffPresentation::Movement
            || definition.presentation == GameplayBuffPresentation::Special)
        {
            continue;
        }
        buffs.push_back({uint32_t(index), definition.pIcon, std::nullopt, pBuff->remainingSeconds, false,
            {GameplayHudPointerTargetType::PartyBuff, index}});
    }
    for (size_t index = 0; index < CharacterBuffCount; ++index)
    {
        const CharacterBuffState *pBuff = party.characterBuff(memberIndex, CharacterBuffId(index));
        if (pBuff == nullptr || !pBuff->active())
        {
            continue;
        }
        buffs.push_back({100 + uint32_t(index), characterBuffIcon(CharacterBuffId(index)), std::nullopt,
            pBuff->remainingSeconds, false, {GameplayHudPointerTargetType::PersonalBuffs, memberIndex}});
    }
    const std::vector<GameplayPotionEffectLine> potions = gameplayPotionEffectLines(member, nullptr);
    for (size_t index = 0; index < potions.size(); ++index)
    {
        BuffTile tile = potionTile(potions[index]);
        tile.key = 200 + uint32_t(index);
        tile.remainingSeconds = potions[index].remainingSeconds;
        tile.target = {GameplayHudPointerTargetType::PersonalBuffs, memberIndex};
        buffs.push_back(std::move(tile));
    }
    std::stable_sort(buffs.begin(), buffs.end(),
        [](const BuffTile &left, const BuffTile &right) { return left.remainingSeconds < right.remainingSeconds; });
    // A solo run's talents first: Onslaught's stacks while they last, and a bound Cheat Death (ready, protecting, or
    // its cooldown).
    const SoloTalentState &talents = member.talentState;
    std::vector<BuffTile> talentTiles;
    if (talents.onslaughtStacks > 0 && talents.onslaughtSeconds > 0.0f)
    {
        BuffTile tile;
        tile.key = 400;
        tile.itemIcon = "talent_onslaught";
        tile.remainingSeconds = talents.onslaughtSeconds;
        tile.corner = std::to_string(talents.onslaughtStacks);
        tile.expiryRim = false;
        tile.target = {GameplayHudPointerTargetType::PersonalBuffs, memberIndex};
        talentTiles.push_back(std::move(tile));
    }
    if (hasKeystone(member, "cheat_death"))
    {
        BuffTile tile;
        tile.key = 401;
        tile.itemIcon = "talent_cheat_death";
        tile.remainingSeconds = talents.cheatDeathSeconds;
        tile.cooldownSeconds = talents.cheatDeathSeconds > 0.0f ? 0.0f : talents.cheatDeathCooldown;
        tile.expiryRim = false;
        tile.target = {GameplayHudPointerTargetType::PersonalBuffs, memberIndex};
        talentTiles.push_back(std::move(tile));
    }
    buffs.insert(buffs.begin(), talentTiles.begin(), talentTiles.end());
    for (size_t index = 0; index < CharacterConditionCount; ++index)
    {
        if (member.conditions.test(index))
        {
            if (std::optional<BuffTile> tile = conditionTile(CharacterCondition(index)))
            {
                debuffs.push_back(*tile);
            }
        }
    }
    return {std::move(buffs), std::move(debuffs)};
}

// The sweep's whole for a tile: the longest remaining time seen while it has been shown.
float longestSeen(GameplayScreenRuntime &context, uint32_t key, float remaining)
{
    std::vector<std::pair<uint32_t, float>> &seen = context.interactionState().soloBuffLongestSeconds;
    for (std::pair<uint32_t, float> &entry : seen)
    {
        if (entry.first == key)
        {
            entry.second = std::max(entry.second, remaining);
            return entry.second;
        }
    }
    seen.emplace_back(key, remaining);
    return remaining;
}

void forgetUnshown(GameplayScreenRuntime &context, const std::vector<BuffTile> &shown)
{
    std::erase_if(context.interactionState().soloBuffLongestSeconds, [&shown](const std::pair<uint32_t, float> &entry)
    {
        return std::none_of(shown.begin(), shown.end(), [&entry](const BuffTile &tile) { return tile.key == entry.first; });
    });
}

// A tile where the rows put it (layout units).
struct PlacedTile
{
    const BuffTile *pTile = nullptr;
    float x = 0;
    float y = 0;
};

// The rows' tiles in place: the buffs wrap under the box at its width, the conditions start a row of their own below.
std::vector<PlacedTile> placeTiles(const SoloUnitFrameLayout &layout, float shift, const std::vector<BuffTile> &buffs,
    const std::vector<BuffTile> &debuffs)
{
    const float pitch = layout.tile + layout.tileGap;
    const float rowWidth = layout.box.x + layout.box.width - layout.buffX;
    const size_t perRow = std::max<size_t>(1, size_t((rowWidth + layout.tileGap) / pitch));
    const float rowPitch = layout.debuffY - layout.buffY;
    std::vector<PlacedTile> placed;
    placed.reserve(buffs.size() + debuffs.size());
    for (size_t index = 0; index < buffs.size(); ++index)
    {
        placed.push_back({&buffs[index], layout.buffX + float(index % perRow) * pitch,
            layout.buffY + shift + float(index / perRow) * rowPitch});
    }
    const float debuffY = layout.buffY + shift + float(std::max<size_t>(1, (buffs.size() + perRow - 1) / perRow))
        * rowPitch;
    for (size_t index = 0; index < debuffs.size(); ++index)
    {
        placed.push_back({&debuffs[index], layout.buffX + float(index % perRow) * pitch,
            debuffY + float(index / perRow) * rowPitch});
    }
    return placed;
}

void renderTile(GameplayScreenRuntime &context, const SoloPainter &painter, const BuffTile &tile, float x, float y,
    float size)
{
    const GameplayObsidianRect box = painter.rect(x, y, size, size);
    painter.fill(box, abgr(0x1b1f22));
    if (tile.spellIcon)
    {
        painter.spellIcon(*tile.spellIcon, box, false);
    }
    else if (!tile.itemIcon.empty())
    {
        drawItemIcon(context, tile.itemIcon, box);
    }
    else
    {
        GameplayUiSkin::renderTexture(context, tile.icon, resolved(box, painter.scale()));
    }
    // No timer text (unreadable at the tile's size): the sweep and the rim tell the time left, hovering the exact time.
    const bool timed = !tile.debuff && tile.remainingSeconds > 0 && std::isfinite(tile.remainingSeconds);
    const SoloBuffExpiry expiry = timed && tile.expiryRim ? soloBuffExpiry(tile.remainingSeconds)
        : SoloBuffExpiry::Lasting;
    SoloPainter::Quads quads;
    if (timed)
    {
        const float spent = soloBuffSpent(tile.remainingSeconds, longestSeen(context, tile.key, tile.remainingSeconds));
        painter.addFill(quads, {box.x, box.y, box.width, box.height * spent}, abgr(0x06080a, 0x9e));
    }
    if (tile.cooldownSeconds > 0)
    {
        // Spent for now: veiled until ready.
        painter.addFill(quads, box, abgr(0x06080a, 0xb4));
    }
    if (expiry == SoloBuffExpiry::Ending)
    {
        // The last ten minutes: the icon fades into the tile and back once a second, a veil of the tile's own colour
        // whose alpha moves in eight steps, so the HUD palette gains at most eight shades.
        const float phase = float(context.animationTicks() % 128) / 128.0f;
        const float fade = 0.5f - 0.5f * std::cos(phase * 6.2831853f);
        const uint32_t step = uint32_t(std::lround(fade * 7.0f));
        if (step > 0)
        {
            painter.addFill(quads, box, abgr(0x1b1f22, step * 0x1c));
        }
    }
    if (expiry == SoloBuffExpiry::Lasting)
    {
        painter.addFrame(quads, box, tile.debuff ? DebuffEdge : TileEdge);
    }
    else
    {
        // A double rim in the warning colour, readable at a glance.
        const uint32_t edge = expiry == SoloBuffExpiry::Soon ? ExpirySoonEdge : ExpiryEndingEdge;
        const float line = std::max(1.0f, std::round(painter.scale() * 0.6f));
        painter.addFrame(quads, box, edge);
        painter.addFrame(quads, {box.x + line, box.y + line, box.width - 2 * line, box.height - 2 * line}, edge);
    }
    painter.submit(quads);
    if (!tile.corner.empty())
    {
        outlinedText(painter, "SMALLNUM", 6.4f, Ivory, tile.corner, x + size - 1.0f, y + size - 7.2f, 2);
    }
}

// A meter of the unit frame: HP, SP, or a class bar in the SP meter's place (`pClassBar`, ClassResources.h), filled in
// the bar's colours and glowing while full; not while Frenzy rages (`frenzy`: the bar is its timer, and Frenzy glows
// round the medallion instead).
void renderMeter(GameplayScreenRuntime &context, const SoloPainter &painter, const SoloHudRect &area, float amount,
    float trail, float reserved, bool health, const std::string &label,
    const ClassResourceDefinition *pClassBar = nullptr, bool frenzy = false)
{
    const GameplayObsidianRect box = painter.at(area);
    if (!frenzy && pClassBar != nullptr && amount >= 1.0f)
    {
        GameplayUiSkin::renderMeterGlow(context, {box.x, box.y, box.width, box.height, painter.scale()},
            pClassBar->colors[0]);
    }
    SoloPainter::Quads under;
    painter.addFill(under, box, Dark);
    const float inset = std::max(1.0f, painter.scale() * 0.5f);
    const GameplayResolvedHudLayoutElement inner = {box.x + inset, box.y + inset, box.width - 2 * inset,
        box.height - 2 * inset, painter.scale()};
    if (health && trail > amount)
    {
        const GameplayResolvedHudLayoutElement segment = GameplayUiSkin::meterSegment(inner, amount, trail, false);
        painter.addFill(under, {segment.x, segment.y, segment.width, segment.height}, TrailFill);
    }
    painter.submit(under);
    const std::optional<GameplayHudTextureHandle> texture = health
        ? GameplayUiSkin::healthMeterTexture(context, amount)
        : pClassBar != nullptr ? GameplayUiSkin::coloredMeterTexture(context, pClassBar->colors)
        : context.gameplayUiRuntime().ensureHudTextureLoaded("obsidian_hud_meter_sp");
    if (texture && amount > 0)
    {
        const GameplayResolvedHudLayoutElement segment = GameplayUiSkin::meterSegment(inner, 0, amount, false);
        context.gameplayUiRuntime().submitHudTexturedQuad(texture->textureHandle, segment.x, segment.y,
            segment.width, segment.height, 0, 0, amount, 1);
    }
    SoloPainter::Quads over;
    if (reserved > 0 && inner.height >= 1 && inner.width > 0)
    {
        const GameplayResolvedHudLayoutElement segment = GameplayUiSkin::meterSegment(inner, 1 - reserved, 1, false);
        if (const auto hatch = GameplayUiSkin::reservedMeterTexture(context, health))
        {
            // Square tiles keep the stripes at 45 degrees even when only part of the last tile fits.
            for (float x = 0; x < segment.width; x += segment.height)
            {
                const float width = std::min(segment.height, segment.width - x);
                context.gameplayUiRuntime().submitHudTexturedQuad(hatch->textureHandle, segment.x + x, segment.y,
                    width, segment.height, 0, 0, width / segment.height, 1);
            }
        }
        painter.addFill(over, {segment.x, segment.y, std::min(segment.width, 1.2f * inner.scale), segment.height},
            TalentGold);
    }
    painter.addFrame(over, box, Brass);
    painter.submit(over);
    outlinedText(painter, "Arrus", area.height * 0.72f, Ivory, label, area.x + area.width / 2,
        area.y + area.height * 0.11f, 1);
}

// How far the buff rows move down, in layout units, to clear MAW's progress tab hanging under the box.
float buffRowShift(GameplayScreenRuntime &context, int width, int height, const GameplayResolvedHudLayoutElement &frame,
    const SoloUnitFrameLayout &layout)
{
    const std::optional<std::array<float, 4>> tab = GameplayMapProgressBar::tabBounds(context, width, height);
    if (!tab || frame.scale <= 0)
    {
        return 0;
    }
    return std::max(0.0f, ((*tab)[3] - frame.y) / frame.scale + 3.0f - layout.buffY);
}

void renderUnitFrame(GameplayScreenRuntime &context, const Party &party, size_t memberIndex,
    const Character &member, const GameplayResolvedHudLayoutElement &frame, float buffShift,
    GameplaySoloHud::SoloAlert alert)
{
    const SoloPainter painter(context, frame);
    const SoloUnitFrameLayout layout = soloUnitFrameLayout();
    const float scale = frame.scale;

    // The alert's glow round the medallion, under the box and the ring. While Frenzy rages the medallion glows its
    // blood red instead (the party HUD's portrait arcs do the same), breathing twice a second.
    const bool frenzy = classResourceOf(member) != nullptr && ClassAbilities::frenzyRunning(member);
    if (frenzy)
    {
        const float strength = 0.85f + 0.15f * std::sin(float(context.animationTicks()) * 6.2831853f / 64.0f);
        renderOvalGlow(context, resolved(painter.at(layout.medallion), scale), 10.0f * scale,
            ClassAbilityLooks::FrenzyGlowColor, strength);
    }
    else
    {
        GameplaySoloHud::renderAlertGlow(context, resolved(painter.at(layout.medallion), scale), 8.0f * scale, alert);
    }

    // The box: the native Obsidian frame pieces at half the menu border.
    const GameplayObsidianRect box = painter.at(layout.box);
    GameplayUiSkin::renderPanel(context, resolved(box, scale), false, 0.5f);
    if (party.soloRun() || party.loneHero())
    {
        painter.texture(party.soloRun() ? AloneEmblems::SoloRunCrest : AloneEmblems::LoneHeroCrest,
            painter.at(layout.crest));
    }
    painter.fill(painter.rect(layout.name.x, layout.name.y + layout.name.height, layout.name.width, 0.6f), BoxRule);

    const std::string name = painter.fitted("Fondamento", 10.5f, member.displayName(), layout.name.width * 0.62f);
    painter.text("Fondamento", 10.5f, NameGold, name, layout.name.x + 1, layout.name.y + 0.4f);
    outlinedText(painter, "Lucida", 8.0f, ClassText, Engine::localize(displayClassName(member.className), "class"),
        layout.name.x + layout.name.width - 1, layout.name.y + 2.4f, 2);

    const int maximumHealth = GameMechanics::calculateEffectiveCharacterMaxHealth(member);
    const int maximumMana = GameMechanics::calculateEffectiveCharacterMaxSpellPoints(member);
    const float health = std::clamp(float(member.health) / float(std::max(1, maximumHealth)), 0.0f, 1.0f);
    const float mana = std::clamp(float(member.spellPoints) / float(std::max(1, maximumMana)), 0.0f, 1.0f);
    // The damage trail the party's HP arc shows: where the bar stood before the latest loss, fading over 96 ticks.
    GameplayPortraitMeterState &meter =
        context.gameplayUiRuntime().portraitPresentationState().meters[std::min<size_t>(memberIndex, 7)];
    const uint32_t now = context.animationTicks();
    if (meter.health >= 0 && health < meter.health)
    {
        meter.damageFrom = meter.health;
        meter.damagedTicks = now;
    }
    meter.health = health;
    const float trail = health + std::max(0.0f, meter.damageFrom - health)
        * std::max(0.0f, 1.0f - float(now - meter.damagedTicks) / 96.0f);
    const float reservedHealth = std::clamp(float(party.rules().spells.reservedHitPoints(party, memberIndex))
        / float(std::max(1, maximumHealth)), 0.0f, 1.0f);
    renderMeter(context, painter, layout.health, health, trail, reservedHealth, true,
        std::to_string(member.health) + " / " + std::to_string(maximumHealth));
    if (member.personalShieldCapacity > 0)
    {
        const float shield = std::clamp(member.personalShield / float(member.personalShieldCapacity), 0.0f, 1.0f);
        painter.fill(painter.rect(layout.health.x, layout.health.y - 1.4f, layout.health.width * shield, 1.0f),
            ShieldLine);
    }
    // A class whose bar replaces spell points (ClassResources.h) has the bar in the SP meter's place. When the bar is
    // the Arms path's rage too (the Barbarian's), the medallion's rage arc below stays away: one meter.
    if (const ClassResourceDefinition *pClassBar = classResourceOf(member))
    {
        renderMeter(context, painter, layout.mana, ClassResources::share(member), 0, 0, false,
            std::to_string(int(member.classResource)) + " / " + std::to_string(int(pClassBar->maximum)), pClassBar,
            frenzy);
    }
    else if (maximumMana > 0)
    {
        const float reservedMana = std::clamp(float(party.rules().spells.reservedSpellPoints(party, memberIndex))
            / float(maximumMana), 0.0f, 1.0f);
        renderMeter(context, painter, layout.mana, mana, 0, reservedMana, false,
            std::to_string(member.spellPoints) + " / " + std::to_string(maximumMana));
    }

    // The class counter's gems on the box's top edge (MAW's combo points and Elementalist stacks).
    renderCounterGemRow(context, party.rules().classes.portraitCounter(member), frame.x + layout.counterX * scale,
        frame.y + layout.counterY * scale, scale, "ObsidianPc1Counter");

    // The medallion: a dark oval, the whole head, one brass ring.
    const GameplayObsidianRect medallion = painter.at(layout.medallion);
    painter.oval(Backing, medallion);
    if (const std::optional<GameplayHudTextureHandle> portrait =
            context.gameplayUiRuntime().ensureHudTextureLoaded(context.resolvePortraitTextureName(member)))
    {
        bgfx::TextureHandle texture = portrait->textureHandle;
        if (party.hasCharacterBuff(memberIndex, CharacterBuffId::Mistform)
            || party.hasPartyBuff(PartyBuffId::Invisibility))
        {
            texture = context.gameplayUiRuntime().ensureHudTextureColorModulated(*portrait, 0x80ffffffu);
        }
        if (!GameMechanics::canAct(member))
        {
            texture = context.gameplayUiRuntime().ensureHudTextureColorModulated(*portrait, 0xff888888u);
        }
        const GameplayObsidianRect face = painter.at(layout.face);
        context.gameplayUiRuntime().submitHudTexturedEllipse(texture, face.x, face.y, face.width, face.height);
        context.renderPortraitFx(memberIndex, face.x, face.y, face.width, face.height);
    }
    ring(context, medallion, scale, 2.2f);

    // The Arms path's rage (docs/solo_action/ARCHETYPES_BUILD.md): an arc round the medallion's right side that
    // fills upward, as the party frame's SP arcs do (the user, 2026-11-18); gold when full, which is when its
    // abilities can be used. The weapon socket sits over it.
    if (context.soloTalents() && hasRageBar(soloTalentTable(), member) && !armsRageIsClassBar(member))
    {
        using GameplayUiSkin::ArcMaterial;
        const float out = RageArcOut * scale;
        const GameplayResolvedHudLayoutElement arc = {medallion.x - out, medallion.y - out, medallion.width + 2 * out,
            medallion.height + 2 * out, scale};
        const float rage = std::clamp(member.talentState.rage / soloTalentTable().rage().maximum, 0.0f, 1.0f);
        GameplayUiSkin::renderArc(context, arc, RageArcStroke + 1.7f, RageArcStart, RageArcSweep,
            ArcMaterial::TrackEdge);
        GameplayUiSkin::renderArc(context, arc, RageArcStroke + 0.5f, RageArcStart, RageArcSweep, ArcMaterial::Track);
        if (rage > 0)
        {
            GameplayUiSkin::renderArc(context, arc, RageArcStroke, RageArcStart, RageArcSweep,
                rage >= 1.0f ? ArcMaterial::RageFull : ArcMaterial::Rage, 0, rage);
        }
    }

    // The level on a brass coin at the medallion's foot.
    const GameplayObsidianRect coin = painter.at(layout.coin);
    painter.oval(abgr(0x0d1213), coin);
    ring(context, coin, scale, 1.6f);
    painter.text("Arrus", 8.5f, NameGold, std::to_string(member.level),
        layout.coin.x + layout.coin.width / 2, layout.coin.y + layout.coin.height * 0.26f, 1);

    // The weapon in hand in a small socket at its shoulder: the bow while it is drawn (a click or tap swaps them).
    const GameplayObsidianRect socket = painter.at(layout.weapon);
    painter.oval(abgr(0x0d1213), socket);
    const uint32_t weaponInHand = context.viewModelLink().bowSelected && member.equipment.bow != 0
        ? member.equipment.bow : member.equipment.mainHand;
    if (const ItemTable *pItemTable = context.itemTable(); pItemTable != nullptr && weaponInHand != 0)
    {
        if (const ItemDefinition *pWeapon = pItemTable->get(weaponInHand))
        {
            if (const std::optional<GameplayHudTextureHandle> icon =
                    context.gameplayUiRuntime().ensureItemIconTextureLoaded(pWeapon->iconName);
                icon && icon->width > 0 && icon->height > 0)
            {
                const float side = socket.width * 0.72f;
                const float fit = std::min(side / icon->width, side / icon->height);
                context.gameplayUiRuntime().submitHudTexturedQuad(icon->textureHandle,
                    socket.x + (socket.width - icon->width * fit) / 2, socket.y + (socket.height - icon->height * fit) / 2,
                    icon->width * fit, icon->height * fit);
            }
        }
    }
    ring(context, socket, scale, 1.2f);

    // The buff and debuff rows under the box.
    const auto [buffs, debuffs] = buffTiles(party, memberIndex, member);
    for (const PlacedTile &placed : placeTiles(layout, buffShift, buffs, debuffs))
    {
        renderTile(context, painter, *placed.pTile, placed.x, placed.y, layout.tile);
    }
    forgetUnshown(context, buffs);
}

std::optional<SoloActionBarGrid> barGrid(GameplayScreenRuntime &context)
{
    const GameplayScreenRuntime::HudLayoutElement *pBar = context.findHudLayoutElement("SoloActionBar");
    const GameplayScreenRuntime::HudLayoutElement *pSlot = context.findHudLayoutElement("SoloActionSlot");
    const GameplayScreenRuntime::HudLayoutElement *pRight = context.findHudLayoutElement("SoloActionSlotRight");
    const GameplayScreenRuntime::HudLayoutElement *pBelow = context.findHudLayoutElement("SoloActionSlotBelow");
    if (pBar == nullptr || pSlot == nullptr || pRight == nullptr || pBelow == nullptr)
    {
        return std::nullopt;
    }
    // A child's offsets from its parent are its gapX and gapY (UiLayoutManager).
    return soloActionBarGrid(pBar->width, pBar->height, pSlot->width, pRight->gapX - pSlot->gapX - pSlot->width,
        pBelow->gapY - pSlot->gapY - pSlot->height, pSlot->gapX, pSlot->gapY);
}

// The bar's panel on screen and its grid. A screen too short for the column gives it less height (the resolver):
// everything in it then shrinks by the same factor, so the panel's width and scale shrink with it.
struct ResolvedBar
{
    GameplayResolvedHudLayoutElement panel;
    SoloActionBarGrid grid;
    float layoutWidth = 0;
};

std::optional<ResolvedBar> resolveBar(GameplayScreenRuntime &context, int width, int height)
{
    std::optional<GameplayResolvedHudLayoutElement> bar =
        context.resolveHudLayoutElement("SoloActionBar", width, height, 0, 0);
    const GameplayScreenRuntime::HudLayoutElement *pBarLayout = context.findHudLayoutElement("SoloActionBar");
    const std::optional<SoloActionBarGrid> grid = barGrid(context);
    if (!bar || !grid || pBarLayout == nullptr || bar->scale <= 0)
    {
        return std::nullopt;
    }
    const float fit = std::min(1.0f, bar->height / (pBarLayout->height * bar->scale));
    bar->width *= fit;
    bar->scale *= fit;
    return ResolvedBar{*bar, *grid, pBarLayout->width};
}

void drawItemIcon(GameplayScreenRuntime &context, const std::string &iconName, const GameplayObsidianRect &icon)
{
    if (const std::optional<GameplayHudTextureHandle> texture =
            context.gameplayUiRuntime().ensureItemIconTextureLoaded(iconName);
        texture && texture->width > 0 && texture->height > 0)
    {
        const float fit = std::min(icon.width / texture->width, icon.height / texture->height);
        context.gameplayUiRuntime().submitHudTexturedQuad(texture->textureHandle,
            icon.x + (icon.width - texture->width * fit) / 2, icon.y + (icon.height - texture->height * fit) / 2,
            texture->width * fit, texture->height * fit);
    }
}

// MAW caps a spell's cost at 65000: thousands print as "65k" so the tab stays inside the slot.
std::string compactCost(uint32_t cost)
{
    return cost >= 10000 ? std::to_string(cost / 1000) + "k" : std::to_string(cost);
}

void renderTalentIcon(GameplayScreenRuntime &context, const GameplayObsidianPainter &painter,
    const TalentDefinition &talent, const GameplayObsidianRect &icon)
{
    if (talent.iconSpell != 0)
    {
        painter.spellIcon(talent.iconSpell, icon, false);
        return;
    }
    drawItemIcon(context, talent.iconItem, icon);
}

// The self combat text (WoW's scrolling text about the player): what befell the member, taken from the party's queue
// where the HUD draws, as lines below and right of the crosshair; newest at the bottom, older ones rise and fade.
std::string selfTextLine(const Party::SelfTextEvent &event)
{
    switch (event.kind)
    {
        case Party::SelfTextEvent::Kind::Damage:
            return "-" + std::to_string(event.amount);
        case Party::SelfTextEvent::Kind::Heal:
        case Party::SelfTextEvent::Kind::Regeneration:
            return "+" + std::to_string(event.amount);
        case Party::SelfTextEvent::Kind::ConditionGained:
            return Engine::localizeKnown(GameMechanics::conditionName(event.condition));
        case Party::SelfTextEvent::Kind::ConditionCleared:
            return Engine::tr("{condition} fades",
                {{"condition", Engine::localizeKnown(GameMechanics::conditionName(event.condition))}});
    }
    return {};
}

uint32_t selfTextColour(Party::SelfTextEvent::Kind kind)
{
    switch (kind)
    {
        case Party::SelfTextEvent::Kind::Damage: return abgr(0xff7a66);
        case Party::SelfTextEvent::Kind::Heal:
        case Party::SelfTextEvent::Kind::Regeneration: return abgr(0x8fe07a);
        case Party::SelfTextEvent::Kind::ConditionGained: return abgr(0xf0c45a);
        case Party::SelfTextEvent::Kind::ConditionCleared: return abgr(0xb8b49c);
    }
    return Ivory;
}

void renderSelfText(GameplayScreenRuntime &context, int width, int height)
{
    constexpr size_t MaximumLines = 8;
    constexpr uint64_t HoldMilliseconds = 1400;
    constexpr uint64_t FadeMilliseconds = 800;
    // Regeneration ticks (MAW's come ten times a second) show as one line per half second, with their sum.
    constexpr uint64_t RegenerationMilliseconds = 500;
    GameplayOverlayInteractionState &state = context.interactionState();
    std::vector<GameplayOverlayInteractionState::SoloSelfTextLine> &lines = state.soloSelfText;
    const uint64_t now = SDL_GetTicks();
    if (Party *pParty = context.party())
    {
        const size_t activeMember = pParty->activeMemberIndex();
        const Character *pMember = pParty->activeMember();
        // Below 1 % of maximum HP an amount (an aura tick, a leech, half a second of slow regeneration) would only
        // flicker: left out.
        const int floor = pMember != nullptr
            ? GameMechanics::calculateEffectiveCharacterMaxHealth(*pMember) / 100 : 0;
        for (const Party::SelfTextEvent &event : pParty->takeSelfTextEvents())
        {
            if (event.memberIndex != activeMember)
            {
                continue;
            }
            if (event.kind == Party::SelfTextEvent::Kind::Regeneration)
            {
                if (state.soloRegenerationPending == 0)
                {
                    state.soloRegenerationStartTicks = now;
                }
                state.soloRegenerationPending += event.amount;
                continue;
            }
            const bool amount = event.kind == Party::SelfTextEvent::Kind::Damage
                || event.kind == Party::SelfTextEvent::Kind::Heal;
            if (!amount || event.amount > floor)
            {
                lines.push_back({selfTextLine(event), selfTextColour(event.kind), now});
            }
        }
        if (state.soloRegenerationPending > 0 && now - state.soloRegenerationStartTicks >= RegenerationMilliseconds)
        {
            const Party::SelfTextEvent sum = {Party::SelfTextEvent::Kind::Regeneration, activeMember,
                state.soloRegenerationPending};
            if (sum.amount > floor)
            {
                lines.push_back({selfTextLine(sum), selfTextColour(sum.kind), now});
            }
            state.soloRegenerationPending = 0;
        }
    }
    std::erase_if(lines, [now](const GameplayOverlayInteractionState::SoloSelfTextLine &line)
        { return now - line.startTicks > HoldMilliseconds + FadeMilliseconds; });
    if (lines.size() > MaximumLines)
    {
        lines.erase(lines.begin(), lines.end() - MaximumLines);
    }
    const std::optional<GameplayHudFontHandle> font = context.findHudFont("alegreya_semibold");
    if (lines.empty() || !font || font->fontHeight <= 0
        || context.currentHudScreenState() != GameplayHudScreenState::Gameplay)
    {
        return;
    }
    // At 1600 x 900: 19 px lines, the column centred 70 px right of the crosshair, its newest line 170 px below it.
    const float k = float(height) / 900.0f;
    const float lineHeight = 22.0f * k;
    const float fontScale = 19.0f * k / float(font->fontHeight);
    const float centerX = float(width) * 0.5f + 70.0f * k;
    const float newestY = float(height) * 0.5f + 170.0f * k;
    const float outline = std::max(1.0f, 1.2f * k);
    constexpr std::array<std::array<float, 2>, 4> Outline = {{{-1, 0}, {1, 0}, {0, -1}, {0, 1}}};
    for (size_t index = 0; index < lines.size(); ++index)
    {
        const GameplayOverlayInteractionState::SoloSelfTextLine &line = lines[index];
        const uint64_t age = now - line.startTicks;
        const float alpha = age <= HoldMilliseconds ? 1.0f
            : std::max(0.0f, 1.0f - float(age - HoldMilliseconds) / float(FadeMilliseconds));
        const uint32_t alphaBits = uint32_t(std::lround(255.0f * alpha)) << 24;
        const float textX = centerX - context.measureHudTextWidth(*font, line.text) * fontScale * 0.5f;
        const float textY = newestY - float(lines.size() - 1 - index) * lineHeight;
        const GameplayHudFontLayer shadow = GameplayHudFontLayer::shadowOf(font->shadowTextureHandle, alphaBits);
        for (const std::array<float, 2> &direction : Outline)
        {
            context.renderHudFontLayer(*font, shadow, line.text, textX + direction[0] * outline,
                textY + direction[1] * outline, fontScale);
        }
        context.renderHudFontLayer(*font, context.hudFontMainLayer(*font, (line.colorAbgr & 0x00ffffffu) | alphaBits),
            line.text, textX, textY, fontScale);
    }
}

// A slot's contents over its backing, which renderHud has drawn for the whole bar. Its frame and key label go into
// the bar's lists: the slots do not overlap, so the bar draws every frame in one draw and the labels in two.
void renderSlot(GameplayScreenRuntime &context, const SoloPainter &painter, const Party &party,
    const Character &member, const ActionBarSlot &slot, const SoloHudRect &area, std::optional<size_t> key,
    float recoveryProgress, SoloPainter::Quads &frames, std::vector<SoloPainter::Label> &keys)
{
    const GameplayObsidianRect box = painter.at(area);
    if (slot.kind == ActionBarSlotKind::Empty)
    {
        painter.addFrame(frames, box, EmptyEdge);
    }
    else
    {
        const float inset = 1.6f;
        const GameplayObsidianRect icon = painter.rect(area.x + inset, area.y + inset, area.width - 2 * inset,
            area.height - 2 * inset);
        bool noMana = false;
        // An Arms ability whose rage the bar cannot pay yet.
        bool noRage = false;
        std::optional<uint32_t> cost;
        // A class ability's cost (ClassAbilities.h): the bar it needs, shown in the bar's colour.
        std::optional<uint32_t> barCost;
        uint32_t barCostColour = ManaText;
        std::optional<size_t> count;
        // A talent's cooldown: the share still to run (0: ready) and its seconds.
        float cooldownShare = 0.0f;
        float cooldownLeft = 0.0f;
        bool talentEffectOn = false;
        if (slot.kind == ActionBarSlotKind::Spell && context.spellTable() != nullptr)
        {
            cost = PartySpellSystem::manaCost(party, member, *context.spellTable(), slot.id);
            noMana = cost && int(*cost) > member.spellPoints;
            if (const ClassResourceDefinition *pClassBar = classResourceOf(member);
                pClassBar != nullptr && classAbility(slot.id) != nullptr)
            {
                const float needed = ClassAbilities::barNeeded(member, slot.id);
                cost.reset();
                barCost = uint32_t(std::lround(needed));
                barCostColour = abgr(pClassBar->colors[0]);
                noRage = ClassResources::amount(member) < needed;
            }
            painter.spellIcon(slot.id, icon, noMana || noRage);
            // A spell's cooldown (SpellCooldowns.h) shows as a talent's does.
            cooldownLeft = spellCooldownRemaining(member, slot.id);
            const SpellEntry *pSpell = context.spellTable()->findById(int(slot.id));
            cooldownShare = cooldownLeft > 0.0f && pSpell != nullptr
                ? std::clamp(cooldownLeft / std::max(cooldownLeft, pSpell->cooldownSeconds), 0.0f, 1.0f) : 0.0f;
        }
        else if (slot.kind == ActionBarSlotKind::Talent && slot.id < soloTalentTable().talents().size())
        {
            const TalentDefinition &talent = soloTalentTable().talents()[slot.id];
            renderTalentIcon(context, painter, talent, icon);
            const auto found = member.talentState.cooldownSeconds.find(talent.id);
            cooldownLeft = found != member.talentState.cooldownSeconds.end() ? found->second : 0.0f;
            const float total = talentCooldownSeconds(talent, std::max(1, talentRank(member, talent.id)));
            cooldownShare = cooldownLeft > 0.0f ? std::clamp(cooldownLeft / total, 0.0f, 1.0f) : 0.0f;
            const SoloTalentState &state = member.talentState;
            talentEffectOn = talent.id == "spell_surge" && state.spellSurgeArmed;
            noRage = talent.rageCost > 0.0f && armsRage(member) < talent.rageCost;
        }
        else if ((slot.kind == ActionBarSlotKind::Item || slot.kind == ActionBarSlotKind::Weapon)
            && context.itemTable() != nullptr)
        {
            // The swap slot shows what it swaps to: the bow while the melee weapon is drawn, and back.
            const bool swapSlot = slot.kind == ActionBarSlotKind::Weapon && slot.id == ActionBarWeaponSwapId;
            const uint32_t itemId = slot.kind == ActionBarSlotKind::Item ? slot.item.itemId
                : swapSlot && !context.viewModelLink().bowSelected ? member.equipment.bow
                : member.equipment.mainHand != 0 ? member.equipment.mainHand
                : member.equipment.bow;
            const ItemDefinition *pItem = itemId != 0 ? context.itemTable()->get(itemId) : nullptr;
            if (pItem != nullptr)
            {
                drawItemIcon(context, pItem->iconName, icon);
            }
            if (slot.kind == ActionBarSlotKind::Item)
            {
                count = QuickItemSlots::countPartyItems(party, slot.item,
                    std::max(1, party.rules().items.bagCount(party)));
            }
        }
        else if (slot.kind == ActionBarSlotKind::Upkeep)
        {
            drawItemIcon(context, UpkeepSlotIcon, icon);
        }
        else if (slot.kind == ActionBarSlotKind::PetCommand)
        {
            // A pet order (GameplayPetHud): the mode's slot and a running Attack framed gold, Recall's cooldown;
            // Defend's slot shows the stance (Defend or Aggressive).
            painter.texture(GameplayPetHud::orderGlyph(slot.id, GameplayPetHud::aggressiveStance(&party)), icon);
            talentEffectOn = GameplayPetHud::orderLit(party, slot.id) || GameplayPetHud::orderPressed(party, slot.id);
            if (slot.id == PetHud::RecallOrder && party.summonerPetTable() != nullptr)
            {
                cooldownLeft = party.petRecallCooldownSeconds();
                cooldownShare = PetHud::cooldownShare(cooldownLeft,
                    std::max(cooldownLeft, party.summonerPetTable()->recallCooldownSeconds));
            }
            // Orders need no ready member.
            recoveryProgress = 1;
        }
        if (noMana)
        {
            painter.fill(icon, NoManaVeil);
        }
        if (noRage)
        {
            painter.fill(icon, NoRageVeil);
        }
        // The member's recovery: the slots that need a ready member darken from the top until it runs out.
        if (recoveryProgress < 1)
        {
            painter.fill({icon.x, icon.y, icon.width, icon.height * (1 - recoveryProgress)}, RecoveryShade);
        }
        if (cooldownShare > 0.0f)
        {
            painter.fill({icon.x, icon.y, icon.width, icon.height * cooldownShare}, CooldownShade);
            const std::string seconds = std::to_string(int(std::ceil(cooldownLeft)));
            painter.text("SMALLNUM", 7.0f, Ivory, seconds, area.x + area.width / 2,
                area.y + area.height / 2 - 3.5f, 1);
        }
        if (cost || barCost)
        {
            std::string costText = cost && *cost == 0 ? summoningReservationText(party, slot.id) : std::string{};
            if (costText.empty())
            {
                costText = compactCost(cost ? *cost : *barCost);
            }
            painter.fill(painter.rect(area.x + 0.8f, area.y + 0.8f, painter.width("SMALLNUM", 5.2f, costText) + 1.6f,
                6.2f), abgr(0x08101c, 0xcc));
            painter.text("SMALLNUM", 5.2f, noMana ? abgr(0xff8a78) : cost ? ManaText : barCostColour, costText,
                area.x + 1.6f, area.y + 1.2f);
        }
        if (count)
        {
            painter.text("SMALLNUM", 6.0f, *count == 0 ? abgr(0xff8a78) : Ivory, std::to_string(*count),
                area.x + area.width - 1.4f, area.y + area.height - 7.4f, 2);
        }
        painter.addFrame(frames, box, talentEffectOn ? TalentGold : Brass);
    }
    if (key)
    {
        keys.push_back({GameplaySoloHud::barKeyName(context, *key), area.x + area.width - 1.4f, area.y + 1.0f, 2});
    }
}
}

GameplaySoloHud::SoloAlert GameplaySoloHud::soloAlert(GameplayScreenRuntime &context, const Character &member,
    float nearestHostile, float engagementRange)
{
    return !GameMechanics::canAct(member) ? SoloAlert::Unlit
        : context.turnBasedCombatRuntime().active() ? SoloAlert::Blue
        : nearestHostile >= engagementRange ? SoloAlert::Green
        : nearestHostile < PartyRedAlertDistance ? SoloAlert::Red
        : nearestHostile < PartyYellowAlertDistance ? SoloAlert::Yellow : SoloAlert::Green;
}

void GameplaySoloHud::renderAlertGlow(GameplayScreenRuntime &context, const GameplayResolvedHudLayoutElement &oval,
    float band, SoloAlert alert)
{
    if (alert == SoloAlert::Unlit)
    {
        return;
    }
    // Green is a quiet sign of a clear road; danger glows bright, and red breathes once a second.
    float strength = alert == SoloAlert::Green ? 0.45f : 0.85f;
    if (alert == SoloAlert::Red)
    {
        strength = 0.8f + 0.2f * std::sin(float(context.animationTicks()) * 6.2831853f / 128.0f);
    }
    const uint32_t colour = alert == SoloAlert::Green ? 0x4cc85a
        : alert == SoloAlert::Yellow ? 0xf0c040
        : alert == SoloAlert::Red ? 0xff3a28 : 0x4a90ff;
    renderOvalGlow(context, oval, band, colour, strength);
}

void GameplaySoloHud::renderHud(GameplayScreenRuntime &context, int width, int height, SoloAlert alert)
{
    const Party *pParty = context.partyReadOnly();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    if (pMember == nullptr || !context.soloHud())
    {
        return;
    }
    const size_t memberIndex = pParty->activeMemberIndex();
    if (const std::optional<GameplayResolvedHudLayoutElement> frame =
            context.resolveHudLayoutElement("SoloUnitFrame", width, height, 0, 0))
    {
        renderUnitFrame(context, *pParty, memberIndex, *pMember, *frame,
            buffRowShift(context, width, height, *frame, soloUnitFrameLayout()), alert);
    }
    // The action bar: a column of keys 1-0 down the left edge (the SoloActionBar element), in the native frame pieces
    // as the unit frame's box.
    const std::optional<ResolvedBar> resolvedBar = resolveBar(context, width, height);
    if (!resolvedBar)
    {
        return;
    }
    const GameplayResolvedHudLayoutElement *bar = &resolvedBar->panel;
    const SoloActionBarGrid *grid = &resolvedBar->grid;
    const SoloPainter painter(context, *bar);
    // Everything under the slots' contents, in one draw.
    SoloPainter::Quads backing;
    if (context.settingsSnapshot().partyFrame || context.currentHudScreenState() != GameplayHudScreenState::Gameplay)
    {
        GameplayUiSkin::renderPanel(context, *bar, false, 0.5f);
    }
    else
    {
        // With the frame setting off the slots stand on a soft shadow, as the party's portraits keep a backing.
        painter.addFill(backing, painter.rect(0, 0, resolvedBar->layoutWidth, bar->height / bar->scale),
            abgr(0x000000, 0x60));
    }
    // A thin brass rule between keys 5 and 6 splits the column into two blocks of five.
    if (grid->columns == 1 && grid->rows == 10)
    {
        const float ruleY = grid->padY + 5 * (grid->slot + grid->gapY) - grid->gapY / 2 - 0.3f;
        painter.addFill(backing, painter.rect(grid->padX + 2, ruleY, grid->slot - 4, 0.6f), abgr(0xa8925f, 0xb0));
    }
    for (size_t row = 0; row < grid->rows; ++row)
    {
        for (size_t column = 0; column < grid->columns; ++column)
        {
            const bool empty =
                pMember->actionBar[soloActionBarSlotAt(*grid, row, column)].kind == ActionBarSlotKind::Empty;
            painter.addFill(backing, painter.at(soloActionSlotRect(*grid, row, column)), empty ? EmptyFill : SlotFill);
        }
    }
    painter.submit(backing);
    const float progress = soloRecoveryProgress(pMember->recoverySecondsRemaining, pMember->recoveryTotalSeconds);
    SoloPainter::Quads frames;
    std::vector<SoloPainter::Label> keys;
    for (size_t row = 0; row < grid->rows; ++row)
    {
        for (size_t column = 0; column < grid->columns; ++column)
        {
            const size_t slot = soloActionBarSlotAt(*grid, row, column);
            renderSlot(context, painter, *pParty, *pMember, pMember->actionBar[slot],
                soloActionSlotRect(*grid, row, column), soloActionBarKeyOfSlot(slot), progress, frames, keys);
        }
    }
    painter.submit(frames);
    painter.texts("SMALLNUM", 6.0f, Ivory, keys);
    renderSelfText(context, width, height);
}

void GameplaySoloHud::renderCrosshairBrackets(GameplayScreenRuntime &context, float centerX, float centerY,
    float scale)
{
    const Party *pParty = context.partyReadOnly();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    if (pMember == nullptr || !context.soloHud())
    {
        return;
    }
    // Faint when ready; the bright part fills as the recovery runs out (left from the bottom, right from the top).
    const float radius = 15.0f * scale;
    const GameplayResolvedHudLayoutElement circle = {centerX - radius, centerY - radius, 2 * radius, 2 * radius,
        scale};
    const float progress = soloRecoveryProgress(pMember->recoverySecondsRemaining, pMember->recoveryTotalSeconds);
    for (const float start : {140.0f, -40.0f})
    {
        GameplayUiSkin::renderArc(context, circle, 1.4f, start, 80, GameplayUiSkin::ArcMaterial::Track);
        if (progress < 1)
        {
            GameplayUiSkin::renderArc(context, circle, 1.1f, start, 80, GameplayUiSkin::ArcMaterial::SelectedRim, 0,
                progress);
        }
    }
}

std::optional<GameplayHudPointerTarget> GameplaySoloHud::buffTargetAt(GameplayScreenRuntime &context, int width,
    int height, float x, float y)
{
    const Party *pParty = context.partyReadOnly();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    const std::optional<GameplayResolvedHudLayoutElement> frame = pMember != nullptr && context.soloHud()
        ? context.resolveHudLayoutElement("SoloUnitFrame", width, height, 0, 0)
        : std::nullopt;
    if (!frame || frame->scale <= 0)
    {
        return std::nullopt;
    }
    const SoloUnitFrameLayout layout = soloUnitFrameLayout();
    const float unitX = (x - frame->x) / frame->scale;
    const float unitY = (y - frame->y) / frame->scale;
    const auto [buffs, debuffs] = buffTiles(*pParty, pParty->activeMemberIndex(), *pMember);
    for (const PlacedTile &placed :
        placeTiles(layout, buffRowShift(context, width, height, *frame, layout), buffs, debuffs))
    {
        if (!placed.pTile->debuff
            && SoloHudRect{placed.x, placed.y, layout.tile, layout.tile}.contains(unitX, unitY))
        {
            return placed.pTile->target;
        }
    }
    return std::nullopt;
}

std::optional<GameplaySoloHud::BuffTileHit> GameplaySoloHud::buffTileAt(GameplayScreenRuntime &context, int width,
    int height, float x, float y)
{
    const Party *pParty = context.partyReadOnly();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    const std::optional<GameplayResolvedHudLayoutElement> frame = pMember != nullptr && context.soloHud()
        ? context.resolveHudLayoutElement("SoloUnitFrame", width, height, 0, 0)
        : std::nullopt;
    if (!frame || frame->scale <= 0)
    {
        return std::nullopt;
    }
    const SoloUnitFrameLayout layout = soloUnitFrameLayout();
    const float unitX = (x - frame->x) / frame->scale;
    const float unitY = (y - frame->y) / frame->scale;
    const auto [buffs, debuffs] = buffTiles(*pParty, pParty->activeMemberIndex(), *pMember);
    for (const PlacedTile &placed :
        placeTiles(layout, buffRowShift(context, width, height, *frame, layout), buffs, debuffs))
    {
        if (SoloHudRect{placed.x, placed.y, layout.tile, layout.tile}.contains(unitX, unitY))
        {
            const uint32_t key = placed.pTile->key;
            BuffTileHit hit;
            hit.kind = key >= 400 ? BuffTileKind::Talent : key >= 300 ? BuffTileKind::Condition
                : key >= 200 ? BuffTileKind::Potion : key >= 100 ? BuffTileKind::Character : BuffTileKind::Party;
            hit.index = key % 100;
            hit.remainingSeconds = placed.pTile->remainingSeconds;
            hit.rect = {frame->x + placed.x * frame->scale, frame->y + placed.y * frame->scale,
                layout.tile * frame->scale, layout.tile * frame->scale, frame->scale};
            return hit;
        }
    }
    return std::nullopt;
}

float GameplaySoloHud::buffRowsBottom(GameplayScreenRuntime &context, int width, int height)
{
    const Party *pParty = context.partyReadOnly();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    const std::optional<GameplayResolvedHudLayoutElement> frame = pMember != nullptr && context.soloHud()
        ? context.resolveHudLayoutElement("SoloUnitFrame", width, height, 0, 0)
        : std::nullopt;
    if (!frame || frame->scale <= 0)
    {
        return 0;
    }
    const SoloUnitFrameLayout layout = soloUnitFrameLayout();
    const auto [buffs, debuffs] = buffTiles(*pParty, pParty->activeMemberIndex(), *pMember);
    float bottom = 0;
    for (const PlacedTile &placed :
        placeTiles(layout, buffRowShift(context, width, height, *frame, layout), buffs, debuffs))
    {
        bottom = std::max(bottom, placed.y + layout.tile);
    }
    return bottom;
}

std::optional<GameplaySoloHud::CounterHit> GameplaySoloHud::counterAt(GameplayScreenRuntime &context, int width,
    int height, float x, float y)
{
    const Party *pParty = context.partyReadOnly();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    const std::optional<GameplayResolvedHudLayoutElement> frame = pMember != nullptr && context.soloHud()
        ? context.resolveHudLayoutElement("SoloUnitFrame", width, height, 0, 0)
        : std::nullopt;
    if (!frame)
    {
        return std::nullopt;
    }
    const SoloUnitFrameLayout layout = soloUnitFrameLayout();
    PortraitCounter counter = pParty->rules().classes.portraitCounter(*pMember);
    const std::optional<GameplayResolvedHudLayoutElement> bounds = counterGemRowBounds(counter,
        frame->x + layout.counterX * frame->scale, frame->y + layout.counterY * frame->scale, frame->scale);
    if (!bounds || !GameplayHudCommon::isPointerInsideResolvedElement(*bounds, x, y))
    {
        return std::nullopt;
    }
    return CounterHit{std::move(counter), *bounds};
}

std::optional<GameplayResolvedHudLayoutElement> GameplaySoloHud::crestAt(GameplayScreenRuntime &context, int width,
    int height, float x, float y)
{
    const Party *pParty = context.partyReadOnly();
    const std::optional<GameplayResolvedHudLayoutElement> frame =
        pParty != nullptr && context.soloHud() && AloneEmblems::forParty(*pParty) != nullptr
        ? context.resolveHudLayoutElement("SoloUnitFrame", width, height, 0, 0)
        : std::nullopt;
    if (!frame)
    {
        return std::nullopt;
    }
    const SoloHudRect window = soloUnitFrameLayout().crestWindow;
    const GameplayResolvedHudLayoutElement rect = {frame->x + window.x * frame->scale,
        frame->y + window.y * frame->scale, window.width * frame->scale, window.height * frame->scale, frame->scale};
    return GameplayHudCommon::isPointerInsideResolvedElement(rect, x, y) ? std::optional(rect) : std::nullopt;
}

bool GameplaySoloHud::weaponSocketAt(GameplayScreenRuntime &context, int width, int height, float x, float y)
{
    const Party *pParty = context.partyReadOnly();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    const std::optional<GameplayResolvedHudLayoutElement> frame =
        pMember != nullptr && pMember->equipment.bow != 0 && context.firstPersonHero()
        ? context.resolveHudLayoutElement("SoloUnitFrame", width, height, 0, 0)
        : std::nullopt;
    if (!frame || frame->scale <= 0)
    {
        return false;
    }
    // A finger is wider than the 15-unit socket: its ring and a little round it count.
    const SoloHudRect socket = soloUnitFrameLayout().weapon;
    const float margin = 3.0f;
    return SoloHudRect{socket.x - margin, socket.y - margin, socket.width + 2 * margin, socket.height + 2 * margin}
        .contains((x - frame->x) / frame->scale, (y - frame->y) / frame->scale);
}

std::optional<size_t> GameplaySoloHud::heldBarSlot(const GameplayInputFrame &input)
{
    // Shift is kept for a second row; Ctrl and a key opens the slot selector (GameplaySoloBarSelector).
    if (input.isScancodeHeld(SDL_SCANCODE_LSHIFT) || input.isScancodeHeld(SDL_SCANCODE_RSHIFT)
        || input.isScancodeHeld(SDL_SCANCODE_LCTRL) || input.isScancodeHeld(SDL_SCANCODE_RCTRL))
    {
        return std::nullopt;
    }
    for (size_t slot = 0; slot < BarKeyCount; ++slot)
    {
        if (input.action(barAction(slot)).held)
        {
            return slot;
        }
    }
    return std::nullopt;
}

bool GameplaySoloHud::barSlotPressed(const GameplayInputFrame &input, size_t slot)
{
    return slot < BarKeyCount && input.action(barAction(slot)).pressed;
}

std::string GameplaySoloHud::barKeyName(const GameplayScreenRuntime &context, size_t slot)
{
    if (slot >= BarKeyCount)
    {
        return {};
    }
    // Short enough for a slot's corner: a key's name, LMB, MMB and RMB, M4 for another mouse button, WU and WD for the
    // wheel (key-cap names, untranslated as the keys').
    const InputBinding binding = context.settingsSnapshot().keyboard.binding(barAction(slot));
    switch (binding.kind)
    {
    case InputBindingKind::Keyboard:
        // "Grave (US)" is the longest that a slot holds.
        return shortKeyName(keyboardBindingDisplayName(binding.scancode), 10);
    case InputBindingKind::MouseButton:
        return binding.mouseButton == SDL_BUTTON_LEFT ? "LMB"
            : binding.mouseButton == SDL_BUTTON_MIDDLE ? "MMB"
            : binding.mouseButton == SDL_BUTTON_RIGHT  ? "RMB"
                                                       : "M" + std::to_string(int(binding.mouseButton));
    case InputBindingKind::MouseWheelUp:
        return "WU";
    case InputBindingKind::MouseWheelDown:
        return "WD";
    case InputBindingKind::None:
        break;
    }
    return {};
}

std::optional<GameplayResolvedHudLayoutElement> GameplaySoloHud::barPanelRect(GameplayScreenRuntime &context,
    int width, int height)
{
    const std::optional<ResolvedBar> bar = context.soloHud() ? resolveBar(context, width, height) : std::nullopt;
    return bar ? std::optional<GameplayResolvedHudLayoutElement>(bar->panel) : std::nullopt;
}

std::optional<SoloHudRect> GameplaySoloHud::barSlotRect(GameplayScreenRuntime &context, int width, int height,
    size_t slot)
{
    const std::optional<ResolvedBar> bar = context.soloHud() ? resolveBar(context, width, height) : std::nullopt;
    for (size_t row = 0; bar && row < bar->grid.rows; ++row)
    {
        for (size_t column = 0; column < bar->grid.columns; ++column)
        {
            if (soloActionBarSlotAt(bar->grid, row, column) == slot)
            {
                const SoloHudRect unit = soloActionSlotRect(bar->grid, row, column);
                const float scale = bar->panel.scale;
                return SoloHudRect{bar->panel.x + unit.x * scale, bar->panel.y + unit.y * scale, unit.width * scale,
                    unit.height * scale};
            }
        }
    }
    return std::nullopt;
}

std::optional<size_t> GameplaySoloHud::barSlotAt(GameplayScreenRuntime &context, int width, int height, float x,
    float y)
{
    const std::optional<GameplayResolvedHudLayoutElement> panel = barPanelRect(context, width, height);
    if (!panel || x < panel->x || y < panel->y || x >= panel->x + panel->width || y >= panel->y + panel->height)
    {
        return std::nullopt;
    }
    for (size_t slot = 0; slot < ActionBarSlotCount / 2; ++slot)
    {
        if (const std::optional<SoloHudRect> rect = barSlotRect(context, width, height, slot);
            rect && rect->contains(x, y))
        {
            return slot;
        }
    }
    return std::nullopt;
}

std::optional<GameplaySoloHud::BarInspectHit> GameplaySoloHud::barInspectAt(GameplayScreenRuntime &context,
    int width, int height)
{
    const GameplayInputFrame *pInput = context.currentGameplayInputFrame();
    const Party *pParty = context.partyReadOnly();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    if (pInput == nullptr || pMember == nullptr || !pInput->rightMouseButton.held || !context.soloHud()
        || context.currentHudScreenState() != GameplayHudScreenState::Gameplay
        || context.interactionState().soloBarSelector.open)
    {
        return std::nullopt;
    }
    const std::optional<size_t> slot = barSlotAt(context, width, height, pInput->pointerX, pInput->pointerY);
    const std::optional<SoloHudRect> rect = slot ? barSlotRect(context, width, height, *slot) : std::nullopt;
    if (!rect || pMember->actionBar[*slot].kind == ActionBarSlotKind::Empty)
    {
        return std::nullopt;
    }
    return BarInspectHit{pMember->actionBar[*slot], {rect->x, rect->y, rect->width, rect->height, 1.0f}};
}

void GameplaySoloHud::renderSlotIcon(GameplayScreenRuntime &context, const GameplayObsidianPainter &painter,
    const Character &member, const ActionBarSlot &slot, const GameplayObsidianRect &icon, bool dim)
{
    if (slot.kind == ActionBarSlotKind::Spell)
    {
        painter.spellIcon(slot.id, icon, dim);
    }
    else if (slot.kind == ActionBarSlotKind::Talent && slot.id < soloTalentTable().talents().size())
    {
        renderTalentIcon(context, painter, soloTalentTable().talents()[slot.id], icon);
    }
    else if ((slot.kind == ActionBarSlotKind::Item || slot.kind == ActionBarSlotKind::Weapon)
        && context.itemTable() != nullptr)
    {
        const uint32_t itemId = slot.kind == ActionBarSlotKind::Item ? slot.item.itemId
            : slot.id == ActionBarWeaponSwapId ? member.equipment.bow
            : member.equipment.mainHand != 0 ? member.equipment.mainHand
            : member.equipment.bow;
        if (const ItemDefinition *pItem = itemId != 0 ? context.itemTable()->get(itemId) : nullptr)
        {
            drawItemIcon(context, pItem->iconName, icon);
        }
    }
    else if (slot.kind == ActionBarSlotKind::Upkeep)
    {
        drawItemIcon(context, UpkeepSlotIcon, icon);
    }
    else if (slot.kind == ActionBarSlotKind::PetCommand)
    {
        painter.texture(
            GameplayPetHud::orderGlyph(slot.id, GameplayPetHud::aggressiveStance(context.partyReadOnly())), icon);
    }
    if (dim && slot.kind != ActionBarSlotKind::Spell)
    {
        painter.fill(icon, abgr(0x000000, 0x90));
    }
}
}
