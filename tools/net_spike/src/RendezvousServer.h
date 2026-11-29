#pragma once

#include "NetAddress.h"
#include "RendezvousProtocol.h"

#include <cstddef>
#include <cstdint>
#include <random>
#include <span>
#include <vector>

namespace OpenYAMM::NetSpike
{
struct RendezvousServerConfig
{
    // 0 lets the system pick the ports (tests); otherwise the relay ports are port + 1 ... port + relayPortCount.
    uint16_t port = 27910;
    uint16_t relayPortCount = 16;
    uint32_t sessionTimeoutMs = 20000;
    uint32_t joinMemoryMs = 15000;
    uint32_t relayIdleTimeoutMs = 30000;
    // The most one relayed pair may send through in a second, both directions together. 0: no limit.
    uint32_t relayBytesPerSecond = 512 * 1024;
    // Test only: this share of relayed datagrams is thrown away.
    uint32_t relayDropPermille = 0;
    size_t maxSessions = 1024;
    bool verbose = false;
};

struct RendezvousServerStats
{
    size_t sessions = 0;
    size_t relaysInUse = 0;
    uint64_t relayedDatagrams = 0;
    uint64_t relayedBytes = 0;
    uint64_t droppedDatagrams = 0;
};

// The rendezvous and relay service. It keeps a list of hosted sessions, tells a joining game and the host each
// other's addresses, and where no direct path opens it forwards their datagrams through a relay port of its own.
// It never reads what it forwards and decides nothing about the game.
class RendezvousServer
{
public:
    RendezvousServer();
    ~RendezvousServer();

    RendezvousServer(const RendezvousServer &) = delete;
    RendezvousServer &operator=(const RendezvousServer &) = delete;

    bool start(const RendezvousServerConfig &config);
    void stop();

    // Waits up to `timeoutMs` for datagrams, handles what arrived and expires what is old.
    void service(uint32_t timeoutMs);

    uint16_t port() const;
    RendezvousServerStats stats() const;

private:
    struct Session
    {
        uint64_t sessionKey = 0;
        SessionCode code = {};
        SessionInfo info;
        NetAddress publicAddress;
        NetAddress localAddress;
        uint32_t lastSeenMs = 0;
    };

    struct RelaySlot
    {
        intptr_t socket = -1;
        uint16_t port = 0;
        bool inUse = false;
        uint64_t hostToken = 0;
        uint64_t clientToken = 0;
        NetAddress hostAddress;
        NetAddress clientAddress;
        uint32_t lastActivityMs = 0;
        uint32_t budgetWindowMs = 0;
        uint32_t budgetBytes = 0;
    };

    // One join request, remembered so that its repeats get the same answer and the same relay port.
    struct JoinRecord
    {
        NetAddress clientAddress;
        uint32_t nonce = 0;
        uint32_t introId = 0;
        int relaySlot = -1;
        uint32_t createdMs = 0;
    };

    void handleMainDatagram(const NetAddress &from, std::span<const uint8_t> datagram, uint32_t nowMs);
    void handleRelayDatagram(
        RelaySlot &slot,
        const NetAddress &from,
        std::span<const uint8_t> datagram,
        uint32_t nowMs);
    void handleHostRegister(const NetAddress &from, std::span<const uint8_t> datagram, uint32_t nowMs);
    void handleListRequest(const NetAddress &from, std::span<const uint8_t> datagram);
    void handleJoinRequest(const NetAddress &from, std::span<const uint8_t> datagram, uint32_t nowMs);
    void expire(uint32_t nowMs);
    Session *findSession(const SessionCode &code);
    int allocateRelaySlot(uint32_t nowMs);
    void releaseRelaySlot(RelaySlot &slot);
    void sendFrom(intptr_t socket, const NetAddress &to, std::span<const uint8_t> datagram);
    uint64_t randomNonZero();

    EnetLibrary m_enet;
    RendezvousServerConfig m_config;
    intptr_t m_socket = -1;
    uint16_t m_port = 0;
    std::vector<Session> m_sessions;
    std::vector<RelaySlot> m_relaySlots;
    std::vector<JoinRecord> m_joins;
    uint32_t m_nextIntroId = 1;
    std::mt19937_64 m_random;
    RendezvousServerStats m_stats;
};
}
