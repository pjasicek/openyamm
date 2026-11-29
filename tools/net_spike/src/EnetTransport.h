#pragma once

#include "INetTransport.h"
#include "NetAddress.h"

#include <cstddef>
#include <deque>
#include <functional>

struct _ENetHost;
struct _ENetEvent;

namespace OpenYAMM::NetSpike
{
// The transport over ENet: one UDP socket for a game, whether it hosts or joins. The same socket carries the
// rendezvous datagrams, which is what lets a path opened through a router be used by the connection afterwards.
class EnetTransport : public INetTransport
{
public:
    static constexpr size_t ChannelCount = 4;

    // A datagram that is not the transport's own. Returns true when it was taken.
    using DatagramHandler = std::function<bool(const NetAddress &from, std::span<const uint8_t> datagram)>;

    EnetTransport();
    ~EnetTransport() override;

    EnetTransport(const EnetTransport &) = delete;
    EnetTransport &operator=(const EnetTransport &) = delete;

    // Binds the socket. Port 0 lets the system pick one.
    bool open(uint16_t port, size_t maxPeers);
    void close();

    // Starts a connection; its Connected or Disconnected event follows.
    PeerId connect(const NetAddress &address);
    uint16_t localPort() const;
    NetAddress peerAddress(PeerId peer) const;

    void sendDatagram(const NetAddress &to, std::span<const uint8_t> datagram);
    void setDatagramHandler(DatagramHandler handler);

    void service(uint32_t timeoutMs) override;
    bool pollEvent(NetEvent &event) override;
    bool send(PeerId peer, uint8_t channel, Delivery delivery, std::span<const uint8_t> payload) override;
    void disconnect(PeerId peer) override;
    PeerStats peerStats(PeerId peer) const override;

private:
    static int intercept(_ENetHost *pHost, _ENetEvent *pEvent);
    void queueEvent(const _ENetEvent &enetEvent);

    EnetLibrary m_enet;
    _ENetHost *m_pHost = nullptr;
    DatagramHandler m_datagramHandler;
    std::deque<NetEvent> m_events;
};
}
