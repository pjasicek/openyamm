# Multiplayer transport spike

Slice A of the [co-op design](../../devdocs/plans/MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md), built on 2026-11-19. It
answers two questions before any game code is touched: which network library, and whether a rendezvous server with
a relay of our own can bring two games together. It is a project of its own. The game's build does not know it.

**Since slice E (2026-11-19) the game has its own transport** on the same library (`engine/net/EnetTransport`,
`coop host` and `coop join` in the debug console; see "The replica as built" in the design). This folder stays as
the record of the spike and as the rendezvous and relay prototype, which the game does not use yet.

## Result

- **The library: ENet 1.3.18.** It built for Linux, Windows and Android without a change to its source, and one UDP
  socket carries both the connection and the rendezvous datagrams. GameNetworkingSockets was not built; the small
  library was tried first, as the design says, and it was enough.
- **The rendezvous and relay server works** on this PC: a session list, a join by code, a direct path, the relay,
  and the fall back to the relay when no direct path opens.
- **Not proven: real routers.** Everything ran on 127.0.0.1. See "What is not tested".

## What was run

| Check | Linux (GCC 15) | Windows (MinGW, the release toolchain) | Android (NDK 28, arm64, API 23) |
| --- | --- | --- | --- |
| Builds without warnings | yes | yes | yes |
| `oy_net_selftest` (27 checks, below) | passes | passes under Wine | not run |
| Separate processes (`run_localhost.sh`) | passes | a Windows game under Wine joins a Linux host through the Linux server | not run |

The self-test starts a server, a host and joining games in one process over real UDP sockets:

- a typed address without a server: a reliable message of 100 kB comes back whole, 100 unreliable ones come back;
- registration, the session list, a join by code along the direct path, with nothing through the relay;
- a join through the relay with 100 kB each way, and the host telling the relayed peer from a direct one;
- a host that answers no punch (as behind a router no path opens through): the join falls back to the relay by
  itself;
- two games relayed to one host at once, each with its own echo;
- a relay that drops a fifth of the datagrams: a reliable 50 kB message still arrives whole;
- refusals (an unknown code, a full relay) and the expiry of a session whose host fell silent.

## Running it

```sh
cmake -S tools/net_spike -B build-netspike -G Ninja && cmake --build build-netspike
./build-netspike/oy_net_selftest
tools/net_spike/run_localhost.sh build-netspike

# Windows, with the release workflow's toolchain, and a Windows game against the Linux host:
cmake -S tools/net_spike -B build-netspike-windows -G Ninja \
    -DCMAKE_TOOLCHAIN_FILE=$PWD/cmake/toolchains/mingw-w64-x86_64.cmake && cmake --build build-netspike-windows
tools/net_spike/run_localhost.sh build-netspike wine build-netspike-windows/oy_net_probe.exe

# Android (build only):
cmake -S tools/net_spike -B build-netspike-android -G Ninja -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-23 \
    -DCMAKE_TOOLCHAIN_FILE=$HOME/android-sdk/ndk/28.2.13676358/build/cmake/android.toolchain.cmake
cmake --build build-netspike-android
```

By hand, in three terminals:

```sh
./build-netspike/oy_rendezvous --port 27910
./build-netspike/oy_net_probe host --server 127.0.0.1:27910 --name "my world" --seconds 600
./build-netspike/oy_net_probe list --server 127.0.0.1:27910
./build-netspike/oy_net_probe join --server 127.0.0.1:27910 --code <CODE> [--relay]
```

The `build-netspike*` folders are git-ignored.

## How it works

```mermaid
sequenceDiagram
    participant H as Host's game
    participant S as Rendezvous server
    participant C as Joining game
    H->>S: HostRegister (repeated as the heartbeat)
    S->>H: HostRegistered (code, the host's public address)
    C->>S: JoinRequest (code)
    S->>C: JoinReply (the host's public and local address)
    S->>H: PeerIntro (the joiner's public and local address)
    H-->>C: Punch (opens the host's router)
    C-->>H: Punch (opens the joiner's router)
    H-->>C: Punch, answered
    Note over C,H: The transport connects along the address that answered
    Note over C,S: No answer in 2.5 s: JoinRequest again, asking for a relay port
    C->>S: RelayBind (token) to the relay port
    H->>S: RelayBind (token) to the relay port
    Note over C,H: The transport connects to the relay port, which forwards both ways
```

- **One socket per game.** `EnetTransport` owns it. Rendezvous datagrams start with `OYRV` and are picked out by
  ENet's intercept hook before ENet sees them, so a path opened through a router is the path the connection uses.
- **A relay port per pair.** Every relayed joiner gets a UDP port of its own on the server. To the host each relayed
  game is then a peer with its own address, and ENet needs no change. A relay port forwards between the two
  addresses that bound to it with their tokens and reads nothing.
- **The host stays the authority.** The server lists, introduces and forwards.

| File | What |
| --- | --- |
| `src/INetTransport.h` | What the game needs from a network library: reliable and newest-wins messages on channels, events, statistics |
| `src/EnetTransport.*` | That interface over ENet, plus the raw datagrams the rendezvous needs |
| `src/RendezvousProtocol.*` | The eleven datagram types, written and read field by field with limits |
| `src/RendezvousClient.*` | A game's side: registering and the heartbeat for a host; list, join, punch, relay for a joiner |
| `src/RendezvousServer.*` | The server: sessions, introductions, relay ports |
| `src/*_main.cpp` | `oy_rendezvous` (the server), `oy_net_probe` (one game), `oy_net_selftest` |

About 2,600 lines for the library and 800 for the three programs. ENet adds about 37 kB of code.

## What was found

| Finding | Consequence |
| --- | --- |
| ENet is IPv4 only (`ENetAddress::host` is 32 bits) | Works wherever IPv4 or a carrier's translation is there. A network with IPv6 alone and no translation cannot join. To be decided when the transport moves into the engine: accept it, or patch or replace the address handling |
| ENet has no encryption and no authentication | To be added on top. Monocypher is already fetched for the game (`cmake/Dependencies.cmake`); a key exchange and authenticated encryption per datagram fit there. Not built here |
| ENet's host has no place for a pointer of ours | The transport notes itself in a thread-local for the length of `enet_host_service`. Harmless, and stays inside `EnetTransport.cpp` |
| A peer is named by its slot in ENet's table, and a slot is reused | The engine's transport needs a generation beside the slot, so that a late message cannot be taken for a new peer's |
| A request could make the server send more than it received (a list reply is about a hundred times the size of a bare request) | Fixed here: list and join requests are padded to the size of what they cause, and the server ignores shorter ones |
| A relayed pair costs the server one UDP port and its traffic | 16 ports by default, each capped at 512 kB a second; both are settings. The server watches its sockets with `select`, which bounds the ports to about a thousand |

## What is not tested

- **Real routers.** Opening a path through two routers cannot be shown on one machine. Simulating routers with
  network namespaces needs root here (`unshare` is refused by this system's AppArmor rule). It needs a run from two
  real networks: the server reachable from the internet, the host at home, the joiner on a phone hotspot.
- **Routers that give every destination its own port.** No direct path opens through them by design; such a join
  uses the relay. The fall back itself is tested, with a host that answers no punch.
- **Android at run time.** The build succeeds; nothing was run on a device or the emulator.
- **macOS, iOS and the Flatpak** were not built. ENet is plain C with BSD sockets, so no difficulty is expected.
- **Load.** One host, two joiners. No measurement of many sessions or of a busy relay.

## Not in the prototype

- **A password and the host's approval** of a joiner. They belong to admission between the two games, not to the
  rendezvous.
- **A limit per sending address** on the server (requests a second, sessions per address), and a log worth keeping.
- **LAN discovery** by broadcast.
- **The in-process transport and the one that delays and drops**, which the design names beside the UDP one. The
  relay's drop setting stands in for the second in the self-test.

## Next

When the network slice (F) comes, `INetTransport` and `EnetTransport` move into `engine/`, and the server into a
folder of its own with the release server's scripts. Until then this folder is the reference, and
`oy_net_selftest` is its check.
