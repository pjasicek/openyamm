#pragma once

#include "game/maps/ActorModelBindingCheck.h"

#include <yaml-cpp/yaml.h>

#include <array>
#include <atomic>
#include <cstddef>
#include <cstdint>
#include <memory>
#include <mutex>
#include <optional>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace OpenYAMM::Engine
{
class AssetFileSystem;
}

namespace OpenYAMM::Game
{
class MonsterTable;
class SpriteFrameTable;
struct ActorAttackTiming;
struct ActorClipChoices;

// What the binding rules ask of the monster a descriptor names (its monster_data.txt picture).
ActorModelMonster actorModelMonster(const MonsterTable &monsters, const std::string &descriptor);

// Actor model bindings (worlds/<world>/models/actors.yml, and a layer's engine/layers/<id>/actors.yml, bound as a
// world's that is never the active one, and a content mod's actor_models file, ModBindings): the monster descriptors
// drawn as 3D models. Descriptors are
// global, so every mounted world contributes its bindings to all worlds (an MM9 map spawning an MM6 monster shows the
// MM6 model). A world binds a descriptor once; the active world's binding replaces another world's, and two other
// worlds binding one descriptor is an error. Loading only indexes the entries: WorldFxSystem builds a binding (loads
// its model) when a map first needs it, and the map loader skips the sprites of every bound monster.
class ActorModelManifest
{
public:
    struct Entry
    {
        YAML::Node node;
        std::string manifestPath;
        // The manifest's `attack_timing: clip`, or the entry's own `attack_timing` (which wins): its model's clips are
        // its monster's attack timing (an attack lasts its clip and applies at the clip's impact key), not the row's
        // sprites (boundClips).
        bool clipsTimeAttacks = false;
        // The manifest's `fidget_variants: true`: a fidget picks among the binding's `fidget` clip and its script clips
        // fidget<n> and search<n>, as MM9 picks among a model's Fidget* and Search* clips (fidgetClips).
        bool fidgetVariants = false;
        // The manifest's `gait: intent` (default `speed`): its models walk while their AI walks and run while it runs,
        // as MM9's do, unless that clip would play outside its rate window (actorModelIntendedGait); otherwise the
        // clip that suits the speed plays (actorModelGait).
        bool gaitFollowsIntent = false;
        // This descriptor's entry in actor_sounds.yml beside its actors.yml (null without): the timed sounds of its
        // model's clips (WorldFxSystem's ActorClipSounds).
        YAML::Node sounds;
    };

    // Attack roles of a bound model, in the order of BoundClips' arrays.
    enum class AttackRole : uint8_t
    {
        Melee,
        Ranged,
        Cast,
    };

    // The clips of a bound monster's model that time its gameplay (its attacks, its fidgets): read from the binding
    // and the model file's clip lengths (Engine::readGltfModelSummary), never from a loaded or posed model, so the
    // game runs the same with models drawn or not (headless).
    struct BoundClips
    {
        // Per AttackRole: the clip's length (0 unknown) and its impact key (actors.yml animation.events.<role>.impact,
        // the cast's falling back to the ranged attack's when both play one clip; negative: none).
        std::array<float, 3> clipSeconds = {};
        std::array<float, 3> impactSeconds = {-1.0f, -1.0f, -1.0f};
        bool clipsTimeAttacks = false;
        // Entry::fidgetVariants: the fidgets in order, the binding's `fidget` first (an empty role: the Bored clip),
        // then its script clip roles, and their clips' lengths. Empty without fidget variants.
        std::vector<std::string> fidgetRoles;
        std::vector<float> fidgetSeconds;
        // MM9's Conv clips (a townsperson's chat): its script clip role `conv` alone when it has one, else its
        // conv<n> roles, and their lengths. Read with the clips above (empty when neither is read).
        std::vector<std::string> convRoles;
        std::vector<float> convSeconds;
        // The model's bind pose (Engine::readGltfModelSummary's bindPoseHeightRange times the binding's `scale`; its
        // scale_reference and the actor's own scale apply later, actorTargetHeight): its lowest and highest point above
        // its origin, equal when unknown, and its `z_offset`, the origin's height above the actor's feet.
        float bodyBottom = 0.0f;
        float bodyTop = 0.0f;
        float zOffset = 0.0f;
        // The binding's scale_reference (empty without).
        std::string scaleReference;
    };

    // A content mod's bindings (mod.yml `bindings`, ContentModManifest.h): its actors.yml (kind actor_models) and its
    // actor_sounds.yml (actor_sounds), read after the game's files. It binds only the descriptors it adds, never one
    // that another file binds; its `model` paths (the entry's and its attachments') name its own files under assets/
    // or a file of the game (resolveContentModAssetPath), and it gives its scale itself (no scale_reference, which
    // sizes by the game's sprites).
    struct ModBindings
    {
        std::string modId;
        // The files' virtual paths (AssetFileSystem::privateModPath); empty when the mod has no such file.
        std::string modelsPath;
        std::string soundsPath;
        // The internal names of the monster_descriptors rows the mod adds.
        std::vector<std::string> descriptors;
    };

    // The files of one binding as a content mod's preflight checks them (before any map's load, which quits on a
    // broken binding: WorldFxSystem::buildActorModelBinding stays the whole build): its model and each attachment's
    // load with their textures, its skins are variants of them, and each clip it names (clips, script_clips,
    // animation run, cast and sprint) is a clip of its model, and its roles and events have the clips its monster
    // needs (actorModelRoleProblem).
    bool checkBindingFiles(const std::string &descriptor, const MonsterTable &monsters, std::string &error) const;
    // Reads the existing manifests among paths, then activePath (empty for none), whose bindings replace theirs, then
    // each mod's files (whose every file must exist).
    bool load(const Engine::AssetFileSystem &assets, const std::vector<std::string> &paths,
        const std::string &activePath, const MonsterTable &monsters, std::string &error,
        const std::vector<ModBindings> &mods = {});
    // Keyed by the monster table's internal name.
    const Entry *find(const std::string &descriptor) const;
    bool binds(const std::string &descriptor) const
    {
        return m_entries.contains(descriptor);
    }
    // The same by monster id (MonsterTable::findById), for per-frame checks.
    bool bindsMonster(int16_t monsterId) const
    {
        return monsterId >= 0 && size_t(monsterId) < m_boundMonsterIds.size() && m_boundMonsterIds[size_t(monsterId)];
    }
    // Whether the player's choice shows a bound monster as its original sprite (OriginalSprites.h) instead of its
    // model. Only the drawing follows it: the binding still times the attacks and gives the aim heights, so the game
    // plays the same in both looks, also between the players of a co-op game. It may change while a map is shown.
    bool drawsOriginalSprite(int16_t monsterId) const
    {
        return m_showOriginalSprites && monsterId >= 0 && size_t(monsterId) < m_originalSpriteMonsterIds.size()
            && m_originalSpriteMonsterIds[size_t(monsterId)];
    }
    bool drawsOriginalSprite(const std::string &descriptor) const
    {
        return m_showOriginalSprites && m_originalSpriteMonsters.contains(descriptor);
    }
    void showOriginalSprites(bool shown) const
    {
        m_showOriginalSprites = shown;
    }
    const std::unordered_map<std::string, Entry> &entries() const
    {
        return m_entries;
    }
    // The timing clips of a bound monster (by monster id), read once on first use; nullptr for an unbound monster.
    const BoundClips *boundClips(int16_t monsterId) const;
    // What a bound monster's scale_reference multiplies its scale by, as WorldFxSystem applies it: its standing
    // sprite's scale over the reference's, from the map's sprite frames (which hold both for every bound monster
    // the map can show). Kept once found; 1 without a reference, 0 while the frames lack either sprite.
    float scaleReferenceRatio(int16_t monsterId, const MonsterTable &monsters,
        const SpriteFrameTable *pSpriteFrames) const;

private:
    BoundClips readBoundClips(const Entry &entry) const;

    std::unordered_map<std::string, Entry> m_entries;
    std::vector<bool> m_boundMonsterIds;
    // The bound monsters the original sprites can draw; empty without that content.
    std::unordered_set<std::string> m_originalSpriteMonsters;
    std::vector<bool> m_originalSpriteMonsterIds;
    mutable std::atomic<bool> m_showOriginalSprites = false;
    // By monster id: its entry (null when unbound) and its attack clips, read on first use.
    std::vector<const Entry *> m_entryByMonsterId;
    const Engine::AssetFileSystem *m_pAssets = nullptr;
    mutable std::unique_ptr<std::once_flag[]> m_boundClipsRead;
    mutable std::vector<BoundClips> m_boundClips;
    // By monster id: scaleReferenceRatio once found (negative before; two threads may both find it).
    mutable std::unique_ptr<std::atomic<float>[]> m_scaleReferenceRatios;
    // YAML nodes are not safe to read from two threads at once (anchors share them): one read at a time.
    mutable std::mutex m_boundClipsReadMutex;
};

// The height above a monster's feet where the party aims at it: GameMechanics::actorTargetHeight of its height, or of
// its 3D model's bind pose when that is lower (a model shorter than its collision height, such as MM8's Bone Dragon).
// The model is scaled as WorldFxSystem draws it: bodyHeight over the descriptor's height (or drawScale when set) and
// visualScale (a shrink). It counts only while models are on (MonsterTable::actorModels), as the sprite is drawn
// otherwise; pSpriteFrames resolves a binding's scale_reference (the map's actor sprite frames).
float actorTargetHeight(const MonsterTable &monsters, const SpriteFrameTable *pSpriteFrames, int16_t monsterId,
    uint16_t height, uint16_t bodyHeight, float drawScale, float visualScale);
// The height above a monster's feet where it launches a missile or spell from its body (no release socket): factor
// of its height, or of its 3D model's top when that is lower (GameMechanics::actorLaunchHeight), the model measured
// as actorTargetHeight measures it and only while models are on.
float actorLaunchHeight(const MonsterTable &monsters, const SpriteFrameTable *pSpriteFrames, int16_t monsterId,
    uint16_t height, uint16_t bodyHeight, float drawScale, float visualScale, float factor);

// One attack role of a monster: the timing of its sprite (the native action's length and its contact frame, 0 without
// one) unless its 3D model's clip times it (resolveActorAttackTiming; pModels null: models off).
// Whether an actors.yml entry's clips time its attacks: its own `attack_timing` (Kore: a model whose clip times its
// attack while its row borrows another monster's sprites, the Hatch Warden's Charge), else the file's (`fileTiming`,
// sprite or clip). Empty for a value that is neither.
std::optional<bool> actorEntryClipsTimeAttacks(const YAML::Node &entry, const std::string &fileTiming);

ActorAttackTiming actorAttackTiming(const ActorModelManifest *pModels, int16_t monsterId,
    ActorModelManifest::AttackRole role, float spriteSeconds, float spriteImpactSeconds);

// The fidget clips a monster picks from (ActorRuntimeFacts::fidgetClips): its model's variants, or none (pModels null,
// an unbound monster or a manifest without fidget variants: its one sprite or model fidget).
ActorClipChoices actorFidgetClips(const ActorModelManifest *pModels, int16_t monsterId);

// The role of a fidget variant (ActorMm9State::fidgetVariant) for the presentation: a script clip role, or empty for
// the binding's own fidget (the Bored clip) and for anything it does not know.
std::string actorFidgetRole(const ActorModelManifest *pModels, int16_t monsterId, int8_t variant);

// The Conv clips a monster's chats pick from (ActorRuntimeFacts::convClips), and the role of one
// (ActorMm9State::chatClip; empty for anything it does not know).
ActorClipChoices actorConvClips(const ActorModelManifest *pModels, int16_t monsterId);
std::string actorConvRole(const ActorModelManifest *pModels, int16_t monsterId, int8_t variant);
}
