// One game's side of the spike as a program, for runs with separate processes and machines.
//   oy_net_probe host --server HOST:PORT [--name TEXT] [--port N] [--seconds N] [--no-punch-answer]
//   oy_net_probe list --server HOST:PORT
//   oy_net_probe join --server HOST:PORT --code CODE [--relay] [--bytes N]
//   oy_net_probe connect --address HOST:PORT [--bytes N]
// A host echoes what it receives. A joining game sends one reliable message, waits for its echo and prints
// "RESULT ok ..." or "RESULT fail ...".
#include "EnetTransport.h"
#include "RendezvousClient.h"

#include <cstdio>
#include <cstdlib>
#include <memory>
#include <string>
#include <vector>

using namespace OpenYAMM::NetSpike;

namespace
{
struct Options
{
    std::string mode;
    std::string server;
    std::string address;
    std::string code;
    std::string name = "probe";
    uint16_t port = 0;
    uint32_t seconds = 30;
    size_t bytes = 20000;
    bool relayOnly = false;
    bool answerPunches = true;
};

bool parseOptions(int argc, char **argv, Options &options)
{
    if (argc < 2)
    {
        return false;
    }

    options.mode = argv[1];

    for (int index = 2; index < argc; ++index)
    {
        const std::string argument = argv[index];
        const bool hasValue = index + 1 < argc;

        if (argument == "--server" && hasValue)
        {
            options.server = argv[++index];
        }
        else if (argument == "--address" && hasValue)
        {
            options.address = argv[++index];
        }
        else if (argument == "--code" && hasValue)
        {
            options.code = argv[++index];
        }
        else if (argument == "--name" && hasValue)
        {
            options.name = argv[++index];
        }
        else if (argument == "--port" && hasValue)
        {
            options.port = uint16_t(std::atoi(argv[++index]));
        }
        else if (argument == "--seconds" && hasValue)
        {
            options.seconds = uint32_t(std::atoi(argv[++index]));
        }
        else if (argument == "--bytes" && hasValue)
        {
            options.bytes = size_t(std::atoll(argv[++index]));
        }
        else if (argument == "--relay")
        {
            options.relayOnly = true;
        }
        else if (argument == "--no-punch-answer")
        {
            options.answerPunches = false;
        }
        else
        {
            return false;
        }
    }

    return true;
}

int fail(const std::string &why)
{
    std::printf("RESULT fail %s\n", why.c_str());
    return 1;
}

std::unique_ptr<RendezvousClient> attachRendezvous(EnetTransport &transport, const NetAddress &server)
{
    std::unique_ptr<RendezvousClient> pRendezvous = std::make_unique<RendezvousClient>(
        [&transport](const NetAddress &to, std::span<const uint8_t> datagram) {
            transport.sendDatagram(to, datagram);
        },
        server);
    RendezvousClient *pRaw = pRendezvous.get();
    transport.setDatagramHandler([pRaw](const NetAddress &from, std::span<const uint8_t> datagram) {
        return pRaw->handleDatagram(from, datagram, nowMilliseconds());
    });
    return pRendezvous;
}

NetAddress ownAddress(const EnetTransport &transport, const NetAddress &server)
{
    NetAddress address = localAddressTowards(server);
    address.port = transport.localPort();
    return address;
}

int runHost(const Options &options)
{
    const std::optional<NetAddress> server = parseAddress(options.server);
    EnetTransport transport;

    if (!server || !transport.open(options.port, 8))
    {
        return fail("bad --server or the port is taken");
    }

    std::unique_ptr<RendezvousClient> pRendezvous = attachRendezvous(transport, *server);
    SessionInfo info;
    info.name = options.name;
    info.world = "mm8";
    info.ruleset = "maw:solo";
    info.protocolBuild = 1;
    pRendezvous->startHosting(info, ownAddress(transport, *server));
    pRendezvous->setAnswerPunches(options.answerPunches);
    const uint32_t startedMs = nowMilliseconds();
    bool announced = false;

    while (nowMilliseconds() - startedMs < options.seconds * 1000)
    {
        pRendezvous->update(nowMilliseconds());
        transport.service(10);

        if (!announced && pRendezvous->registered())
        {
            announced = true;
            std::printf("HOSTING code=%s public=%s local=%s\n", pRendezvous->sessionCode().c_str(),
                toString(pRendezvous->publicAddress()).c_str(), toString(ownAddress(transport, *server)).c_str());
            std::fflush(stdout);
        }

        NetEvent event;

        while (transport.pollEvent(event))
        {
            if (event.type == NetEvent::Type::Connected)
            {
                const NetAddress peer = transport.peerAddress(event.peer);
                std::printf("PEER joined from %s (%s)\n", toString(peer).c_str(),
                    pRendezvous->isRelayAddress(peer) ? "relay" : "direct");
            }
            else if (event.type == NetEvent::Type::Disconnected)
            {
                std::printf("PEER left\n");
            }
            else
            {
                transport.send(event.peer, event.channel, Delivery::Reliable, event.payload);
            }

            std::fflush(stdout);
        }
    }

    pRendezvous->stopHosting();
    transport.service(50);
    return announced ? 0 : fail("the rendezvous server did not answer");
}

int runList(const Options &options)
{
    const std::optional<NetAddress> server = parseAddress(options.server);
    EnetTransport transport;

    if (!server || !transport.open(0, 1))
    {
        return fail("bad --server");
    }

    std::unique_ptr<RendezvousClient> pRendezvous = attachRendezvous(transport, *server);
    const uint32_t startedMs = nowMilliseconds();
    uint32_t lastAskedMs = startedMs - 1000;

    while (!pRendezvous->sessionList() && nowMilliseconds() - startedMs < 3000)
    {
        if (nowMilliseconds() - lastAskedMs >= 500)
        {
            pRendezvous->requestList();
            lastAskedMs = nowMilliseconds();
        }

        transport.service(20);
    }

    if (!pRendezvous->sessionList())
    {
        return fail("the rendezvous server did not answer");
    }

    for (const SessionListEntry &entry : *pRendezvous->sessionList())
    {
        std::printf("SESSION code=%s players=%u/%u world=%s ruleset=%s name=%s\n", toString(entry.code).c_str(),
            entry.info.players, entry.info.maxPlayers, entry.info.world.c_str(), entry.info.ruleset.c_str(),
            entry.info.name.c_str());
    }

    std::printf("RESULT ok sessions=%zu\n", pRendezvous->sessionList()->size());
    return 0;
}

// Connects, sends one reliable message and waits for its echo.
int exchange(EnetTransport &transport, RendezvousClient *pRendezvous, const NetAddress &address, size_t bytes,
    const char *pPath)
{
    const PeerId peer = transport.connect(address);
    std::vector<uint8_t> sent(bytes);

    for (size_t index = 0; index < bytes; ++index)
    {
        sent[index] = uint8_t(index * 13 + (index >> 7));
    }

    const uint32_t startedMs = nowMilliseconds();
    uint32_t sentAtMs = 0;
    bool connected = false;

    while (nowMilliseconds() - startedMs < 15000)
    {
        if (pRendezvous != nullptr)
        {
            pRendezvous->update(nowMilliseconds());
        }

        transport.service(10);
        NetEvent event;

        while (transport.pollEvent(event))
        {
            if (event.type == NetEvent::Type::Connected)
            {
                connected = true;
                sentAtMs = nowMilliseconds();
                transport.send(peer, 0, Delivery::Reliable, sent);
            }
            else if (event.type == NetEvent::Type::Disconnected)
            {
                return fail(connected ? "the connection dropped" : "the host did not answer the connection");
            }
            else if (event.payload == sent)
            {
                std::printf("RESULT ok path=%s address=%s bytes=%zu echo_ms=%u rtt_ms=%u\n", pPath,
                    toString(address).c_str(), bytes, nowMilliseconds() - sentAtMs,
                    transport.peerStats(peer).roundTripMs);
                transport.disconnect(peer);
                transport.service(100);
                return 0;
            }
            else
            {
                return fail("the echo differs from what was sent");
            }
        }
    }

    return fail(connected ? "no echo in time" : "no connection in time");
}

int runJoin(const Options &options)
{
    const std::optional<NetAddress> server = parseAddress(options.server);
    const std::optional<SessionCode> code = parseSessionCode(options.code);
    EnetTransport transport;

    if (!server || !code || !transport.open(0, 1))
    {
        return fail("bad --server or --code");
    }

    std::unique_ptr<RendezvousClient> pRendezvous = attachRendezvous(transport, *server);
    pRendezvous->startJoin(*code, ownAddress(transport, *server), options.relayOnly);

    while (pRendezvous->joinState() != JoinState::Ready && pRendezvous->joinState() != JoinState::Failed)
    {
        pRendezvous->update(nowMilliseconds());
        transport.service(10);
    }

    if (pRendezvous->joinState() == JoinState::Failed)
    {
        return fail(toString(pRendezvous->joinFailure()));
    }

    return exchange(transport, pRendezvous.get(), pRendezvous->joinAddress(), options.bytes,
        toString(pRendezvous->joinPath()));
}

int runConnect(const Options &options)
{
    const std::optional<NetAddress> address = parseAddress(options.address);
    EnetTransport transport;

    if (!address || !transport.open(0, 1))
    {
        return fail("bad --address");
    }

    return exchange(transport, nullptr, *address, options.bytes, "typed");
}
}

int main(int argc, char **argv)
{
    Options options;
    EnetLibrary enet;

    if (!parseOptions(argc, argv, options))
    {
        std::fprintf(stderr, "usage: oy_net_probe host|list|join|connect ... (see the top of probe_main.cpp)\n");
        return 2;
    }

    if (options.mode == "host")
    {
        return runHost(options);
    }

    if (options.mode == "list")
    {
        return runList(options);
    }

    if (options.mode == "join")
    {
        return runJoin(options);
    }

    if (options.mode == "connect")
    {
        return runConnect(options);
    }

    std::fprintf(stderr, "unknown mode %s\n", options.mode.c_str());
    return 2;
}
