#include "EnetTransport.h"

#include <enet/enet.h>

namespace OpenYAMM::NetSpike
{
namespace
{
// ENet's host has no place for a pointer of ours, and its intercept callback gets only the host. The callback runs
// inside enet_host_service alone, so the transport being serviced on this thread is noted for its duration.
thread_local EnetTransport *t_pServicing = nullptr;
}

EnetTransport::EnetTransport() = default;

EnetTransport::~EnetTransport()
{
    close();
}

bool EnetTransport::open(uint16_t port, size_t maxPeers)
{
    close();
    ENetAddress address = {};
    address.host = ENET_HOST_ANY;
    address.port = port;
    m_pHost = enet_host_create(&address, maxPeers, ChannelCount, 0, 0);

    if (m_pHost == nullptr)
    {
        return false;
    }

    m_pHost->intercept = &EnetTransport::intercept;
    return true;
}

void EnetTransport::close()
{
    if (m_pHost != nullptr)
    {
        enet_host_destroy(m_pHost);
        m_pHost = nullptr;
    }

    m_events.clear();
}

PeerId EnetTransport::connect(const NetAddress &address)
{
    if (m_pHost == nullptr)
    {
        return InvalidPeer;
    }

    ENetAddress enetAddress = {};
    enetAddress.host = address.host;
    enetAddress.port = address.port;
    const ENetPeer *pPeer = enet_host_connect(m_pHost, &enetAddress, ChannelCount, 0);
    return pPeer != nullptr ? PeerId(pPeer - m_pHost->peers) : InvalidPeer;
}

uint16_t EnetTransport::localPort() const
{
    ENetAddress address = {};

    if (m_pHost == nullptr || enet_socket_get_address(m_pHost->socket, &address) != 0)
    {
        return 0;
    }

    return address.port;
}

NetAddress EnetTransport::peerAddress(PeerId peer) const
{
    NetAddress address;

    if (m_pHost != nullptr && peer < m_pHost->peerCount)
    {
        address.host = m_pHost->peers[peer].address.host;
        address.port = m_pHost->peers[peer].address.port;
    }

    return address;
}

void EnetTransport::sendDatagram(const NetAddress &to, std::span<const uint8_t> datagram)
{
    if (m_pHost == nullptr)
    {
        return;
    }

    ENetAddress address = {};
    address.host = to.host;
    address.port = to.port;
    ENetBuffer buffer = {};
    buffer.data = const_cast<uint8_t *>(datagram.data());
    buffer.dataLength = datagram.size();
    enet_socket_send(m_pHost->socket, &address, &buffer, 1);
}

void EnetTransport::setDatagramHandler(DatagramHandler handler)
{
    m_datagramHandler = std::move(handler);
}

int EnetTransport::intercept(_ENetHost *pHost, _ENetEvent *)
{
    EnetTransport *pTransport = t_pServicing;

    if (pTransport == nullptr || pTransport->m_pHost != pHost || !pTransport->m_datagramHandler)
    {
        return 0;
    }

    NetAddress from;
    from.host = pHost->receivedAddress.host;
    from.port = pHost->receivedAddress.port;
    const std::span<const uint8_t> datagram(pHost->receivedData, pHost->receivedDataLength);
    return pTransport->m_datagramHandler(from, datagram) ? 1 : 0;
}

void EnetTransport::service(uint32_t timeoutMs)
{
    if (m_pHost == nullptr)
    {
        return;
    }

    t_pServicing = this;
    ENetEvent enetEvent = {};
    int result = enet_host_service(m_pHost, &enetEvent, timeoutMs);

    while (result > 0)
    {
        queueEvent(enetEvent);
        result = enet_host_service(m_pHost, &enetEvent, 0);
    }

    t_pServicing = nullptr;
}

void EnetTransport::queueEvent(const _ENetEvent &enetEvent)
{
    NetEvent event;
    event.peer = PeerId(enetEvent.peer - m_pHost->peers);

    switch (enetEvent.type)
    {
    case ENET_EVENT_TYPE_CONNECT:
        event.type = NetEvent::Type::Connected;
        break;

    case ENET_EVENT_TYPE_DISCONNECT:
        event.type = NetEvent::Type::Disconnected;
        break;

    case ENET_EVENT_TYPE_RECEIVE:
        event.type = NetEvent::Type::Message;
        event.channel = enetEvent.channelID;
        event.payload.assign(enetEvent.packet->data, enetEvent.packet->data + enetEvent.packet->dataLength);
        enet_packet_destroy(enetEvent.packet);
        break;

    default:
        return;
    }

    m_events.push_back(std::move(event));
}

bool EnetTransport::pollEvent(NetEvent &event)
{
    if (m_events.empty())
    {
        return false;
    }

    event = std::move(m_events.front());
    m_events.pop_front();
    return true;
}

bool EnetTransport::send(PeerId peer, uint8_t channel, Delivery delivery, std::span<const uint8_t> payload)
{
    if (m_pHost == nullptr || peer >= m_pHost->peerCount || channel >= ChannelCount)
    {
        return false;
    }

    // Without the reliable flag ENet sends unreliably and drops what arrives behind a newer packet of the channel.
    const enet_uint32 flags = delivery == Delivery::Reliable ? enet_uint32(ENET_PACKET_FLAG_RELIABLE) : 0u;
    ENetPacket *pPacket = enet_packet_create(payload.data(), payload.size(), flags);

    if (pPacket == nullptr)
    {
        return false;
    }

    if (enet_peer_send(&m_pHost->peers[peer], channel, pPacket) != 0)
    {
        enet_packet_destroy(pPacket);
        return false;
    }

    return true;
}

void EnetTransport::disconnect(PeerId peer)
{
    if (m_pHost != nullptr && peer < m_pHost->peerCount)
    {
        enet_peer_disconnect(&m_pHost->peers[peer], 0);
    }
}

PeerStats EnetTransport::peerStats(PeerId peer) const
{
    PeerStats stats;

    if (m_pHost != nullptr && peer < m_pHost->peerCount)
    {
        const ENetPeer &enetPeer = m_pHost->peers[peer];
        stats.roundTripMs = enetPeer.roundTripTime;
        stats.lossPermille = uint32_t(uint64_t(enetPeer.packetLoss) * 1000 / ENET_PEER_PACKET_LOSS_SCALE);
    }

    return stats;
}
}
