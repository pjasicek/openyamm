#pragma once

#include <cstdint>
#include <span>
#include <vector>

namespace OpenYAMM::NetSpike
{
// A connection as the transport names it. Valid from its Connected event to its Disconnected event.
using PeerId = uint32_t;

constexpr PeerId InvalidPeer = 0xFFFFFFFFu;

enum class Delivery : uint8_t
{
    // Arrives, in the order sent on its channel. For commands, results and state that must not be lost.
    Reliable,
    // May be lost; one that arrives after a newer one of its channel is dropped. For positions and snapshots.
    UnreliableNewest,
};

struct NetEvent
{
    enum class Type : uint8_t
    {
        Connected,
        Disconnected,
        Message,
    };

    Type type = Type::Message;
    PeerId peer = InvalidPeer;
    uint8_t channel = 0;
    std::vector<uint8_t> payload;
};

struct PeerStats
{
    uint32_t roundTripMs = 0;
    // The share of sent datagrams the transport counts as lost, in thousandths.
    uint32_t lossPermille = 0;
};

// What the game needs from a network library. The design names three implementations: one in process (single
// player tests and the two-player proof), one over UDP, and one that delays, drops and reorders for tests. The spike
// has the UDP one only.
class INetTransport
{
public:
    virtual ~INetTransport() = default;

    // Sends what is queued and receives what arrived, waiting up to `timeoutMs` when there is nothing to do.
    virtual void service(uint32_t timeoutMs) = 0;
    // The next event, oldest first. False when there is none.
    virtual bool pollEvent(NetEvent &event) = 0;
    virtual bool send(PeerId peer, uint8_t channel, Delivery delivery, std::span<const uint8_t> payload) = 0;
    virtual void disconnect(PeerId peer) = 0;
    virtual PeerStats peerStats(PeerId peer) const = 0;
};
}
