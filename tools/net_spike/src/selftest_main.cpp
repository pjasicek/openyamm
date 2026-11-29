// The spike's own check: a rendezvous server, a host and joining games in one process, over real UDP sockets on
// 127.0.0.1. It proves the protocol and the relay; it cannot prove anything about real routers.
#include "EnetTransport.h"
#include "RendezvousClient.h"
#include "RendezvousServer.h"

#include <cstdio>
#include <functional>
#include <memory>
#include <string>
#include <vector>

using namespace OpenYAMM::NetSpike;

namespace
{
int g_failures = 0;

void check(bool condition, const std::string &what)
{
    std::printf("  %s  %s\n", condition ? "ok  " : "FAIL", what.c_str());

    if (!condition)
    {
        ++g_failures;
    }
}

NetAddress loopback(uint16_t port)
{
    return *parseAddress("127.0.0.1:" + std::to_string(port));
}

// One game: its socket, its rendezvous side and what it received.
struct Game
{
    explicit Game(const NetAddress &server, bool echo)
        : rendezvous(
              [this](const NetAddress &to, std::span<const uint8_t> datagram) { transport.sendDatagram(to, datagram); },
              server)
        , echoes(echo)
    {
        transport.open(0, 8);
        transport.setDatagramHandler([this](const NetAddress &from, std::span<const uint8_t> datagram) {
            return rendezvous.handleDatagram(from, datagram, nowMilliseconds());
        });
    }

    NetAddress localAddress() const
    {
        return loopback(transport.localPort());
    }

    void step()
    {
        rendezvous.update(nowMilliseconds());
        transport.service(0);
        NetEvent event;

        while (transport.pollEvent(event))
        {
            if (event.type == NetEvent::Type::Connected)
            {
                connected.push_back(event.peer);
            }
            else if (event.type == NetEvent::Type::Message)
            {
                if (echoes)
                {
                    const Delivery delivery = event.channel == 0 ? Delivery::Reliable : Delivery::UnreliableNewest;
                    transport.send(event.peer, event.channel, delivery, event.payload);
                }

                messages.push_back(std::move(event));
            }
        }
    }

    EnetTransport transport;
    RendezvousClient rendezvous;
    bool echoes = false;
    std::vector<PeerId> connected;
    std::vector<NetEvent> messages;
};

// Steps the server and the games until `done` or the time runs out.
bool pump(RendezvousServer *pServer, const std::vector<Game *> &games, const std::function<bool()> &done, uint32_t ms)
{
    const uint32_t startedMs = nowMilliseconds();

    while (nowMilliseconds() - startedMs < ms)
    {
        if (pServer != nullptr)
        {
            pServer->service(0);
        }

        for (Game *pGame : games)
        {
            pGame->step();
        }

        if (done())
        {
            return true;
        }

        if (pServer != nullptr)
        {
            pServer->service(1);
        }
        else
        {
            games.front()->transport.service(1);
        }
    }

    return done();
}

std::vector<uint8_t> pattern(size_t size, uint8_t seed)
{
    std::vector<uint8_t> bytes(size);

    for (size_t index = 0; index < size; ++index)
    {
        bytes[index] = uint8_t(seed + index * 31 + (index >> 8));
    }

    return bytes;
}

// Sends a reliable message from the joining game and waits for the host's echo of it.
bool echoReliable(RendezvousServer *pServer, Game &host, Game &client, size_t size, uint8_t seed, uint32_t ms)
{
    const std::vector<uint8_t> sent = pattern(size, seed);
    client.messages.clear();
    client.transport.send(client.connected.front(), 0, Delivery::Reliable, sent);
    return pump(pServer, {&host, &client}, [&]() {
        return !client.messages.empty() && client.messages.front().payload == sent;
    }, ms);
}

bool startServer(RendezvousServer &server, RendezvousServerConfig config)
{
    config.port = 0;
    return server.start(config);
}

bool registerHost(RendezvousServer &server, Game &host, const std::string &name)
{
    SessionInfo info;
    info.name = name;
    info.world = "mm8";
    info.ruleset = "maw:solo";
    info.protocolBuild = 1;
    host.rendezvous.startHosting(info, host.localAddress());
    return pump(&server, {&host}, [&]() { return host.rendezvous.registered(); }, 2000);
}

// Joins by code and connects the transport along the path found. Returns the path, None on failure.
JoinPath joinAndConnect(RendezvousServer &server, Game &host, Game &client, bool relayOnly, uint32_t ms)
{
    const SessionCode code = *parseSessionCode(host.rendezvous.sessionCode());
    client.rendezvous.startJoin(code, client.localAddress(), relayOnly);
    const bool pathFound = pump(&server, {&host, &client}, [&]() {
        return client.rendezvous.joinState() == JoinState::Ready
            || client.rendezvous.joinState() == JoinState::Failed;
    }, ms);

    if (!pathFound || client.rendezvous.joinState() != JoinState::Ready)
    {
        return JoinPath::None;
    }

    client.transport.connect(client.rendezvous.joinAddress());
    const size_t hostPeersBefore = host.connected.size();
    const bool connected = pump(&server, {&host, &client}, [&]() {
        return !client.connected.empty() && host.connected.size() > hostPeersBefore;
    }, 5000);
    return connected ? client.rendezvous.joinPath() : JoinPath::None;
}

void testDirectConnection()
{
    std::printf("A typed address, no rendezvous server\n");
    const NetAddress nowhere = loopback(9);
    Game host(nowhere, true);
    Game client(nowhere, false);
    client.transport.connect(host.localAddress());
    const bool connected = pump(nullptr, {&host, &client}, [&]() {
        return !client.connected.empty() && !host.connected.empty();
    }, 3000);
    check(connected, "the two games connect");

    if (!connected)
    {
        return;
    }

    check(echoReliable(nullptr, host, client, 100000, 7, 5000), "a reliable message of 100 kB comes back whole");
    client.messages.clear();

    for (uint32_t index = 0; index < 100; ++index)
    {
        const std::vector<uint8_t> small = pattern(64, uint8_t(index));
        client.transport.send(client.connected.front(), 1, Delivery::UnreliableNewest, small);
        pump(nullptr, {&host, &client}, []() { return false; }, 2);
    }

    pump(nullptr, {&host, &client}, [&]() { return client.messages.size() >= 100; }, 500);
    check(client.messages.size() >= 90, "unreliable messages come back (" + std::to_string(client.messages.size())
        + " of 100 on loopback)");
}

void testListAndDirectJoin()
{
    std::printf("Session list, join by code, direct path\n");
    RendezvousServer server;
    check(startServer(server, {}), "the server starts");
    Game host(loopback(server.port()), true);
    Game client(loopback(server.port()), false);
    check(registerHost(server, host, "Petr's world"), "the host registers and gets a code");
    client.rendezvous.requestList();
    pump(&server, {&host, &client}, [&]() { return client.rendezvous.sessionList().has_value(); }, 2000);
    const bool listed = client.rendezvous.sessionList() && client.rendezvous.sessionList()->size() == 1
        && client.rendezvous.sessionList()->front().info.name == "Petr's world"
        && toString(client.rendezvous.sessionList()->front().code) == host.rendezvous.sessionCode();
    check(listed, "the session list shows it with its name and code");
    check(joinAndConnect(server, host, client, false, 6000) == JoinPath::Direct, "the join finds the direct path");
    check(echoReliable(&server, host, client, 2000, 3, 3000), "a message comes back");
    check(server.stats().relayedDatagrams == 0, "nothing went through the relay");
    check(!host.rendezvous.isRelayAddress(host.transport.peerAddress(host.connected.front())),
        "the host sees a direct peer");
}

void testRelayJoin()
{
    std::printf("Join through the relay\n");
    RendezvousServer server;
    startServer(server, {});
    Game host(loopback(server.port()), true);
    Game client(loopback(server.port()), false);
    registerHost(server, host, "relay world");
    check(joinAndConnect(server, host, client, true, 6000) == JoinPath::Relay, "the join gets a relay port");
    check(echoReliable(&server, host, client, 100000, 11, 8000), "a reliable message of 100 kB comes back whole");
    check(server.stats().relayedBytes > 200000, "the relay forwarded it both ways");
    check(host.rendezvous.isRelayAddress(host.transport.peerAddress(host.connected.front())),
        "the host sees a relayed peer");
}

void testFallbackToRelay()
{
    std::printf("No direct path: the join falls back to the relay by itself\n");
    RendezvousServer server;
    startServer(server, {});
    Game host(loopback(server.port()), true);
    Game client(loopback(server.port()), false);
    registerHost(server, host, "closed router");
    host.rendezvous.setAnswerPunches(false);
    check(joinAndConnect(server, host, client, false, 12000) == JoinPath::Relay, "the path found is the relay");
    check(echoReliable(&server, host, client, 2000, 5, 3000), "a message comes back");
}

void testTwoRelayedClients()
{
    std::printf("Two games through the relay to one host\n");
    RendezvousServer server;
    startServer(server, {});
    Game host(loopback(server.port()), true);
    Game first(loopback(server.port()), false);
    Game second(loopback(server.port()), false);
    registerHost(server, host, "three players");
    const bool bothJoined = joinAndConnect(server, host, first, true, 6000) == JoinPath::Relay
        && joinAndConnect(server, host, second, true, 6000) == JoinPath::Relay;
    check(bothJoined, "both get a relay port and connect");

    if (!bothJoined)
    {
        return;
    }

    const std::vector<uint8_t> forFirst = pattern(3000, 1);
    const std::vector<uint8_t> forSecond = pattern(3000, 2);
    first.transport.send(first.connected.front(), 0, Delivery::Reliable, forFirst);
    second.transport.send(second.connected.front(), 0, Delivery::Reliable, forSecond);
    pump(&server, {&host, &first, &second}, [&]() { return !first.messages.empty() && !second.messages.empty(); },
        4000);
    const bool separate = !first.messages.empty() && first.messages.front().payload == forFirst
        && !second.messages.empty() && second.messages.front().payload == forSecond;
    check(separate, "each gets its own echo and not the other's");
    check(server.stats().relaysInUse == 2, "two relay ports are in use");
}

void testLossyRelay()
{
    std::printf("A relay that loses a fifth of the datagrams\n");
    RendezvousServer server;
    RendezvousServerConfig config;
    config.relayDropPermille = 200;
    startServer(server, config);
    Game host(loopback(server.port()), true);
    Game client(loopback(server.port()), false);
    registerHost(server, host, "bad line");
    check(joinAndConnect(server, host, client, true, 10000) == JoinPath::Relay, "the join still connects");

    if (client.connected.empty())
    {
        return;
    }

    check(echoReliable(&server, host, client, 50000, 9, 30000), "a reliable message of 50 kB still comes back whole");
    const RendezvousServerStats stats = server.stats();
    std::printf("        relayed %llu datagrams, dropped %llu, round trip %u ms as the transport measures it\n",
        static_cast<unsigned long long>(stats.relayedDatagrams),
        static_cast<unsigned long long>(stats.droppedDatagrams),
        client.transport.peerStats(client.connected.front()).roundTripMs);
    check(stats.droppedDatagrams > 0, "datagrams were dropped on the way");
}

void testRefusals()
{
    std::printf("Refusals\n");
    RendezvousServer server;
    RendezvousServerConfig config;
    config.relayPortCount = 1;
    startServer(server, config);
    Game host(loopback(server.port()), true);
    Game first(loopback(server.port()), false);
    Game second(loopback(server.port()), false);
    registerHost(server, host, "small server");

    first.rendezvous.startJoin(*parseSessionCode("ZZZZZZ"), first.localAddress(), false);
    pump(&server, {&host, &first}, [&]() { return first.rendezvous.joinState() == JoinState::Failed; }, 3000);
    check(first.rendezvous.joinFailure() == JoinFailure::NoSuchSession, "an unknown code is refused");

    check(joinAndConnect(server, host, first, true, 6000) == JoinPath::Relay, "the one relay port is given out");
    second.rendezvous.startJoin(*parseSessionCode(host.rendezvous.sessionCode()), second.localAddress(), true);
    pump(&server, {&host, &first, &second}, [&]() { return second.rendezvous.joinState() == JoinState::Failed; },
        3000);
    check(second.rendezvous.joinFailure() == JoinFailure::RelayUnavailable,
        "a second relayed join is told the relay is full");
}

void testExpiry()
{
    std::printf("Expiry\n");
    RendezvousServer server;
    RendezvousServerConfig config;
    config.sessionTimeoutMs = 600;
    startServer(server, config);
    Game host(loopback(server.port()), true);
    check(registerHost(server, host, "short lived") && server.stats().sessions == 1, "the session is listed");

    // The host goes silent without a goodbye; only the server is stepped from here.
    const uint32_t startedMs = nowMilliseconds();

    while (nowMilliseconds() - startedMs < 1200)
    {
        server.service(20);
    }

    check(server.stats().sessions == 0, "a session whose host fell silent leaves the list");
}
}

int main()
{
    testDirectConnection();
    testListAndDirectJoin();
    testRelayJoin();
    testFallbackToRelay();
    testTwoRelayedClients();
    testLossyRelay();
    testRefusals();
    testExpiry();
    std::printf("%s\n", g_failures == 0 ? "ALL OK" : "FAILED");
    return g_failures == 0 ? 0 : 1;
}
