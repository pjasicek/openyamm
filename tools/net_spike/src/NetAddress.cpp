#include "NetAddress.h"

#include <enet/enet.h>

#include <atomic>
#include <cstdlib>

namespace OpenYAMM::NetSpike
{
namespace
{
std::atomic<int> g_enetUsers = 0;
}

std::string toString(const NetAddress &address)
{
    ENetAddress enetAddress = {};
    enetAddress.host = address.host;
    enetAddress.port = address.port;
    char text[64] = {};

    if (enet_address_get_host_ip(&enetAddress, text, sizeof(text)) != 0)
    {
        return "?:" + std::to_string(address.port);
    }

    return std::string(text) + ":" + std::to_string(address.port);
}

std::optional<NetAddress> parseAddress(const std::string &text)
{
    const size_t colon = text.rfind(':');

    if (colon == std::string::npos || colon == 0 || colon + 1 >= text.size())
    {
        return std::nullopt;
    }

    const long port = std::strtol(text.c_str() + colon + 1, nullptr, 10);

    if (port <= 0 || port > 65535)
    {
        return std::nullopt;
    }

    ENetAddress enetAddress = {};

    if (enet_address_set_host(&enetAddress, text.substr(0, colon).c_str()) != 0)
    {
        return std::nullopt;
    }

    NetAddress address;
    address.host = enetAddress.host;
    address.port = uint16_t(port);
    return address;
}

EnetLibrary::EnetLibrary()
{
    if (g_enetUsers.fetch_add(1) == 0)
    {
        enet_initialize();
    }
}

EnetLibrary::~EnetLibrary()
{
    if (g_enetUsers.fetch_sub(1) == 1)
    {
        enet_deinitialize();
    }
}

uint32_t nowMilliseconds()
{
    return enet_time_get();
}

NetAddress localAddressTowards(const NetAddress &remote)
{
    NetAddress local;
    const ENetSocket socket = enet_socket_create(ENET_SOCKET_TYPE_DATAGRAM);

    if (socket == ENET_SOCKET_NULL)
    {
        return local;
    }

    ENetAddress enetRemote = {};
    enetRemote.host = remote.host;
    enetRemote.port = remote.port;
    ENetAddress enetLocal = {};

    // Connecting a UDP socket sends nothing; it only makes the system pick the route and with it the local address.
    if (enet_socket_connect(socket, &enetRemote) == 0 && enet_socket_get_address(socket, &enetLocal) == 0)
    {
        local.host = enetLocal.host;
    }

    enet_socket_destroy(socket);
    return local;
}
}
