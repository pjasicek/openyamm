# The multiplayer transport spike (devdocs/plans/MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md, slice A).
# A project of its own, not part of the game build:
#   cmake -S tools/net_spike -B build-netspike -G Ninja && cmake --build build-netspike
cmake_minimum_required(VERSION 3.24)

project(openyamm_net_spike LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

include(FetchContent)

FetchContent_Declare(openyamm_enet
    URL https://codeload.github.com/lsalzman/enet/tar.gz/refs/tags/v1.3.18
    URL_HASH SHA256=28603c895f9ed24a846478180ee72c7376b39b4bb1287b73877e5eae7d96b0dd
    DOWNLOAD_EXTRACT_TIMESTAMP TRUE
    EXCLUDE_FROM_ALL)
FetchContent_MakeAvailable(openyamm_enet)
target_include_directories(enet PUBLIC ${openyamm_enet_SOURCE_DIR}/include)

add_library(openyamm_net_spike STATIC
    src/ByteStream.cpp
    src/EnetTransport.cpp
    src/NetAddress.cpp
    src/RendezvousClient.cpp
    src/RendezvousProtocol.cpp
    src/RendezvousServer.cpp)
target_include_directories(openyamm_net_spike PUBLIC src)
target_link_libraries(openyamm_net_spike PUBLIC enet)

if(WIN32)
    # ENet's own build file links these for MinGW only.
    target_link_libraries(openyamm_net_spike PUBLIC ws2_32 winmm)
endif()

if(NOT MSVC)
    target_compile_options(openyamm_net_spike PRIVATE -Wall -Wextra)
endif()

add_executable(oy_rendezvous src/rendezvous_main.cpp)
target_link_libraries(oy_rendezvous PRIVATE openyamm_net_spike)

add_executable(oy_net_probe src/probe_main.cpp)
target_link_libraries(oy_net_probe PRIVATE openyamm_net_spike)

add_executable(oy_net_selftest src/selftest_main.cpp)
target_link_libraries(oy_net_selftest PRIVATE openyamm_net_spike)

if(MINGW)
    # The probe runs under Wine without the MinGW runtime DLLs beside it.
    target_link_options(oy_rendezvous PRIVATE -static)
    target_link_options(oy_net_probe PRIVATE -static)
    target_link_options(oy_net_selftest PRIVATE -static)
endif()
