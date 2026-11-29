#include "RendezvousServer.h"

#include <enet/enet.h>

#include <algorithm>
#include <array>
#include <cstdio>

namespace OpenYAMM::NetSpike
{
namespace
{
constexpr intptr_t NoSocket = -1;

ENetSocket enetSocket(intptr_t socket)
{
    return ENetSocket(socket);
}

intptr_t openDatagramSocket(uint16_t port, uint16_t &boundPort)
{
    const ENetSocket socket = enet_socket_create(ENET_SOCKET_TYPE_DATAGRAM);

    if (socket == ENET_SOCKET_NULL)
    {
        return NoSocket;
    }

    ENetAddress address = {};
    address.host = ENET_HOST_ANY;
    address.port = port;

    if (enet_socket_bind(socket, &address) != 0 || enet_socket_set_option(socket, ENET_SOCKOPT_NONBLOCK, 1) != 0
        || enet_socket_get_address(socket, &address) != 0)
    {
        enet_socket_destroy(socket);
        return NoSocket;
    }

    boundPort = address.port;
    return intptr_t(socket);
}

// One datagram from the socket, without waiting. Length 0 when there is none.
size_t receiveFrom(intptr_t socket, NetAddress &from, std::array<uint8_t, 4096> &storage)
{
    ENetAddress address = {};
    ENetBuffer buffer = {};
    buffer.data = storage.data();
    buffer.dataLength = storage.size();
    const int length = enet_socket_receive(enetSocket(socket), &address, &buffer, 1);

    if (length <= 0)
    {
        return 0;
    }

    from.host = address.host;
    from.port = address.port;
    return size_t(length);
}
}

RendezvousServer::RendezvousServer()
    : m_random(std::random_device{}())
{
}

RendezvousServer::~RendezvousServer()
{
    stop();
}

bool RendezvousServer::start(const RendezvousServerConfig &config)
{
    stop();
    m_config = config;
    m_socket = openDatagramSocket(config.port, m_port);

    if (m_socket == NoSocket)
    {
        return false;
    }

    for (uint16_t index = 0; index < config.relayPortCount; ++index)
    {
        RelaySlot slot;
        const uint16_t wanted = config.port == 0 ? uint16_t(0) : uint16_t(config.port + 1 + index);
        slot.socket = openDatagramSocket(wanted, slot.port);

        if (slot.socket == NoSocket)
        {
            stop();
            return false;
        }

        m_relaySlots.push_back(slot);
    }

    return true;
}

void RendezvousServer::stop()
{
    if (m_socket != NoSocket)
    {
        enet_socket_destroy(enetSocket(m_socket));
        m_socket = NoSocket;
    }

    for (RelaySlot &slot : m_relaySlots)
    {
        enet_socket_destroy(enetSocket(slot.socket));
    }

    m_relaySlots.clear();
    m_sessions.clear();
    m_joins.clear();
    m_stats = {};
}

uint16_t RendezvousServer::port() const
{
    return m_port;
}

RendezvousServerStats RendezvousServer::stats() const
{
    RendezvousServerStats stats = m_stats;
    stats.sessions = m_sessions.size();
    stats.relaysInUse = size_t(std::count_if(
        m_relaySlots.begin(), m_relaySlots.end(), [](const RelaySlot &slot) { return slot.inUse; }));
    return stats;
}

void RendezvousServer::service(uint32_t timeoutMs)
{
    if (m_socket == NoSocket)
    {
        return;
    }

    ENetSocketSet readSet;
    ENET_SOCKETSET_EMPTY(readSet);
    ENET_SOCKETSET_ADD(readSet, enetSocket(m_socket));
    ENetSocket highest = enetSocket(m_socket);

    // Only relay ports in use are watched; a datagram to a free one waits unread until the port is given out, and
    // is then dropped as coming from neither side.
    for (const RelaySlot &slot : m_relaySlots)
    {
        if (slot.inUse)
        {
            ENET_SOCKETSET_ADD(readSet, enetSocket(slot.socket));
            highest = std::max(highest, enetSocket(slot.socket));
        }
    }

    if (enet_socketset_select(highest, &readSet, nullptr, timeoutMs) < 0)
    {
        return;
    }

    const uint32_t nowMs = nowMilliseconds();
    std::array<uint8_t, 4096> storage = {};
    NetAddress from;

    // A bounded number per call, so that one busy socket cannot starve the others.
    for (int count = 0; count < 256; ++count)
    {
        const size_t length = receiveFrom(m_socket, from, storage);

        if (length == 0)
        {
            break;
        }

        handleMainDatagram(from, std::span<const uint8_t>(storage.data(), length), nowMs);
    }

    for (RelaySlot &slot : m_relaySlots)
    {
        for (int count = 0; slot.inUse && count < 256; ++count)
        {
            const size_t length = receiveFrom(slot.socket, from, storage);

            if (length == 0)
            {
                break;
            }

            handleRelayDatagram(slot, from, std::span<const uint8_t>(storage.data(), length), nowMs);
        }
    }

    expire(nowMs);
}

void RendezvousServer::handleMainDatagram(const NetAddress &from, std::span<const uint8_t> datagram, uint32_t nowMs)
{
    const std::optional<RendezvousMessage> type = peekRendezvousMessage(datagram);

    if (!type)
    {
        return;
    }

    switch (*type)
    {
    case RendezvousMessage::HostRegister:
        handleHostRegister(from, datagram, nowMs);
        break;

    case RendezvousMessage::HostUnregister:
    {
        HostUnregisterMessage message;

        if (decode(datagram, message) && message.sessionKey != 0)
        {
            std::erase_if(m_sessions, [&](const Session &session) {
                return session.sessionKey == message.sessionKey && session.publicAddress == from;
            });
        }

        break;
    }

    case RendezvousMessage::ListRequest:
        handleListRequest(from, datagram);
        break;

    case RendezvousMessage::JoinRequest:
        handleJoinRequest(from, datagram, nowMs);
        break;

    default:
        break;
    }
}

void RendezvousServer::handleHostRegister(const NetAddress &from, std::span<const uint8_t> datagram, uint32_t nowMs)
{
    HostRegisterMessage message;

    if (!decode(datagram, message))
    {
        return;
    }

    Session *pSession = nullptr;

    if (message.sessionKey != 0)
    {
        // A heartbeat. The key is the host's secret, so nobody else can rename or move its session.
        for (Session &session : m_sessions)
        {
            if (session.sessionKey == message.sessionKey)
            {
                pSession = &session;
            }
        }

        if (pSession == nullptr)
        {
            return;
        }
    }
    else
    {
        // A first registration, or its repeat because the answer was lost: one session per sending address.
        for (Session &session : m_sessions)
        {
            if (session.publicAddress == from)
            {
                pSession = &session;
            }
        }

        if (pSession == nullptr)
        {
            if (m_sessions.size() >= m_config.maxSessions)
            {
                return;
            }

            Session session;
            session.sessionKey = randomNonZero();

            do
            {
                session.code = makeSessionCode(m_random());
            } while (findSession(session.code) != nullptr);

            m_sessions.push_back(session);
            pSession = &m_sessions.back();

            if (m_config.verbose)
            {
                std::printf("session %s opened by %s\n", toString(session.code).c_str(), toString(from).c_str());
            }
        }
    }

    pSession->info = message.info;
    pSession->publicAddress = from;
    pSession->localAddress = message.localAddress;
    pSession->lastSeenMs = nowMs;

    HostRegisteredMessage reply;
    reply.nonce = message.nonce;
    reply.sessionKey = pSession->sessionKey;
    reply.code = pSession->code;
    reply.publicAddress = from;
    sendFrom(m_socket, from, encode(reply));
}

void RendezvousServer::handleListRequest(const NetAddress &from, std::span<const uint8_t> datagram)
{
    ListRequestMessage message;

    if (datagram.size() < ListRequestLength || !decode(datagram, message))
    {
        return;
    }

    ListReplyMessage reply;
    reply.nonce = message.nonce;
    reply.offset = message.offset;
    size_t listed = 0;

    for (const Session &session : m_sessions)
    {
        if ((session.info.flags & SessionFlagListed) == 0)
        {
            continue;
        }

        if (listed >= message.offset && reply.entries.size() < MaxListEntriesPerReply)
        {
            reply.entries.push_back({session.code, session.info});
        }

        ++listed;
    }

    reply.total = uint16_t(std::min<size_t>(listed, 65535));
    sendFrom(m_socket, from, encode(reply));
}

void RendezvousServer::handleJoinRequest(const NetAddress &from, std::span<const uint8_t> datagram, uint32_t nowMs)
{
    JoinRequestMessage message;

    if (datagram.size() < JoinRequestLength || !decode(datagram, message))
    {
        return;
    }

    JoinReplyMessage reply;
    reply.nonce = message.nonce;
    reply.clientPublicAddress = from;
    const Session *pSession = findSession(message.code);

    if (pSession == nullptr)
    {
        reply.status = JoinStatus::NoSuchSession;
        sendFrom(m_socket, from, encode(reply));
        return;
    }

    JoinRecord *pRecord = nullptr;

    for (JoinRecord &record : m_joins)
    {
        if (record.clientAddress == from && record.nonce == message.nonce)
        {
            pRecord = &record;
        }
    }

    if (pRecord == nullptr)
    {
        JoinRecord record;
        record.clientAddress = from;
        record.nonce = message.nonce;
        record.introId = m_nextIntroId++;
        record.createdMs = nowMs;

        if (message.wantRelay)
        {
            record.relaySlot = allocateRelaySlot(nowMs);

            if (record.relaySlot < 0)
            {
                reply.status = JoinStatus::RelayUnavailable;
                sendFrom(m_socket, from, encode(reply));
                return;
            }
        }

        m_joins.push_back(record);
        pRecord = &m_joins.back();

        if (m_config.verbose)
        {
            std::printf("join %s by %s%s\n", toString(message.code).c_str(), toString(from).c_str(),
                message.wantRelay ? " through the relay" : "");
        }
    }

    PeerIntroMessage intro;
    intro.introId = pRecord->introId;
    intro.clientPublicAddress = from;
    intro.clientLocalAddress = message.localAddress;
    reply.hostPublicAddress = pSession->publicAddress;
    reply.hostLocalAddress = pSession->localAddress;

    // A relay slot given out earlier for this request may have run idle and been taken back since.
    if (pRecord->relaySlot >= 0 && m_relaySlots[size_t(pRecord->relaySlot)].inUse)
    {
        const RelaySlot &slot = m_relaySlots[size_t(pRecord->relaySlot)];
        reply.relayPort = slot.port;
        reply.relayToken = slot.clientToken;
        intro.relayPort = slot.port;
        intro.relayToken = slot.hostToken;
    }

    sendFrom(m_socket, from, encode(reply));
    sendFrom(m_socket, pSession->publicAddress, encode(intro));
}

void RendezvousServer::handleRelayDatagram(
    RelaySlot &slot,
    const NetAddress &from,
    std::span<const uint8_t> datagram,
    uint32_t nowMs)
{
    if (peekRendezvousMessage(datagram) == RendezvousMessage::RelayBind)
    {
        RelayBindMessage message;

        if (!decode(datagram, message))
        {
            return;
        }

        if (message.token == slot.hostToken)
        {
            slot.hostAddress = from;
        }
        else if (message.token == slot.clientToken)
        {
            slot.clientAddress = from;
        }
        else
        {
            return;
        }

        slot.lastActivityMs = nowMs;
        sendFrom(slot.socket, from, encode(message, RendezvousMessage::RelayBound));
        return;
    }

    const NetAddress *pTo = nullptr;

    if (from == slot.hostAddress)
    {
        pTo = &slot.clientAddress;
    }
    else if (from == slot.clientAddress)
    {
        pTo = &slot.hostAddress;
    }

    // From neither side, or the other side has not bound yet.
    if (pTo == nullptr || !pTo->valid())
    {
        ++m_stats.droppedDatagrams;
        return;
    }

    if (nowMs - slot.budgetWindowMs >= 1000)
    {
        slot.budgetWindowMs = nowMs;
        slot.budgetBytes = 0;
    }

    slot.budgetBytes += uint32_t(datagram.size());
    const bool overBudget = m_config.relayBytesPerSecond != 0 && slot.budgetBytes > m_config.relayBytesPerSecond;
    const bool testDrop = m_config.relayDropPermille != 0 && m_random() % 1000 < m_config.relayDropPermille;

    if (overBudget || testDrop)
    {
        ++m_stats.droppedDatagrams;
        return;
    }

    slot.lastActivityMs = nowMs;
    ++m_stats.relayedDatagrams;
    m_stats.relayedBytes += datagram.size();
    sendFrom(slot.socket, *pTo, datagram);
}

void RendezvousServer::expire(uint32_t nowMs)
{
    std::erase_if(m_sessions, [&](const Session &session) {
        const bool expired = nowMs - session.lastSeenMs > m_config.sessionTimeoutMs;

        if (expired && m_config.verbose)
        {
            std::printf("session %s timed out\n", toString(session.code).c_str());
        }

        return expired;
    });
    std::erase_if(m_joins, [&](const JoinRecord &record) { return nowMs - record.createdMs > m_config.joinMemoryMs; });

    for (RelaySlot &slot : m_relaySlots)
    {
        if (slot.inUse && nowMs - slot.lastActivityMs > m_config.relayIdleTimeoutMs)
        {
            releaseRelaySlot(slot);
        }
    }
}

RendezvousServer::Session *RendezvousServer::findSession(const SessionCode &code)
{
    for (Session &session : m_sessions)
    {
        if (session.code == code)
        {
            return &session;
        }
    }

    return nullptr;
}

int RendezvousServer::allocateRelaySlot(uint32_t nowMs)
{
    for (size_t index = 0; index < m_relaySlots.size(); ++index)
    {
        RelaySlot &slot = m_relaySlots[index];

        if (slot.inUse)
        {
            continue;
        }

        // Whatever reached the port while it was free is thrown away unread.
        std::array<uint8_t, 4096> storage = {};
        NetAddress from;

        while (receiveFrom(slot.socket, from, storage) != 0)
        {
        }

        slot.inUse = true;
        slot.hostToken = randomNonZero();
        slot.clientToken = randomNonZero();
        slot.hostAddress = {};
        slot.clientAddress = {};
        slot.lastActivityMs = nowMs;
        slot.budgetWindowMs = nowMs;
        slot.budgetBytes = 0;
        return int(index);
    }

    return -1;
}

void RendezvousServer::releaseRelaySlot(RelaySlot &slot)
{
    slot.inUse = false;
    slot.hostToken = 0;
    slot.clientToken = 0;
    slot.hostAddress = {};
    slot.clientAddress = {};
}

void RendezvousServer::sendFrom(intptr_t socket, const NetAddress &to, std::span<const uint8_t> datagram)
{
    ENetAddress address = {};
    address.host = to.host;
    address.port = to.port;
    ENetBuffer buffer = {};
    buffer.data = const_cast<uint8_t *>(datagram.data());
    buffer.dataLength = datagram.size();
    enet_socket_send(enetSocket(socket), &address, &buffer, 1);
}

uint64_t RendezvousServer::randomNonZero()
{
    uint64_t value = 0;

    while (value == 0)
    {
        value = m_random();
    }

    return value;
}
}
