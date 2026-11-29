// The rendezvous and relay server as a program of its own.
//   oy_rendezvous [--port 27910] [--relay-ports 16] [--drop-permille 0] [--quiet]
#include "RendezvousServer.h"

#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <string>

using namespace OpenYAMM::NetSpike;

namespace
{
volatile std::sig_atomic_t g_stop = 0;

void onSignal(int)
{
    g_stop = 1;
}
}

int main(int argc, char **argv)
{
    RendezvousServerConfig config;
    config.verbose = true;

    for (int index = 1; index < argc; ++index)
    {
        const std::string argument = argv[index];
        const bool hasValue = index + 1 < argc;

        if (argument == "--port" && hasValue)
        {
            config.port = uint16_t(std::atoi(argv[++index]));
        }
        else if (argument == "--relay-ports" && hasValue)
        {
            config.relayPortCount = uint16_t(std::atoi(argv[++index]));
        }
        else if (argument == "--drop-permille" && hasValue)
        {
            config.relayDropPermille = uint32_t(std::atoi(argv[++index]));
        }
        else if (argument == "--quiet")
        {
            config.verbose = false;
        }
        else
        {
            std::fprintf(stderr, "usage: oy_rendezvous [--port N] [--relay-ports N] [--drop-permille N] [--quiet]\n");
            return 2;
        }
    }

    RendezvousServer server;

    if (!server.start(config))
    {
        std::fprintf(stderr, "cannot bind UDP port %u and its %u relay ports\n", config.port, config.relayPortCount);
        return 1;
    }

    std::signal(SIGINT, onSignal);
    std::signal(SIGTERM, onSignal);
    std::printf("rendezvous on UDP %u, relay ports %u to %u\n", server.port(), server.port() + 1,
        server.port() + config.relayPortCount);
    std::fflush(stdout);

    while (g_stop == 0)
    {
        server.service(250);
        std::fflush(stdout);
    }

    const RendezvousServerStats stats = server.stats();
    std::printf("stopped: %llu datagrams (%llu bytes) relayed, %llu dropped\n",
        static_cast<unsigned long long>(stats.relayedDatagrams), static_cast<unsigned long long>(stats.relayedBytes),
        static_cast<unsigned long long>(stats.droppedDatagrams));
    return 0;
}
