#pragma once

#include <cstdint>
#include <optional>
#include <string>

namespace OpenYAMM::NetSpike
{
// An IPv4 address and UDP port. The host is kept as ENet keeps it, in network byte order; the port in host order.
struct NetAddress
{
    uint32_t host = 0;
    uint16_t port = 0;

    bool operator==(const NetAddress &) const = default;

    bool valid() const
    {
        return host != 0 && port != 0;
    }
};

std::string toString(const NetAddress &address);

// "host:port"; the host may be a name. None when it does not resolve or the port is missing.
std::optional<NetAddress> parseAddress(const std::string &text);

// ENet's library start and stop, counted, so that every user may hold one.
class EnetLibrary
{
public:
    EnetLibrary();
    ~EnetLibrary();

    EnetLibrary(const EnetLibrary &) = delete;
    EnetLibrary &operator=(const EnetLibrary &) = delete;
};

// Milliseconds on ENet's clock.
uint32_t nowMilliseconds();

// The address this machine uses towards `remote` (its LAN address for a server on the internet), port 0.
NetAddress localAddressTowards(const NetAddress &remote);
}
