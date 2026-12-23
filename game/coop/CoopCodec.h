#pragma once

#include "engine/net/ByteStream.h"
#include "game/events/EventDialogContent.h"
#include "game/events/EventRuntime.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/GameplayWorldInteraction.h"
#include "game/gameplay/PlayerId.h"
#include "game/party/PartySpellSystem.h"
#include "game/gameplay/SharedPouch.h"
#include "game/rules/CoopRules.h"

#include <optional>
#include <span>
#include <vector>

namespace OpenYAMM::Game::CoopCodec
{
// How the values of a co-op session's messages are written and read, field by field (CoopProtocol.h). A reader that
// meets a value it cannot take (an index beyond a list's limit, a number that is no number) fails as a whole.

void writeBody(Engine::ByteWriter &writer, const GameplayPlayerBody &body);
GameplayPlayerBody readBody(Engine::ByteReader &reader);
bool finiteBody(const GameplayPlayerBody &body);

void writePose(Engine::ByteWriter &writer, const ReplicaActorPose &pose);
ReplicaActorPose readPose(Engine::ByteReader &reader);
bool finitePose(const ReplicaActorPose &pose);

// Sounds an event or the world asked for, with everything playing them needs (a save keeps less: its sounds are
// replayed by the map, not by another game).
void writeSounds(Engine::ByteWriter &writer, const std::vector<EventRuntimeState::PendingSound> &sounds);
bool readSounds(Engine::ByteReader &reader, std::vector<EventRuntimeState::PendingSound> &sounds);

// An MM9 conversation's page as a game holds it (Message::DialoguePage): who speaks, the reply, the party's sentence it
// answers and the rows with what choosing each does. The texts are the sending game's, in its language. A page read
// is active and of the MM9 presentation; more rows or lines than a page may carry, or a kind no game knows, fail it.
void writeDialoguePage(Engine::ByteWriter &writer, const EventDialogContent &page);
bool readDialoguePage(Engine::ByteReader &reader, EventDialogContent &page);

// The faces whose attributes changed, as a host tells its guests (Coop::MapSection::FaceAttributes): how many, then
// each face's index and attributes. A list that names more faces than its bytes hold fails; whether the map has each
// face is the map's to say (IGameplayWorldRuntime::applyReplicaFaceAttributes).
void writeFaceAttributes(Engine::ByteWriter &writer, std::span<const ReplicaFaceAttributes> faces);
bool readFaceAttributes(Engine::ByteReader &reader, std::vector<ReplicaFaceAttributes> &faces);

// What a guest's player does with the players' shared pouch (Coop::Command::SharedPouch).
void writeSharedPouchRequest(Engine::ByteWriter &writer, const SharedPouch::Request &request);
bool readSharedPouchRequest(Engine::ByteReader &reader, SharedPouch::Request &request);

// The session's rules and the skills lent to one player (Coop::Message::SessionRules). A flag, a skill or a mastery no
// game knows, or a skill named twice, fails the whole.
void writeSessionRules(Engine::ByteWriter &writer, const CoopRules &rules, std::span<const LentSkill> skills);
bool readSessionRules(Engine::ByteReader &reader, CoopRules &rules, std::vector<LentSkill> &skills);

// What a player pointed at in the world.
void writeWorldHit(Engine::ByteWriter &writer, const GameplayWorldHit &hit);
GameplayWorldHit readWorldHit(Engine::ByteReader &reader);

// A cast as the player's game asked for it. The party it names a member of travels as the player whose it is;
// the other players in reach are the host's to add.
void writeSpellCastRequest(
    Engine::ByteWriter &writer,
    const PartySpellCastRequest &request,
    std::optional<PlayerId> targetPlayer);
PartySpellCastRequest readSpellCastRequest(Engine::ByteReader &reader, std::optional<PlayerId> &targetPlayer);
}
