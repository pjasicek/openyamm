#pragma once

#include "ByteStream.h"

#include <array>
#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <vector>

// The rendezvous protocol, version 1: datagrams between a game and the rendezvous server, and between two games
// while they open a path to each other. Every datagram starts with the four bytes "OYRV", a version byte and a type
// byte, so that it is told apart from the transport's own datagrams on the same socket.
namespace OpenYAMM::NetSpike
{
constexpr uint8_t RendezvousVersion = 1;
constexpr size_t SessionCodeLength = 6;
constexpr size_t MaxSessionNameLength = 48;
constexpr size_t MaxSessionTagLength = 24;
constexpr size_t MaxListEntriesPerReply = 10;
// A request is padded to at least the size of everything the server sends because of it, and the server ignores a
// shorter one. A request with a forged sender address then cannot make the server send more than it was sent.
constexpr size_t ListRequestLength = 1200;
constexpr size_t JoinRequestLength = 96;

using SessionCode = std::array<char, SessionCodeLength>;

enum class RendezvousMessage : uint8_t
{
    HostRegister = 1,
    HostRegistered = 2,
    HostUnregister = 3,
    ListRequest = 4,
    ListReply = 5,
    JoinRequest = 6,
    JoinReply = 7,
    PeerIntro = 8,
    Punch = 9,
    RelayBind = 10,
    RelayBound = 11,
};

enum SessionFlags : uint8_t
{
    SessionFlagPassword = 1 << 0,
    SessionFlagListed = 1 << 1,
};

// What a session list shows.
struct SessionInfo
{
    std::string name;
    std::string world;
    std::string ruleset;
    uint32_t protocolBuild = 0;
    uint8_t players = 1;
    uint8_t maxPlayers = 4;
    uint8_t flags = SessionFlagListed;
};

// Host to server, repeated as the heartbeat. `sessionKey` is 0 the first time and the server's answer afterwards.
struct HostRegisterMessage
{
    uint32_t nonce = 0;
    uint64_t sessionKey = 0;
    NetAddress localAddress;
    SessionInfo info;
};

struct HostRegisteredMessage
{
    uint32_t nonce = 0;
    uint64_t sessionKey = 0;
    SessionCode code = {};
    NetAddress publicAddress;
};

struct HostUnregisterMessage
{
    uint64_t sessionKey = 0;
};

struct ListRequestMessage
{
    uint32_t nonce = 0;
    uint16_t offset = 0;
};

struct SessionListEntry
{
    SessionCode code = {};
    SessionInfo info;
};

struct ListReplyMessage
{
    uint32_t nonce = 0;
    uint16_t total = 0;
    uint16_t offset = 0;
    std::vector<SessionListEntry> entries;
};

struct JoinRequestMessage
{
    uint32_t nonce = 0;
    SessionCode code = {};
    NetAddress localAddress;
    bool wantRelay = false;
};

enum class JoinStatus : uint8_t
{
    Ok = 0,
    NoSuchSession = 1,
    RelayUnavailable = 2,
};

// Server to the joining game. The relay, when asked for, is the server's own address with `relayPort`.
struct JoinReplyMessage
{
    uint32_t nonce = 0;
    JoinStatus status = JoinStatus::Ok;
    NetAddress hostPublicAddress;
    NetAddress hostLocalAddress;
    NetAddress clientPublicAddress;
    uint16_t relayPort = 0;
    uint64_t relayToken = 0;
};

// Server to the host: a game wants to join. The host opens its router towards the two addresses and, when a relay
// port is named, binds to it.
struct PeerIntroMessage
{
    uint32_t introId = 0;
    NetAddress clientPublicAddress;
    NetAddress clientLocalAddress;
    uint16_t relayPort = 0;
    uint64_t relayToken = 0;
};

// Game to game. Both sides send it to open their routers; the answer has `isAck` set.
struct PunchMessage
{
    uint32_t id = 0;
    bool isAck = false;
};

// Game to a relay port and back. The token says which side of the pair the sender is.
struct RelayBindMessage
{
    uint64_t token = 0;
};

std::string toString(const SessionCode &code);
// A code from the letters and digits that are not mistaken for each other, taken from a random number.
SessionCode makeSessionCode(uint64_t random);
std::optional<SessionCode> parseSessionCode(const std::string &text);

// The type of a rendezvous datagram; none for anything else (a transport datagram).
std::optional<RendezvousMessage> peekRendezvousMessage(std::span<const uint8_t> datagram);

std::vector<uint8_t> encode(const HostRegisterMessage &message);
std::vector<uint8_t> encode(const HostRegisteredMessage &message);
std::vector<uint8_t> encode(const HostUnregisterMessage &message);
std::vector<uint8_t> encode(const ListRequestMessage &message);
std::vector<uint8_t> encode(const ListReplyMessage &message);
std::vector<uint8_t> encode(const JoinRequestMessage &message);
std::vector<uint8_t> encode(const JoinReplyMessage &message);
std::vector<uint8_t> encode(const PeerIntroMessage &message);
std::vector<uint8_t> encode(const PunchMessage &message);
std::vector<uint8_t> encode(const RelayBindMessage &message, RendezvousMessage type);

// Each returns false for a datagram that is cut short or carries a field out of range.
bool decode(std::span<const uint8_t> datagram, HostRegisterMessage &message);
bool decode(std::span<const uint8_t> datagram, HostRegisteredMessage &message);
bool decode(std::span<const uint8_t> datagram, HostUnregisterMessage &message);
bool decode(std::span<const uint8_t> datagram, ListRequestMessage &message);
bool decode(std::span<const uint8_t> datagram, ListReplyMessage &message);
bool decode(std::span<const uint8_t> datagram, JoinRequestMessage &message);
bool decode(std::span<const uint8_t> datagram, JoinReplyMessage &message);
bool decode(std::span<const uint8_t> datagram, PeerIntroMessage &message);
bool decode(std::span<const uint8_t> datagram, PunchMessage &message);
bool decode(std::span<const uint8_t> datagram, RelayBindMessage &message);
}
