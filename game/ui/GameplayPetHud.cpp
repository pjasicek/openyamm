#include "game/ui/GameplayPetHud.h"

#include "engine/Localization.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/party/Party.h"
#include "game/party/SpellCooldowns.h"
#include "game/party/SummonerPets.h"
#include "game/rules/GameRules.h"
#include "game/rules/SoloTalents.h"
#include "game/rules/maw/MawSoloTalents.h"
#include "game/tables/MonsterTable.h"
#include "game/ui/GameplayMenuRing.h"
#include "game/ui/GameplayObsidianPainter.h"
#include "game/ui/GameplaySoloHud.h"
#include "game/ui/GameplayUiSkin.h"
#include "game/ui/TouchHudLayout.h"

#include <SDL3/SDL_timer.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>

namespace OpenYAMM::Game
{
namespace
{
using GameplayObsidianColors::abgr;
using GameplayObsidianColors::Ivory;
using GameplayObsidianColors::Label;
using GameplayUiSkin::ArcMaterial;
using GameplayUiSkin::HealthBand;
using GameplayUiSkin::healthBand;

constexpr std::array<const char *, PetHud::OrderCount> Glyphs = {"obsidian_pet_glyph_attack",
    "obsidian_pet_glyph_defend", "obsidian_pet_glyph_stay", "obsidian_pet_glyph_follow", "obsidian_pet_glyph_recall"};
// The modes' colours (the study's MODES): the lit button's light, the grid's gem; Attack and Recall in gold.
constexpr std::array<uint32_t, PetHud::OrderCount> OrderColours = {abgr(0xe3b64c), abgr(0x5f8fc4), abgr(0xc49a4c),
    abgr(0x9aa79a), abgr(0xe3b64c)};
constexpr std::array<KeyboardAction, PetHud::OrderCount> OrderActions = {KeyboardAction::PetAttack,
    KeyboardAction::PetDefend, KeyboardAction::PetStay, KeyboardAction::PetFollow, KeyboardAction::PetRecall};
// Defend's other stance on the same button: its picture, and its ember-red light in place of Defend's blue.
constexpr char AggressiveGlyph[] = "obsidian_pet_glyph_aggressive";
constexpr uint32_t AggressiveColour = abgr(0xc4553a);
// A pet whose HP fell within this long shows the aggro mark.
constexpr uint64_t HitMemoryMilliseconds = 3000;
constexpr uint32_t BrassInner = abgr(0xc9ac6a);
constexpr uint32_t BrassOuter = abgr(0x8d7445);
constexpr uint32_t TimerGold = abgr(0xffd76a);
constexpr uint32_t AggroRed = abgr(0xe63c28, 0xe0);
constexpr uint32_t SweepDark = abgr(0x000000, 0xa3);
constexpr char NameFont[] = "Arrus";
constexpr char DigitFont[] = "SMALLNUM";

// The button that shows the party's mode: Defend's for Defend and Aggressive, then Stay's and Follow's.
size_t modeOrder(const Party &party)
{
    switch (party.petMode())
    {
    case PetMode::Stay:
        return 2;
    case PetMode::Follow:
        return 3;
    default:
        return PetHud::DefendOrder;
    }
}

// An order button's picture and lit colour in the party's mode.
const char *glyphOf(const Party &party, size_t order)
{
    return GameplayPetHud::orderGlyph(order, GameplayPetHud::aggressiveStance(&party));
}

uint32_t colourOf(const Party &party, size_t order)
{
    return order == PetHud::DefendOrder && GameplayPetHud::aggressiveStance(&party) ? AggressiveColour
                                                                                    : OrderColours[order];
}

// The study's pet faces by the kind a pet fights as, for a monster hud_faces does not name.
std::string fallbackFace(SummonedPetKind role)
{
    return role == SummonedPetKind::Fiend ? "obsidian_pet_face_imp" : "obsidian_pet_face_wolf";
}

std::string monsterName(GameplayScreenRuntime &context, int16_t monsterId)
{
    const MonsterTable *pMonsters = context.monsterTable();
    const MonsterTable::MonsterStatsEntry *pStats = pMonsters != nullptr ? pMonsters->findStatsById(monsterId)
        : nullptr;
    return pStats != nullptr ? Engine::localize(pStats->name) : std::string();
}

std::string petFace(const SummonerPetTable *pTable, int16_t monsterId, SummonedPetKind role)
{
    const std::string face = pTable != nullptr ? pTable->hudFace(monsterId) : std::string();
    return !face.empty() ? face : fallbackFace(role);
}

const GameplayPetHudState::Watch *findWatch(GameplayScreenRuntime &context, uint32_t actorId)
{
    for (const GameplayPetHudState::Watch &watch : context.interactionState().petHud.watches)
    {
        if (actorId != 0 && watch.actorId == actorId)
        {
            return &watch;
        }
    }

    return nullptr;
}

// Each living body's HP against last frame's (a fall marks it hit) and its longest time; bodies gone are forgotten.
void refreshWatches(GameplayScreenRuntime &context)
{
    const Party *pParty = context.partyReadOnly();
    std::vector<GameplayPetHudState::Watch> &watches = context.interactionState().petHud.watches;

    if (pParty == nullptr)
    {
        watches.clear();
        return;
    }

    const uint64_t now = SDL_GetTicks();

    for (GameplayPetHudState::Watch &watch : watches)
    {
        watch.seen = false;
    }

    for (const SummonedPet &pet : pParty->summonedPets())
    {
        if (pet.bodyActorId == 0)
        {
            continue;
        }

        auto found = std::find_if(watches.begin(), watches.end(),
            [&pet](const GameplayPetHudState::Watch &watch) { return watch.actorId == pet.bodyActorId; });

        if (found == watches.end())
        {
            watches.push_back({pet.bodyActorId, pet.currentHp, 0, pet.remainingSeconds, true});
            continue;
        }

        if (pet.currentHp < found->health)
        {
            found->hitTicks = now;
        }

        found->health = pet.currentHp;
        found->longestSeconds = std::max(found->longestSeconds, pet.remainingSeconds);
        found->seen = true;
    }

    std::erase_if(watches, [](const GameplayPetHudState::Watch &watch) { return !watch.seen; });
}

GameplayObsidianRect toObsidianRect(const PetHud::Rect &rect)
{
    return {rect.x, rect.y, rect.width, rect.height};
}

// The Obsidian painter with its round shapes open to the pet HUD.
class PetPainter : public GameplayObsidianPainter
{
public:
    PetPainter(GameplayScreenRuntime &context, float originX, float originY, float scale)
        : GameplayObsidianPainter(context, {originX, originY, 0, 0, scale})
    {
    }

    Rect at(const PetHud::Rect &rect) const
    {
        return this->rect(rect.x, rect.y, rect.width, rect.height);
    }

    void disc(uint32_t colour, const Rect &box) const
    {
        ellipse(solid(colour), box);
    }

    // A ring or an arc of a solid colour round the centre (pixels): `radius` to the stroke's middle.
    void arc(uint32_t colour, float centerX, float centerY, float radius, float stroke, float startDegrees = -90,
        float sweepDegrees = 360) const
    {
        const std::optional<GameplayHudTextureHandle> texture = solid(colour);

        if (texture && radius > 0 && stroke > 0 && sweepDegrees != 0)
        {
            m_context.gameplayUiRuntime().submitHudTexturedArc(texture->textureHandle,
                {centerX - radius, centerY - radius, 2 * radius, 2 * radius, scale()}, stroke, startDegrees,
                sweepDegrees);
        }
    }

    // A pie of the share from the top, clockwise (a cooldown's sweep).
    void wedge(uint32_t colour, float centerX, float centerY, float radius, float share) const
    {
        if (share > 0)
        {
            arc(colour, centerX, centerY, radius / 2, radius, -90, 360 * std::min(1.0f, share));
        }
    }

    // A soft round light (white, fading to its edge) tinted in the colour.
    void glow(uint32_t colour, const Rect &box, bool halo) const
    {
        const std::optional<GameplayHudTextureHandle> texture = glowTexture(halo);

        if (!texture || box.width <= 0)
        {
            return;
        }

        GameplayHudBatchQuad quad;
        quad.textureHandle = texture->textureHandle;
        quad.x = box.x;
        quad.y = box.y;
        quad.width = box.width;
        quad.height = box.height;
        quad.tintAbgr = colour;
        submit({quad});
    }

    void lineRect(const Rect &box, uint32_t colour, float width) const
    {
        Quads quads;
        const float line = std::max(1.0f, std::round(width * scale()));
        addFill(quads, {box.x, box.y, box.width, line}, colour);
        addFill(quads, {box.x, box.y + box.height - line, box.width, line}, colour);
        addFill(quads, {box.x, box.y, line, box.height}, colour);
        addFill(quads, {box.x + box.width - line, box.y, line, box.height}, colour);
        submit(quads);
    }

    // Digits centred on a point in pixels with a dark shadow, `height` in units.
    void centredDigits(const std::string &value, float centerX, float centerY, float height) const
    {
        const float x = (centerX - m_page.x) / scale();
        const float y = (centerY - m_page.y) / scale() - height / 2;
        const float shadow = std::max(0.5f, height / 14.0f);
        text(DigitFont, height, abgr(0x000000, 0xd0), value, x + shadow, y + shadow, 1);
        text(DigitFont, height, Ivory, value, x, y, 1);
    }

    // Light text with a one-pixel dark outline, as the unit frame's bars (GameplaySoloHud): readable on a bright fill.
    void outlinedText(const std::string &font, float height, uint32_t colour, const std::string &value, float x,
        float y, int align) const
    {
        const float pixel = 1.0f / std::max(0.01f, scale());
        constexpr std::array<std::array<float, 2>, 8> Offsets = {{{-1, 0}, {1, 0}, {0, -1}, {0, 1}, {-1, -1}, {1, -1},
            {-1, 1}, {1, 1}}};
        std::vector<Label> copies;
        copies.reserve(Offsets.size());

        for (const std::array<float, 2> &offset : Offsets)
        {
            copies.push_back({value, x + offset[0] * pixel, y + offset[1] * pixel, align});
        }

        texts(font, height, abgr(0x050708), copies);
        text(font, height, colour, value, x, y, align);
    }

    GameplayScreenRuntime &context() const
    {
        return m_context;
    }

private:
    std::optional<GameplayHudTextureHandle> glowTexture(bool halo) const
    {
        GameplayUiRuntime &runtime = m_context.gameplayUiRuntime();
        const std::string name = halo ? "__obsidian_pet_halo__" : "__obsidian_pet_glow__";
        constexpr const char *pSignature = "pet-glow-v1";
        std::optional<GameplayHudTextureHandle> texture = runtime.findCachedDynamicHudTexture(name, pSignature);

        if (texture)
        {
            return texture;
        }

        // The well's light: full in the middle, gone at the edge. The halo: a band round 0.7 of the radius, for the
        // aggro mark round a face's ring.
        constexpr int Size = 64;
        std::vector<uint8_t> pixels(Size * Size * 4);

        for (int y = 0; y < Size; ++y)
        {
            for (int x = 0; x < Size; ++x)
            {
                const float dx = (float(x) + 0.5f) / Size * 2 - 1;
                const float dy = (float(y) + 0.5f) / Size * 2 - 1;
                const float distance = std::sqrt(dx * dx + dy * dy);
                float alpha = 0;

                if (halo)
                {
                    const float away = std::abs(distance - 0.7f);
                    alpha = std::clamp(1.0f - away / (distance < 0.7f ? 0.35f : 0.3f), 0.0f, 1.0f);
                    alpha *= alpha;
                }
                else
                {
                    alpha = std::clamp(1.0f - distance, 0.0f, 1.0f) * 0.9f;
                }

                const size_t pixel = size_t(y * Size + x) * 4;
                pixels[pixel] = 255;
                pixels[pixel + 1] = 255;
                pixels[pixel + 2] = 255;
                pixels[pixel + 3] = uint8_t(std::lround(alpha * 255));
            }
        }

        texture = runtime.ensureDynamicHudTexture(name, Size, Size, pixels);

        if (texture)
        {
            runtime.setDynamicHudTextureContentSignature(name, pSignature);
        }

        return texture;
    }
};

// A face of the pet HUD in pixels, with its ring's gap and width in units of the painter's scale.
struct PlacedFace
{
    const GameplayPetHud::PetView *pPet = nullptr;
    GameplayObsidianRect face;
    float ringGap = 0;
    float ringWidth = 0;
    // A solo Summoner's bond meter (the Command path), on its first living pet's face: the share filled; negative for
    // none.
    float bondShare = -1.0f;
};

ArcMaterial healthMaterial(float health)
{
    const HealthBand band = healthBand(health);
    return band == HealthBand::High ? ArcMaterial::HealthHigh : band == HealthBand::Middle ? ArcMaterial::HealthMiddle
        : ArcMaterial::HealthLow;
}

// The faces in passes of one texture each: aggro halos, faces, the dead's veil, ring tracks, HP rings, brass rims,
// timers, cooldown sweeps and their seconds, aggro marks.
void renderFaces(const PetPainter &painter, const std::vector<PlacedFace> &faces)
{
    GameplayScreenRuntime &context = painter.context();
    const float scale = painter.scale();
    const auto centre = [](const PlacedFace &placed)
    {
        return std::array<float, 2>{placed.face.x + placed.face.width / 2, placed.face.y + placed.face.height / 2};
    };
    const auto ringRadius = [scale](const PlacedFace &placed)
    {
        return placed.face.width / 2 + placed.ringGap * scale;
    };

    for (const PlacedFace &placed : faces)
    {
        if (placed.pPet->underAttack && !placed.pPet->dead)
        {
            const std::array<float, 2> c = centre(placed);
            const float radius = (ringRadius(placed) + placed.ringWidth * scale / 2) / 0.7f + 1.5f * scale;
            painter.glow(AggroRed, {c[0] - radius, c[1] - radius, 2 * radius, 2 * radius}, true);
        }
    }

    for (const PlacedFace &placed : faces)
    {
        const GameplayPetHud::PetView &pet = *placed.pPet;
        painter.disc(abgr(0x0b0f0c), placed.face);
        const std::optional<GameplayHudTextureHandle> texture =
            context.gameplayUiRuntime().ensureHudTextureLoaded(pet.face);

        if (!texture)
        {
            continue;
        }

        if (pet.count <= 1)
        {
            context.gameplayUiRuntime().submitHudTexturedEllipse(texture->textureHandle, placed.face.x, placed.face.y,
                placed.face.width, placed.face.height);
            continue;
        }

        // A swarm: three small faces in one medallion.
        const float small = placed.face.width * 0.5f;
        const std::array<float, 2> c = centre(placed);
        constexpr std::array<std::array<float, 2>, 3> Offsets = {{{-0.24f, -0.2f}, {0.24f, -0.2f}, {0.0f, 0.22f}}};

        for (const std::array<float, 2> &offset : Offsets)
        {
            context.gameplayUiRuntime().submitHudTexturedEllipse(texture->textureHandle,
                c[0] + offset[0] * placed.face.width - small / 2, c[1] + offset[1] * placed.face.width - small / 2,
                small, small);
        }
    }

    for (const PlacedFace &placed : faces)
    {
        if (placed.pPet->dead)
        {
            painter.disc(abgr(0x26292a, 0xc0), placed.face);
        }
    }

    for (const PlacedFace &placed : faces)
    {
        const std::array<float, 2> c = centre(placed);
        painter.arc(abgr(0x0a0c0b), c[0], c[1], ringRadius(placed), (placed.ringWidth + 0.9f) * scale);
    }

    for (const PlacedFace &placed : faces)
    {
        if (placed.pPet->dead || placed.pPet->health <= 0)
        {
            continue;
        }

        const std::array<float, 2> c = centre(placed);
        const float radius = ringRadius(placed);
        GameplayUiSkin::renderArc(context, {c[0] - radius, c[1] - radius, 2 * radius, 2 * radius, scale},
            placed.ringWidth, -90, 360, healthMaterial(placed.pPet->health), 0,
            std::clamp(placed.pPet->health, 0.0f, 1.0f));
    }

    for (const PlacedFace &placed : faces)
    {
        const std::array<float, 2> c = centre(placed);
        painter.arc(BrassInner, c[0], c[1], placed.face.width / 2, 0.6f * scale);
    }

    for (const PlacedFace &placed : faces)
    {
        const std::array<float, 2> c = centre(placed);
        painter.arc(BrassOuter, c[0], c[1], ringRadius(placed) + (placed.ringWidth / 2 + 0.35f) * scale,
            0.5f * scale);
    }

    for (const PlacedFace &placed : faces)
    {
        if (placed.pPet->timerShare > 0 && !placed.pPet->dead)
        {
            const std::array<float, 2> c = centre(placed);
            painter.arc(TimerGold, c[0], c[1], ringRadius(placed) + (placed.ringWidth / 2 + 1.3f) * scale,
                1.1f * scale, -90, 360 * placed.pPet->timerShare);
        }
    }

    // A solo Summoner's bond meter (the Command path): an arc round the face's right side, outside its rings, from the
    // foot up to the crown, in the rage arc's look (red while it fills, gold when full: Feeding Frenzy can be used).
    for (const PlacedFace &placed : faces)
    {
        if (placed.bondShare < 0.0f)
        {
            continue;
        }

        constexpr float BondStart = 85.0f;
        constexpr float BondSweep = -165.0f;
        const std::array<float, 2> c = centre(placed);
        const float radius = ringRadius(placed) + (placed.ringWidth / 2 + 3.2f) * scale;
        const GameplayResolvedHudLayoutElement arc = {c[0] - radius, c[1] - radius, 2 * radius, 2 * radius, scale};
        const float bond = std::clamp(placed.bondShare, 0.0f, 1.0f);
        GameplayUiSkin::renderArc(context, arc, 2.9f, BondStart, BondSweep, ArcMaterial::TrackEdge);
        GameplayUiSkin::renderArc(context, arc, 2.1f, BondStart, BondSweep, ArcMaterial::Track);

        if (bond > 0.0f)
        {
            GameplayUiSkin::renderArc(context, arc, 1.8f, BondStart, BondSweep,
                bond >= 1.0f ? ArcMaterial::RageFull : ArcMaterial::Rage, 0, bond);
        }
    }

    for (const PlacedFace &placed : faces)
    {
        if (placed.pPet->dead)
        {
            const std::array<float, 2> c = centre(placed);
            painter.wedge(SweepDark, c[0], c[1], placed.face.width / 2,
                PetHud::cooldownShare(placed.pPet->cooldownSeconds, placed.pPet->cooldownTotal));
        }
    }

    for (const PlacedFace &placed : faces)
    {
        if (placed.pPet->dead && placed.pPet->cooldownSeconds > 0)
        {
            const std::array<float, 2> c = centre(placed);
            painter.centredDigits(std::to_string(int(std::ceil(placed.pPet->cooldownSeconds))), c[0], c[1],
                std::max(5.5f, placed.face.width / scale * 0.42f));
        }
    }

    for (const PlacedFace &placed : faces)
    {
        if (placed.pPet->underAttack && !placed.pPet->dead)
        {
            const std::array<float, 2> c = centre(placed);
            const float reach = (ringRadius(placed) + placed.ringWidth * scale / 2) * 0.72f;
            // At least 8 units: the diamond's art (76 texels) drawn smaller breaks up into a few pixels.
            const float size = std::max(8.0f * scale, placed.face.width * 0.34f);
            painter.texture("obsidian_aggro_combat", {c[0] + reach - size / 2, c[1] - reach - size / 2, size,
                size * 1.08f});
        }
    }
}

// The badges of the party's Summoners: each portrait's pets, at most two.
std::vector<std::pair<size_t, std::vector<GameplayPetHud::PetView>>> partyBadges(GameplayScreenRuntime &context)
{
    std::vector<std::pair<size_t, std::vector<GameplayPetHud::PetView>>> result;
    const Party *pParty = context.partyReadOnly();

    if (pParty == nullptr || pParty->summonerPetTable() == nullptr)
    {
        return result;
    }

    const size_t portraits = std::min(Party::MaxMembers, pParty->members().size());

    for (size_t member = 0; member < portraits; ++member)
    {
        std::vector<GameplayPetHud::PetView> pets = GameplayPetHud::memberPets(context, member, true);

        if (pets.size() > PetHud::BadgesPerSummoner)
        {
            pets.resize(PetHud::BadgesPerSummoner);
        }

        if (!pets.empty())
        {
            result.emplace_back(member, std::move(pets));
        }
    }

    return result;
}

// The solo frames' origin and scale, the frames' top and left (units), and the pets they show.
struct SoloPlacement
{
    GameplayResolvedHudLayoutElement frame;
    float top = PetHud::SoloFrameY;
    float left = PetHud::SoloFrameX;
    bool row = true;
    std::vector<GameplayPetHud::PetView> pets;
};

std::optional<SoloPlacement> soloPlacement(GameplayScreenRuntime &context, int width, int height)
{
    const Party *pParty = context.partyReadOnly();

    if (pParty == nullptr || !context.soloHud() || pParty->summonerPetTable() == nullptr
        || context.currentHudScreenState() != GameplayHudScreenState::Gameplay)
    {
        return std::nullopt;
    }

    const std::optional<GameplayResolvedHudLayoutElement> frame =
        context.resolveHudLayoutElement("SoloUnitFrame", width, height, 0, 0);

    if (!frame || frame->scale <= 0)
    {
        return std::nullopt;
    }

    SoloPlacement placement;
    placement.frame = *frame;
    placement.pets = GameplayPetHud::memberPets(context, pParty->activeMemberIndex(), true);

    // The orders' row shows while a pet lives (with the frames of its dead), the frames while any shows.
    const bool living = std::any_of(placement.pets.begin(), placement.pets.end(),
        [](const GameplayPetHud::PetView &pet) { return !pet.dead; });

    if (placement.pets.empty())
    {
        return std::nullopt;
    }

    const bool touch = touchHudLayout();
    placement.left = touch ? PetHud::SoloTouchFrameX : PetHud::SoloFrameX;
    // The orders' row, unless the player hid the orders (Interface, Pet orders: Hidden).
    placement.row = living && !touch && PetHud::barShown(context.petBarStyle());
    // Under the buff and condition rows where they reach lower.
    placement.top = std::max(PetHud::SoloFrameY, GameplaySoloHud::buffRowsBottom(context, width, height) + 1.0f);
    return placement;
}

std::string secondsText(float seconds)
{
    return std::to_string(int(std::ceil(std::max(0.0f, seconds))));
}
}

std::vector<GameplayPetHud::PetView> GameplayPetHud::memberPets(GameplayScreenRuntime &context, size_t memberIndex,
    bool timed)
{
    std::vector<PetView> result;
    const Party *pParty = context.partyReadOnly();
    const SummonerPetTable *pTable = pParty != nullptr ? pParty->summonerPetTable() : nullptr;

    if (pTable == nullptr)
    {
        return result;
    }

    const uint64_t now = SDL_GetTicks();
    std::optional<size_t> swarm;
    size_t lasting = 0;

    for (size_t index = 0; index < pParty->summonedPets().size(); ++index)
    {
        const SummonedPet &pet = pParty->summonedPets()[index];

        if (pet.ownerMemberIndex != memberIndex || (!timed && !isCalledPet(pet.kind)))
        {
            continue;
        }

        const float health = pet.maxHp > 0 ? std::clamp(float(pet.currentHp) / float(pet.maxHp), 0.0f, 1.0f) : 0.0f;
        const GameplayPetHudState::Watch *pWatch = findWatch(context, pet.bodyActorId);
        const bool hit = pWatch != nullptr && pWatch->hitTicks != 0 && now - pWatch->hitTicks < HitMemoryMilliseconds;

        // A swarm's minions show as one, with the least time left.
        if (pet.kind == SummonedPetKind::Swarm && swarm)
        {
            PetView &shown = result[*swarm];
            shown.count += 1;
            shown.currentHp += pet.currentHp;
            shown.maxHp += pet.maxHp;
            shown.health = shown.maxHp > 0 ? float(shown.currentHp) / float(shown.maxHp) : 0.0f;
            shown.underAttack = shown.underAttack || hit;
            shown.timerSeconds = std::min(shown.timerSeconds, pet.remainingSeconds);
            continue;
        }

        PetView view;
        view.record = index;
        view.kind = pet.kind;
        view.face = petFace(pTable, pet.monsterId, petRole(pet));
        view.name = monsterName(context, pet.monsterId);
        view.currentHp = pet.currentHp;
        view.maxHp = pet.maxHp;
        view.health = health;
        view.underAttack = hit;
        view.timerSeconds = pet.remainingSeconds;

        if (pet.remainingSeconds > 0)
        {
            const float longest = pWatch != nullptr ? std::max(pWatch->longestSeconds, pet.remainingSeconds)
                : pet.remainingSeconds;
            view.timerShare = PetHud::cooldownShare(pet.remainingSeconds, longest);
        }

        if (pet.kind == SummonedPetKind::Swarm)
        {
            swarm = result.size();
        }

        lasting += isCalledPet(pet.kind) ? 1 : 0;
        result.push_back(std::move(view));
    }

    // The lasting pets first, then the timed ones.
    std::stable_sort(result.begin(), result.end(), [](const PetView &left, const PetView &right)
    {
        return isCalledPet(left.kind) && !isCalledPet(right.kind);
    });

    // A dead pet shows while its summon cools down, as many as the summoner's cap leaves room for.
    const Character *pMember = pParty->member(memberIndex);
    const CharacterSkill *pSkill = pMember != nullptr ? pMember->findSkill("Summoning") : nullptr;

    if (pSkill == nullptr || pSkill->mastery == SkillMastery::None)
    {
        return result;
    }

    const size_t cap = summonerPetCap(pSkill->mastery);
    // A solo Summoner's Swift Return shortens the wait.
    const float total = pTable->rulesetRow(pParty->rules().monsters.petRulesetRow()).cooldownSeconds
        * (MawSoloTalents::commandTalentsApply(*pParty) ? MawSoloTalents::swiftReturnScale(*pMember) : 1.0f);

    for (SummonedPetKind kind : {SummonedPetKind::Beast, SummonedPetKind::Fiend})
    {
        const float left = spellCooldownRemaining(*pMember, summonSpellForPetKind(kind));
        const bool alive = std::any_of(result.begin(), result.end(),
            [kind](const PetView &view) { return view.kind == kind; });

        if (left <= 0 || alive || lasting >= cap)
        {
            continue;
        }

        const int16_t monsterId = pTable->poolMonster(kind, pSkill->mastery);
        PetView view;
        view.kind = kind;
        view.face = petFace(pTable, monsterId, kind);
        view.name = monsterName(context, monsterId);
        view.dead = true;
        view.health = 0;
        view.cooldownSeconds = left;
        view.cooldownTotal = std::max(total, left);
        lasting += 1;
        result.push_back(std::move(view));
    }

    return result;
}

KeyboardAction GameplayPetHud::orderAction(size_t order)
{
    return OrderActions[std::min(order, PetHud::OrderCount - 1)];
}

bool GameplayPetHud::aggressiveStance(const Party *pParty)
{
    return pParty != nullptr && pParty->petMode() == PetMode::Aggressive;
}

std::string GameplayPetHud::orderName(size_t order, bool aggressive)
{
    switch (order)
    {
    case 0:
        return Engine::tr("Attack");
    case 1:
        return aggressive ? Engine::tr("Aggressive") : Engine::tr("Defend");
    case 2:
        return Engine::tr("Stay");
    case 3:
        return Engine::tr("Follow");
    default:
        return Engine::trc("pet order", "Recall");
    }
}

std::string GameplayPetHud::orderDescription(size_t order)
{
    switch (order)
    {
    case 0:
        return Engine::tr("The pets go for your target");
    case 1:
        return Engine::tr("The pets fight what comes near the party; again for Aggressive: they go after whatever "
                          "fights the party");
    case 2:
        return Engine::tr("The pets hold where they stand and fight what comes near");
    case 3:
        return Engine::tr("The pets follow and never fight");
    default:
        return Engine::tr("The pets jump back to you");
    }
}

bool GameplayPetHud::memberCommandsPets(const Party &party, const Character &member)
{
    const CharacterSkill *pSkill = member.findSkill("Summoning");
    return party.summonerPetTable() != nullptr && pSkill != nullptr && pSkill->mastery != SkillMastery::None;
}

const char *GameplayPetHud::orderGlyph(size_t order, bool aggressive)
{
    return order == PetHud::DefendOrder && aggressive ? AggressiveGlyph
                                                      : Glyphs[std::min(order, PetHud::OrderCount - 1)];
}

std::string GameplayPetHud::orderTooltip(GameplayScreenRuntime &context, size_t order)
{
    const InputBinding binding = context.settingsSnapshot().keyboard.binding(orderAction(order));
    const std::string key = binding.kind == InputBindingKind::None ? Engine::tr("unbound")
        : inputBindingDisplayName(binding);
    const Party *pParty = context.partyReadOnly();
    const bool lit = pParty != nullptr && orderLit(*pParty, order);

    switch (order)
    {
    case 0:
        return Engine::tr("Attack: the pets go for your target ({key})", {{"key", key}});
    case 1:
        if (lit && aggressiveStance(pParty))
        {
            return Engine::tr("Aggressive, the pets' order now: they go after whatever is fighting the party, out to "
                              "the edge of the party's yellow alert. Press again for Defend ({key})", {{"key", key}});
        }

        return lit ? Engine::tr("Defend, the pets' order now: they fight what comes near the party. Press again for "
                                "Aggressive ({key})", {{"key", key}})
                   : Engine::tr("Defend: the pets fight what comes near the party ({key})", {{"key", key}});
    case 2:
        return lit ? Engine::tr("Stay, the pets' order now: they hold where they stand ({key})", {{"key", key}})
                   : Engine::tr("Stay: the pets hold where they stand and fight what comes near ({key})",
                         {{"key", key}});
    case 3:
        return lit ? Engine::tr("Follow, the pets' order now: they follow and never fight ({key})", {{"key", key}})
                   : Engine::tr("Follow: the pets follow and never fight ({key})", {{"key", key}});
    default:
    {
        const float left = pParty != nullptr ? pParty->petRecallCooldownSeconds() : 0.0f;
        return left > 0 ? Engine::tr("Recall: the pets jump back to you, ready in {seconds} s ({key})",
                              {{"seconds", secondsText(left)}, {"key", key}})
                        : Engine::tr("Recall: the pets jump back to you ({key})", {{"key", key}});
    }
    }
}

bool GameplayPetHud::orderLit(const Party &party, size_t order)
{
    return order >= 1 && order <= 3 && modeOrder(party) == order;
}

bool GameplayPetHud::orderPressed(const Party &party, size_t order)
{
    return order == PetHud::AttackOrder && party.petAttackActorId() != 0;
}

void GameplayPetHud::issueOrder(GameplayScreenRuntime &context, size_t order)
{
    context.interactionState().pulsedAction = orderAction(order);
}

std::optional<GameplayPetHud::PlacedCompartment> GameplayPetHud::placedCompartment(GameplayScreenRuntime &context,
    int width, int height)
{
    const Party *pParty = context.partyReadOnly();

    if (pParty == nullptr || !context.petCompartmentShown()
        || activeEventDialogHidesPartyFrame(context.activeEventDialog()))
    {
        return std::nullopt;
    }

    const std::optional<GameplayResolvedHudLayoutElement> bar =
        context.resolveHudLayoutElement("OutdoorGameplayBasebar", width, height, 0, 0);

    if (!bar || bar->scale <= 0)
    {
        return std::nullopt;
    }

    PlacedCompartment placed;
    const size_t portraits = std::clamp<size_t>(pParty->members().size(), 1, Party::MaxMembers);
    placed.layout = PetHud::compartment(context.petBarStyle(), portraits, touchHudLayout());
    placed.x = bar->x;
    placed.y = bar->y;
    placed.scale = bar->scale;
    return placed;
}

std::optional<PetHud::Rect> GameplayPetHud::orderButtonRect(GameplayScreenRuntime &context, int width, int height,
    size_t order)
{
    if (order >= PetHud::OrderCount)
    {
        return std::nullopt;
    }

    if (const std::optional<SoloPlacement> solo = soloPlacement(context, width, height); solo && solo->row)
    {
        const size_t frames = solo->pets.size();
        const PetHud::Rect unit = PetHud::soloOrderRow(frames, solo->top)[order];
        const GameplayResolvedHudLayoutElement &frame = solo->frame;
        return PetHud::Rect{frame.x + unit.x * frame.scale, frame.y + unit.y * frame.scale, unit.width * frame.scale,
            unit.height * frame.scale};
    }

    if (touchHudLayout())
    {
        return std::nullopt;
    }

    if (const std::optional<PlacedCompartment> placed = placedCompartment(context, width, height))
    {
        return placed->onScreen(placed->layout.buttons[order]);
    }

    return std::nullopt;
}

void GameplayPetHud::renderLitHalo(GameplayScreenRuntime &context, const PetHud::Rect &plate)
{
    // The halo texture's band lies at 0.7 of its radius: there it meets the plate's rim.
    const float radius = plate.width / 2 / 0.7f;
    const PetPainter painter(context, 0, 0, 1);
    painter.glow(abgr(0xffc95a, 0xe0), {plate.centerX() - radius, plate.centerY() - radius, 2 * radius, 2 * radius},
        true);
}

void GameplayPetHud::renderCooldownSweep(GameplayScreenRuntime &context, float centerX, float centerY, float radius,
    float share, float seconds, float scale)
{
    const PetPainter painter(context, 0, 0, scale);
    painter.wedge(SweepDark, centerX, centerY, radius, share);

    if (seconds > 0)
    {
        painter.centredDigits(secondsText(seconds), centerX, centerY, std::max(5.0f, radius * 2 / scale * 0.42f));
    }
}

void GameplayPetHud::renderCompartment(GameplayScreenRuntime &context, int width, int height)
{
    const std::optional<PlacedCompartment> placed = placedCompartment(context, width, height);
    const Party *pParty = context.partyReadOnly();

    if (!placed || pParty == nullptr)
    {
        return;
    }

    const PetHud::Compartment &layout = placed->layout;
    const PetPainter painter(context, placed->x, placed->y, placed->scale);
    const bool touch = touchHudLayout();
    const GameplayOverlayInteractionState &interaction = context.interactionState();
    painter.texture("obsidian_pet_pillar", painter.at(layout.pillar));
    painter.texture("obsidian_pet_panel", painter.at(layout.panel));
    painter.texture(layout.round ? "obsidian_pet_compass" : "obsidian_pet_grid", painter.at(layout.plate));

    std::array<bool, PetHud::OrderCount> lit = {};
    std::array<bool, PetHud::OrderCount> pressed = {};

    for (size_t order = 0; order < PetHud::OrderCount; ++order)
    {
        lit[order] = orderLit(*pParty, order);
        // On a touch screen the compartment is one tap target: it shows the mode and the cooldown, never a press.
        const bool held = !touch && interaction.gameplayHudClickLatch
            && interaction.gameplayHudPressedTarget.type == GameplayHudPointerTargetType::PetOrder
            && interaction.gameplayHudPressedTarget.index == order;
        pressed[order] = !touch && (held || orderPressed(*pParty, order));
    }

    // The wells' dark, the lit mode's light, the pictures, the sweep, then the rims (one pass each).
    for (size_t order = 0; order < PetHud::OrderCount; ++order)
    {
        const GameplayObsidianRect well = painter.at(layout.buttons[order]);

        if (layout.round)
        {
            painter.disc(abgr(0x0b100d), well);
        }
        else
        {
            painter.fill(well, abgr(0x0b100d));
        }
    }

    for (size_t order = 0; order < PetHud::OrderCount; ++order)
    {
        if (lit[order])
        {
            painter.glow(colourOf(*pParty, order), painter.at(layout.buttons[order]), false);
        }
    }

    for (size_t order = 0; order < PetHud::OrderCount; ++order)
    {
        const PetHud::Rect &button = layout.buttons[order];
        const float size = button.width * PetHud::GlyphShare;
        const float drop = pressed[order] ? button.width * 0.04f : 0.0f;
        painter.texture(glyphOf(*pParty, order), painter.at({button.centerX() - size / 2,
            button.centerY() - size / 2 + drop, size, size}), pressed[order] ? 0xffc7c7c7u : 0xffffffffu);
    }

    const float recallLeft = pParty->petRecallCooldownSeconds();

    if (recallLeft > 0)
    {
        const GameplayObsidianRect well = painter.at(layout.buttons[PetHud::RecallOrder]);
        const float total = pParty->summonerPetTable() != nullptr
            ? pParty->summonerPetTable()->recallCooldownSeconds : recallLeft;
        renderCooldownSweep(context, well.x + well.width / 2, well.y + well.height / 2, well.width / 2,
            PetHud::cooldownShare(recallLeft, std::max(total, recallLeft)), recallLeft, placed->scale);
    }

    if (layout.round)
    {
        for (const char *pRim : {"obsidian_pet_rim_normal", "obsidian_pet_rim_lit", "obsidian_pet_rim_pressed"})
        {
            for (size_t order = 0; order < PetHud::OrderCount; ++order)
            {
                const char *pWanted = pressed[order] ? "obsidian_pet_rim_pressed"
                    : lit[order] ? "obsidian_pet_rim_lit" : "obsidian_pet_rim_normal";

                if (std::string_view(pWanted) != pRim)
                {
                    continue;
                }

                const float hole = pressed[order] ? PetHud::RimHolePressed
                    : lit[order] ? PetHud::RimHoleLit : PetHud::RimHoleNormal;
                const PetHud::Rect &button = layout.buttons[order];
                const float size = button.width / hole;
                painter.texture(pRim, painter.at({button.centerX() - size / 2, button.centerY() - size / 2, size,
                    size}));
            }
        }

        return;
    }

    // The grid plate's own brass lips are its rims: the mode gets a gold edge and glow, a press a dark inset.
    for (size_t order = 0; order < PetHud::OrderCount; ++order)
    {
        const GameplayObsidianRect well = painter.at(layout.buttons[order]);

        if (lit[order])
        {
            painter.lineRect(well, abgr(0xf2d27a), 1.1f);
        }
        else if (pressed[order])
        {
            painter.fill({well.x, well.y, well.width, well.height * 0.22f}, abgr(0x000000, 0xb0));
        }
    }

    const uint32_t gemColour = colourOf(*pParty, modeOrder(*pParty));
    const GameplayObsidianRect gem = painter.at(layout.gem);
    const float halo = gem.width * 0.6f;
    painter.glow(gemColour, {gem.x - halo, gem.y - halo, gem.width + 2 * halo, gem.height + 2 * halo}, false);
    painter.disc(gemColour & 0xd8ffffffu, gem);
}

void GameplayPetHud::renderBadges(GameplayScreenRuntime &context, int width, int height)
{
    refreshWatches(context);

    if (context.soloHud())
    {
        return;
    }

    const std::vector<std::pair<size_t, std::vector<PetView>>> badges = partyBadges(context);

    if (badges.empty())
    {
        return;
    }

    std::vector<PlacedFace> faces;
    float scale = 1;

    for (const auto &[member, pets] : badges)
    {
        const std::optional<GameplayResolvedHudLayoutElement> slot =
            context.resolveHudLayoutElement("ObsidianPc" + std::to_string(member + 1), width, height, 0, 0);

        if (!slot || slot->scale <= 0)
        {
            continue;
        }

        scale = slot->scale;

        for (size_t index = 0; index < pets.size(); ++index)
        {
            const PetHud::Rect unit = PetHud::badge(index);
            faces.push_back({&pets[index], {slot->x + unit.x * scale, slot->y + unit.y * scale, unit.width * scale,
                unit.height * scale}, PetHud::BadgeRingGap, PetHud::BadgeRingWidth});
        }
    }

    renderFaces(PetPainter(context, 0, 0, scale), faces);
}

void GameplayPetHud::renderPetFace(GameplayScreenRuntime &context, const PetView &pet, const PetHud::Rect &face,
    float ringGap, float ringWidth, float scale)
{
    renderFaces(PetPainter(context, 0, 0, scale), {{&pet, toObsidianRect(face), ringGap, ringWidth}});
}

void GameplayPetHud::renderSoloPets(GameplayScreenRuntime &context, int width, int height)
{
    refreshWatches(context);
    const std::optional<SoloPlacement> placement = soloPlacement(context, width, height);
    const Party *pParty = context.partyReadOnly();

    if (!placement || pParty == nullptr)
    {
        return;
    }

    const GameplayResolvedHudLayoutElement &origin = placement->frame;
    const PetPainter painter(context, origin.x, origin.y, origin.scale);
    std::vector<PlacedFace> faces;
    std::vector<PetHud::SoloPetFrame> frames;

    for (size_t index = 0; index < placement->pets.size(); ++index)
    {
        frames.push_back(PetHud::soloPetFrame(index, placement->top, placement->left));
    }

    // The boxes, the HP bars' wells and fills, the timers, then the text and the faces.
    for (const PetHud::SoloPetFrame &frame : frames)
    {
        const GameplayObsidianRect box = painter.at(frame.box);
        painter.fill(box, abgr(0x161d19, 0xf0));
        painter.lineRect(box, BrassOuter, 0.6f);
    }

    for (size_t index = 0; index < frames.size(); ++index)
    {
        const PetHud::SoloPetFrame &frame = frames[index];
        const PetView &pet = placement->pets[index];
        const GameplayObsidianRect bar = painter.at(frame.health);
        painter.fill(bar, abgr(0x060807));
        painter.lineRect(bar, abgr(0x3a3020), 0.5f);

        if (!pet.dead && pet.health > 0)
        {
            const GameplayObsidianRect inner = painter.at({frame.health.x + 0.6f, frame.health.y + 0.6f,
                (frame.health.width - 1.2f) * pet.health, frame.health.height - 1.2f});
            if (const std::optional<GameplayHudTextureHandle> fill = GameplayUiSkin::healthMeterTexture(context,
                    pet.health))
            {
                context.gameplayUiRuntime().submitHudTexturedQuad(fill->textureHandle, inner.x, inner.y, inner.width,
                    inner.height);
            }
        }

        if (pet.timerShare > 0 && !pet.dead)
        {
            painter.fill(painter.at(frame.timer), abgr(0x1a160c));
            painter.fill(painter.at({frame.timer.x, frame.timer.y, frame.timer.width * pet.timerShare,
                frame.timer.height}), TimerGold);
        }
    }

    for (size_t index = 0; index < frames.size(); ++index)
    {
        const PetHud::SoloPetFrame &frame = frames[index];
        const PetView &pet = placement->pets[index];
        const std::string name = pet.count > 1
            ? Engine::tr("{name} ({count})", {{"name", pet.name}, {"count", int64_t(pet.count)}}) : pet.name;
        const float nameRoom = frame.name.width - (pet.timerShare > 0 ? 14.0f : 0.0f);
        painter.text(NameFont, 7.4f, Label, painter.fitted(NameFont, 7.4f, name, nameRoom), frame.name.x,
            frame.name.y);

        if (pet.timerShare > 0 && !pet.dead)
        {
            painter.outlinedText("Arrus", 6.4f, TimerGold, Engine::tr("{seconds} s", {{"seconds",
                secondsText(pet.timerSeconds)}}), frame.box.x + frame.box.width - 2.5f, frame.name.y, 2);
        }

        const std::string value = pet.dead
            ? Engine::tr("summon ready in {seconds} s", {{"seconds", secondsText(pet.cooldownSeconds)}})
            : std::to_string(pet.currentHp) + " / " + std::to_string(pet.maxHp);
        // As the unit frame's bars: Arrus at 0.72 of the bar's height, outlined.
        painter.outlinedText("Arrus", frame.health.height * 0.72f, pet.dead ? abgr(0xcfc6ae) : Ivory, value,
            frame.health.centerX(), frame.health.y + frame.health.height * 0.11f, 1);
    }

    // A solo Summoner on the Command path: the bond meter round its first living pet's face.
    const Character *pHero = pParty->activeMember();
    const bool bondMeter = context.soloTalents() && pHero != nullptr && hasBondMeter(soloTalentTable(), *pHero);
    bool bondShown = false;

    for (size_t index = 0; index < frames.size(); ++index)
    {
        const PetView &pet = placement->pets[index];
        const bool bondHere = bondMeter && !bondShown && !pet.dead;
        bondShown = bondShown || bondHere;
        faces.push_back({&pet, painter.at(frames[index].face), 1.4f, 2.2f,
            bondHere ? pHero->talentState.bond / std::max(1.0f, soloTalentTable().bond().maximum) : -1.0f});
    }

    renderFaces(painter, faces);

    if (!placement->row)
    {
        return;
    }

    // The orders' row: Attack | Defend Stay Follow | Recall, as the compartment's buttons.
    const std::array<PetHud::Rect, PetHud::OrderCount> row = PetHud::soloOrderRow(frames.size(), placement->top);
    const GameplayOverlayInteractionState &interaction = context.interactionState();

    for (size_t order = 0; order < PetHud::OrderCount; ++order)
    {
        const GameplayObsidianRect slot = painter.at(row[order]);
        painter.fill(slot, abgr(0x0c1210));
    }

    for (size_t order = 0; order < PetHud::OrderCount; ++order)
    {
        if (orderLit(*pParty, order))
        {
            painter.glow(colourOf(*pParty, order), painter.at(row[order]), false);
        }
    }

    for (size_t order = 0; order < PetHud::OrderCount; ++order)
    {
        const bool held = interaction.gameplayHudClickLatch
            && interaction.gameplayHudPressedTarget.type == GameplayHudPointerTargetType::PetOrder
            && interaction.gameplayHudPressedTarget.index == order;
        const bool pressed = held || orderPressed(*pParty, order);
        const PetHud::Rect &slot = row[order];
        const float inset = slot.width * 0.1f;
        painter.texture(glyphOf(*pParty, order), painter.at({slot.x + inset, slot.y + inset + (pressed ? 0.6f : 0.0f),
            slot.width - 2 * inset, slot.height - 2 * inset}), pressed ? 0xffc7c7c7u : 0xffffffffu);
    }

    const float recallLeft = pParty->petRecallCooldownSeconds();

    if (recallLeft > 0)
    {
        const GameplayObsidianRect slot = painter.at(row[PetHud::RecallOrder]);
        const float total = pParty->summonerPetTable()->recallCooldownSeconds;
        const float share = PetHud::cooldownShare(recallLeft, std::max(total, recallLeft));
        painter.fill({slot.x, slot.y, slot.width, slot.height * share}, abgr(0x040608, 0xbc));
        painter.centredDigits(secondsText(recallLeft), slot.x + slot.width / 2, slot.y + slot.height / 2, 7.6f);
    }

    for (size_t order = 0; order < PetHud::OrderCount; ++order)
    {
        const GameplayObsidianRect slot = painter.at(row[order]);
        const bool lit = orderLit(*pParty, order) || orderPressed(*pParty, order);
        painter.lineRect(slot, lit ? abgr(0xf2d27a) : abgr(0x6f5c36), lit ? 1.0f : 0.6f);
    }
}

std::optional<PetHud::Rect> GameplayPetHud::touchPetButtonRect(GameplayScreenRuntime &context, int width,
    int height)
{
    const Party *pParty = context.partyReadOnly();

    if (!touchHudLayout() || pParty == nullptr || pParty->summonedPets().empty()
        || context.currentHudScreenState() != GameplayHudScreenState::Gameplay)
    {
        return std::nullopt;
    }

    const std::optional<GameplayResolvedHudLayoutElement> rect =
        context.resolveHudLayoutElement("OutdoorMobileButtonPet", width, height, 0, 0);
    return rect ? std::optional<PetHud::Rect>(PetHud::Rect{rect->x, rect->y, rect->width, rect->height})
                : std::nullopt;
}

void GameplayPetHud::renderTouchPetButton(GameplayScreenRuntime &context, int width, int height)
{
    const std::optional<PetHud::Rect> button = touchPetButtonRect(context, width, height);
    const Party *pParty = context.partyReadOnly();

    if (!button || pParty == nullptr)
    {
        return;
    }

    const GameplayOverlayInteractionState &interaction = context.interactionState();
    const bool pressed = (interaction.gameplayHudClickLatch
        && interaction.gameplayHudPressedTarget.type == GameplayHudPointerTargetType::PetButton)
        || (interaction.menuRing.open && interaction.menuRing.petOrders);
    const PetPainter painter(context, 0, 0, 1);
    const GameplayObsidianRect plate = toObsidianRect(*button);
    painter.texture(pressed ? "obsidian_touch_pressed" : "obsidian_touch_normal", plate);
    // The mode's picture, and the claws' pip (a tap is Attack).
    const float icon = plate.width * 0.62f;
    const float drop = pressed ? plate.width * 0.015f : 0.0f;
    painter.texture(glyphOf(*pParty, modeOrder(*pParty)), {plate.x + (plate.width - icon) / 2,
        plate.y + (plate.height - icon) / 2 + drop, icon, icon});
    const float pip = plate.width * 0.3f;
    const GameplayObsidianRect pipBox = {plate.x + plate.width - pip * 0.95f, plate.y + plate.height - pip * 0.95f,
        pip, pip};
    painter.disc(abgr(0x0b0f0c), pipBox);
    painter.texture(Glyphs[PetHud::AttackOrder], {pipBox.x + pip * 0.1f, pipBox.y + pip * 0.1f, pip * 0.8f,
        pip * 0.8f});
    painter.arc(BrassInner, pipBox.x + pip / 2, pipBox.y + pip / 2, pip / 2, std::max(1.0f, plate.width / 80));
    context.gameplayUiRuntime().addRenderedGamepadButton(plate.x, plate.y, plate.width, plate.height);
}

std::optional<GameplayHudPointerTarget> GameplayPetHud::targetAt(GameplayScreenRuntime &context, int width,
    int height, float x, float y)
{
    if (context.currentHudScreenState() != GameplayHudScreenState::Gameplay)
    {
        return std::nullopt;
    }

    if (const std::optional<PetHud::Rect> button = touchPetButtonRect(context, width, height);
        button && PetHud::buttonContains(*button, true, x, y))
    {
        return GameplayHudPointerTarget{GameplayHudPointerTargetType::PetButton};
    }

    if (const std::optional<SoloPlacement> solo = soloPlacement(context, width, height))
    {
        const GameplayResolvedHudLayoutElement &frame = solo->frame;
        const float unitX = (x - frame.x) / frame.scale;
        const float unitY = (y - frame.y) / frame.scale;

        if (solo->row)
        {
            const std::array<PetHud::Rect, PetHud::OrderCount> row = PetHud::soloOrderRow(solo->pets.size(), solo->top);

            for (size_t order = 0; order < PetHud::OrderCount; ++order)
            {
                if (row[order].contains(unitX, unitY))
                {
                    return GameplayHudPointerTarget{GameplayHudPointerTargetType::PetOrder, order};
                }
            }
        }

        for (size_t index = 0; index < solo->pets.size(); ++index)
        {
            if (PetHud::soloPetFrame(index, solo->top, solo->left).whole.contains(unitX, unitY))
            {
                return GameplayHudPointerTarget{GameplayHudPointerTargetType::PetFrame, index};
            }
        }

        return std::nullopt;
    }

    if (const std::optional<PlacedCompartment> placed = placedCompartment(context, width, height))
    {
        const float unitX = (x - placed->x) / placed->scale;
        const float unitY = (y - placed->y) / placed->scale;

        if (touchHudLayout())
        {
            if (placed->layout.area.contains(unitX, unitY))
            {
                return GameplayHudPointerTarget{GameplayHudPointerTargetType::PetCompartment};
            }
        }
        else if (const std::optional<size_t> order = PetHud::orderAt(placed->layout, unitX, unitY))
        {
            return GameplayHudPointerTarget{GameplayHudPointerTargetType::PetOrder, *order};
        }
    }

    if (context.soloHud())
    {
        return std::nullopt;
    }

    for (const auto &[member, pets] : partyBadges(context))
    {
        const std::optional<GameplayResolvedHudLayoutElement> slot =
            context.resolveHudLayoutElement("ObsidianPc" + std::to_string(member + 1), width, height, 0, 0);

        if (!slot || slot->scale <= 0)
        {
            continue;
        }

        for (size_t index = 0; index < pets.size(); ++index)
        {
            const PetHud::Rect unit = PetHud::badge(index);

            if (PetHud::buttonContains(unit, true, (x - slot->x) / slot->scale, (y - slot->y) / slot->scale))
            {
                return GameplayHudPointerTarget{GameplayHudPointerTargetType::PetBadge, member * 8 + index};
            }
        }
    }

    return std::nullopt;
}

void GameplayPetHud::activate(GameplayScreenRuntime &context, const GameplayHudPointerTarget &target)
{
    switch (target.type)
    {
    case GameplayHudPointerTargetType::PetOrder:
        issueOrder(context, target.index);
        break;
    case GameplayHudPointerTargetType::PetButton:
        issueOrder(context, PetHud::AttackOrder);
        break;
    case GameplayHudPointerTargetType::PetCompartment:
        GameplayMenuRing::openPetOrders(context);
        break;
    case GameplayHudPointerTargetType::PetFrame:
        if (touchHudLayout())
        {
            GameplayMenuRing::openPetOrders(context);
        }
        break;
    default:
        break;
    }
}

bool GameplayPetHud::handleLongPress(GameplayScreenRuntime &context, const GameplayInputFrame &input, int width,
    int height)
{
    if (!touchHudLayout() || !input.rightMouseButton.pressed || GameplayMenuRing::isOpen(context))
    {
        return false;
    }

    const std::optional<GameplayHudPointerTarget> target =
        targetAt(context, width, height, input.pointerX, input.pointerY);

    if (!target || (target->type != GameplayHudPointerTargetType::PetButton
        && target->type != GameplayHudPointerTargetType::PetFrame
        && target->type != GameplayHudPointerTargetType::PetCompartment))
    {
        return false;
    }

    GameplayMenuRing::openPetOrders(context);
    return true;
}

std::string GameplayPetHud::hoverText(GameplayScreenRuntime &context, int width, int height, float x, float y)
{
    const std::optional<GameplayHudPointerTarget> target = targetAt(context, width, height, x, y);
    const Party *pParty = context.partyReadOnly();

    if (!target || pParty == nullptr)
    {
        return {};
    }

    if (target->type == GameplayHudPointerTargetType::PetOrder)
    {
        return orderTooltip(context, target->index);
    }

    if (target->type == GameplayHudPointerTargetType::PetCompartment)
    {
        return Engine::tr("Pet orders");
    }

    if (target->type == GameplayHudPointerTargetType::PetButton)
    {
        return orderTooltip(context, PetHud::AttackOrder);
    }

    std::vector<PetView> pets;
    size_t index = 0;

    if (target->type == GameplayHudPointerTargetType::PetBadge)
    {
        pets = memberPets(context, target->index / 8, true);
        index = target->index % 8;
    }
    else if (target->type == GameplayHudPointerTargetType::PetFrame)
    {
        pets = memberPets(context, pParty->activeMemberIndex(), true);
        index = target->index;
    }

    if (index >= pets.size())
    {
        return {};
    }

    const PetView &pet = pets[index];

    if (pet.dead)
    {
        return Engine::tr("{name}: dead, summon ready in {seconds} s", {{"name", pet.name},
            {"seconds", secondsText(pet.cooldownSeconds)}});
    }

    const std::string mode = orderName(modeOrder(*pParty), aggressiveStance(pParty));

    if (pet.timerSeconds > 0)
    {
        return Engine::tr("{name}: {hp} / {max} HP, {mode}, {seconds} s left", {{"name", pet.name},
            {"hp", pet.currentHp}, {"max", pet.maxHp}, {"mode", mode}, {"seconds", secondsText(pet.timerSeconds)}});
    }

    return Engine::tr("{name}: {hp} / {max} HP, {mode}", {{"name", pet.name}, {"hp", pet.currentHp},
        {"max", pet.maxHp}, {"mode", mode}});
}
}
