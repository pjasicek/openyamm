include_guard(GLOBAL)

include(FetchContent)
include(${CMAKE_CURRENT_LIST_DIR}/SdlCocoaClipboard.cmake)

if (POLICY CMP0169)
    cmake_policy(SET CMP0169 OLD)
endif()

set(OPENYAMM_SDL3_VERSION "3.4.2")
set(OPENYAMM_SDL3_URL
    "https://github.com/libsdl-org/SDL/releases/download/release-${OPENYAMM_SDL3_VERSION}/SDL3-${OPENYAMM_SDL3_VERSION}.tar.gz"
)
set(OPENYAMM_SDL3_URL_HASH
    "SHA256=ef39a2e3f9a8a78296c40da701967dd1b0d0d6e267e483863ce70f8a03b4050c"
)

set(OPENYAMM_BGFX_VERSION "a73c12db8f502022d292cc6fb8872482997b0664")
set(OPENYAMM_BX_VERSION "0d38df86151b73b7b471a9a7db31deb5f4ce02ca")
set(OPENYAMM_BIMG_VERSION "6c13a0c8a8908243df475dfcab276554458dcd13")
set(OPENYAMM_IMGUI_VERSION "v1.92.6-docking")
set(OPENYAMM_PHYSFS_VERSION "release-3.2.0")
set(OPENYAMM_FREETYPE_VERSION "VER-2-14-2")
set(OPENYAMM_SPDLOG_VERSION "v1.16.0")
set(OPENYAMM_FMT_VERSION "12.1.0")
set(OPENYAMM_FFMPEG_VERSION "n8.0.1")
set(OPENYAMM_YAML_CPP_VERSION "0.8.0")
set(OPENYAMM_LUA_VERSION "5.4.8")
# lua.org, then its official PUC-Rio mirror (the same tarball; FetchContent tries each URL in turn under the hash).
set(OPENYAMM_LUA_URL
    "https://www.lua.org/ftp/lua-${OPENYAMM_LUA_VERSION}.tar.gz"
    "https://www.tecgraf.puc-rio.br/lua/ftp/lua-${OPENYAMM_LUA_VERSION}.tar.gz"
)
set(OPENYAMM_LUA_URL_HASH "SHA256=4f18ddae154e793e46eeab727c59ef1c0c0c2b744e7b94219710d76f530629ae")

function(openyamm_populate_dependency dependencyName outputSourceDirVariable)
    FetchContent_GetProperties(${dependencyName})

    if (NOT ${dependencyName}_POPULATED)
        FetchContent_Populate(${dependencyName})
    endif()

    FetchContent_GetProperties(${dependencyName})

    set(${outputSourceDirVariable} "${${dependencyName}_SOURCE_DIR}" PARENT_SCOPE)
endfunction()

function(openyamm_configure_sdl3)
    if (TARGET SDL3::SDL3)
        return()
    endif()

    if (OPENYAMM_USE_SYSTEM_SDL3)
        find_package(SDL3 CONFIG REQUIRED)
        return()
    endif()

    if (ANDROID)
        set(SDL_SHARED ON CACHE BOOL "" FORCE)
        set(SDL_STATIC OFF CACHE BOOL "" FORCE)
    else()
        set(SDL_SHARED OFF CACHE BOOL "" FORCE)
        set(SDL_STATIC ON CACHE BOOL "" FORCE)
    endif()

    set(SDL_TEST_LIBRARY OFF CACHE BOOL "" FORCE)
    set(SDL_TESTS OFF CACHE BOOL "" FORCE)
    set(SDL_X11_XTEST OFF CACHE BOOL "" FORCE)

    if (DEFINED OPENYAMM_SDL3_SOURCE_DIR AND IS_DIRECTORY "${OPENYAMM_SDL3_SOURCE_DIR}")
        add_subdirectory("${OPENYAMM_SDL3_SOURCE_DIR}" "${CMAKE_BINARY_DIR}/sdl3")
    else()
        FetchContent_Declare(
            sdl3
            URL ${OPENYAMM_SDL3_URL}
            URL_HASH ${OPENYAMM_SDL3_URL_HASH}
        )
        FetchContent_MakeAvailable(sdl3)
    endif()
    openyamm_patch_sdl3_cocoa_clipboard()

    # SDL 5e53f67155: after an output change, closing a video stream can leave the mixer pointing at a freed device.
    # Compile a local copy so desktop and Android builds can share the unmodified SDL source.
    get_target_property(sdlTarget SDL3::SDL3 ALIASED_TARGET)
    get_target_property(sdlRoot ${sdlTarget} SOURCE_DIR)
    set(audioSource "${sdlRoot}/src/audio/SDL_audio.c")
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${audioSource}")
    file(READ "${audioSource}" audioCode)
    if (NOT audioCode MATCHES "new_default_device->logical_devices->prev = logdev")
        set(insertHead "new_default_device->logical_devices = logdev;")
        string(REPLACE "${insertHead}" [=[// OpenYAMM backport of SDL 5e53f67155.
                if (logdev->next) {
                    logdev->next->prev = logdev;
                }
                new_default_device->logical_devices = logdev;]=] patchedCode "${audioCode}")
        get_target_property(sdlSources ${sdlTarget} SOURCES)
        if (patchedCode STREQUAL audioCode OR NOT audioSource IN_LIST sdlSources)
            message(FATAL_ERROR "Review the SDL audio device migration patch for ${audioSource}")
        endif()
        set(patchedPath "${CMAKE_BINARY_DIR}/openyamm-sdl/SDL_audio.c")
        file(CONFIGURE OUTPUT "${patchedPath}" CONTENT "${patchedCode}" @ONLY)
        set_source_files_properties("${patchedPath}" TARGET_DIRECTORY ${sdlTarget}
            PROPERTIES INCLUDE_DIRECTORIES "${sdlRoot}/src/audio")
        list(REMOVE_ITEM sdlSources "${audioSource}")
        list(APPEND sdlSources "${patchedPath}")
        set_property(TARGET ${sdlTarget} PROPERTY SOURCES "${sdlSources}")
    endif()
endfunction()

# Monocypher (BSD-2-Clause or CC0): Ed25519 checks of the updater's signed release manifests.
function(openyamm_configure_monocypher)
    if (TARGET openyamm_monocypher)
        return()
    endif()

    FetchContent_Declare(
        monocypher
        URL https://codeload.github.com/LoupVaillant/Monocypher/tar.gz/refs/tags/4.0.2
        URL_HASH SHA256=bc1ca30b1b2654e4e7daf2492c0d204200e55137f23fda6b7142fd7d523bd6b4
    )
    openyamm_populate_dependency(monocypher monocypherSourceDir)
    add_library(openyamm_monocypher STATIC
        ${monocypherSourceDir}/src/monocypher.c
        ${monocypherSourceDir}/src/optional/monocypher-ed25519.c
    )
    target_include_directories(openyamm_monocypher
        PUBLIC
            ${monocypherSourceDir}/src
            ${monocypherSourceDir}/src/optional
    )
endfunction()

# ENet 1.3.18 (MIT): the UDP transport of co-op sessions (engine/net/EnetTransport.cpp), chosen by the spike in
# tools/net_spike. Built from its sources with the checks its own build file makes.
function(openyamm_configure_enet)
    if (TARGET openyamm_enet)
        return()
    endif()

    FetchContent_Declare(
        enet
        URL https://codeload.github.com/lsalzman/enet/tar.gz/refs/tags/v1.3.18
        URL_HASH SHA256=28603c895f9ed24a846478180ee72c7376b39b4bb1287b73877e5eae7d96b0dd
    )
    openyamm_populate_dependency(enet enetSourceDir)
    add_library(openyamm_enet STATIC
        ${enetSourceDir}/callbacks.c
        ${enetSourceDir}/compress.c
        ${enetSourceDir}/host.c
        ${enetSourceDir}/list.c
        ${enetSourceDir}/packet.c
        ${enetSourceDir}/peer.c
        ${enetSourceDir}/protocol.c
        ${enetSourceDir}/unix.c
        ${enetSourceDir}/win32.c
    )
    target_include_directories(openyamm_enet PUBLIC ${enetSourceDir}/include)

    if (WIN32)
        target_link_libraries(openyamm_enet PUBLIC ws2_32 winmm)
    else()
        include(CheckFunctionExists)
        include(CheckStructHasMember)
        include(CheckTypeSize)

        foreach(enetFunction fcntl poll getaddrinfo getnameinfo gethostbyname_r gethostbyaddr_r inet_pton inet_ntop)
            string(TOUPPER "HAS_${enetFunction}" enetDefine)
            check_function_exists(${enetFunction} OPENYAMM_ENET_${enetDefine})

            if (OPENYAMM_ENET_${enetDefine})
                target_compile_definitions(openyamm_enet PRIVATE ${enetDefine}=1)
            endif()
        endforeach()

        check_struct_has_member("struct msghdr" "msg_flags" "sys/types.h;sys/socket.h" OPENYAMM_ENET_HAS_MSGHDR_FLAGS)

        if (OPENYAMM_ENET_HAS_MSGHDR_FLAGS)
            target_compile_definitions(openyamm_enet PRIVATE HAS_MSGHDR_FLAGS=1)
        endif()

        set(CMAKE_EXTRA_INCLUDE_FILES "sys/types.h" "sys/socket.h")
        check_type_size("socklen_t" OPENYAMM_ENET_HAS_SOCKLEN_T BUILTIN_TYPES_ONLY)
        unset(CMAKE_EXTRA_INCLUDE_FILES)

        if (OPENYAMM_ENET_HAS_SOCKLEN_T)
            target_compile_definitions(openyamm_enet PRIVATE HAS_SOCKLEN_T=1)
        endif()
    endif()
endfunction()

function(openyamm_configure_lua)
    FetchContent_Declare(
        lua
        URL ${OPENYAMM_LUA_URL}
        URL_HASH ${OPENYAMM_LUA_URL_HASH}
    )

    openyamm_populate_dependency(lua luaSourceDir)

    if (NOT TARGET openyamm_lua)
        add_library(openyamm_lua STATIC
            ${luaSourceDir}/src/lapi.c
            ${luaSourceDir}/src/lauxlib.c
            ${luaSourceDir}/src/lbaselib.c
            ${luaSourceDir}/src/lcode.c
            ${luaSourceDir}/src/lcorolib.c
            ${luaSourceDir}/src/lctype.c
            ${luaSourceDir}/src/ldblib.c
            ${luaSourceDir}/src/ldebug.c
            ${luaSourceDir}/src/ldo.c
            ${luaSourceDir}/src/ldump.c
            ${luaSourceDir}/src/lfunc.c
            ${luaSourceDir}/src/lgc.c
            ${luaSourceDir}/src/linit.c
            ${luaSourceDir}/src/liolib.c
            ${luaSourceDir}/src/llex.c
            ${luaSourceDir}/src/lmathlib.c
            ${luaSourceDir}/src/lmem.c
            ${luaSourceDir}/src/loadlib.c
            ${luaSourceDir}/src/lobject.c
            ${luaSourceDir}/src/lopcodes.c
            ${luaSourceDir}/src/loslib.c
            ${luaSourceDir}/src/lparser.c
            ${luaSourceDir}/src/lstate.c
            ${luaSourceDir}/src/lstring.c
            ${luaSourceDir}/src/lstrlib.c
            ${luaSourceDir}/src/ltable.c
            ${luaSourceDir}/src/ltablib.c
            ${luaSourceDir}/src/ltm.c
            ${luaSourceDir}/src/lundump.c
            ${luaSourceDir}/src/lutf8lib.c
            ${luaSourceDir}/src/lvm.c
            ${luaSourceDir}/src/lzio.c
        )

        add_library(Lua::Lua ALIAS openyamm_lua)

        target_include_directories(openyamm_lua
            PUBLIC
                ${luaSourceDir}/src
        )

        target_compile_features(openyamm_lua PUBLIC c_std_99)

        if (IOS)
            target_compile_definitions(openyamm_lua PRIVATE LUA_USE_IOS)
        endif()

        if (UNIX)
            target_link_libraries(openyamm_lua PUBLIC m)
        endif()
    endif()

    set(OPENYAMM_LUA_TARGET openyamm_lua PARENT_SCOPE)
endfunction()

function(openyamm_configure_fmt)
    set(FMT_DOC OFF CACHE BOOL "" FORCE)
    set(FMT_TEST OFF CACHE BOOL "" FORCE)
    set(FMT_INSTALL OFF CACHE BOOL "" FORCE)

    FetchContent_Declare(
        fmt
        GIT_REPOSITORY https://github.com/fmtlib/fmt.git
        GIT_TAG ${OPENYAMM_FMT_VERSION}
        GIT_SHALLOW TRUE
    )

    FetchContent_MakeAvailable(fmt)
endfunction()

function(openyamm_configure_spdlog)
    set(SPDLOG_BUILD_EXAMPLE OFF CACHE BOOL "" FORCE)
    set(SPDLOG_BUILD_EXAMPLE_HO OFF CACHE BOOL "" FORCE)
    set(SPDLOG_BUILD_SHARED OFF CACHE BOOL "" FORCE)
    set(SPDLOG_BUILD_TESTS OFF CACHE BOOL "" FORCE)
    set(SPDLOG_BUILD_TESTS_HO OFF CACHE BOOL "" FORCE)
    set(SPDLOG_BUILD_WARNINGS OFF CACHE BOOL "" FORCE)
    set(SPDLOG_FMT_EXTERNAL ON CACHE BOOL "" FORCE)
    set(SPDLOG_INSTALL OFF CACHE BOOL "" FORCE)

    FetchContent_Declare(
        spdlog
        GIT_REPOSITORY https://github.com/gabime/spdlog.git
        GIT_TAG ${OPENYAMM_SPDLOG_VERSION}
        GIT_SHALLOW TRUE
    )

    FetchContent_MakeAvailable(spdlog)
endfunction()

function(openyamm_configure_freetype)
    set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
    set(FT_DISABLE_BROTLI ON CACHE BOOL "" FORCE)
    set(FT_DISABLE_BZIP2 ON CACHE BOOL "" FORCE)
    set(FT_DISABLE_HARFBUZZ ON CACHE BOOL "" FORCE)
    set(FT_DISABLE_PNG ON CACHE BOOL "" FORCE)
    set(FT_DISABLE_ZLIB ON CACHE BOOL "" FORCE)
    set(SKIP_INSTALL_ALL ON CACHE BOOL "" FORCE)

    FetchContent_Declare(
        freetype
        GIT_REPOSITORY https://github.com/freetype/freetype.git
        GIT_TAG ${OPENYAMM_FREETYPE_VERSION}
        GIT_SHALLOW TRUE
    )

    FetchContent_MakeAvailable(freetype)
endfunction()

function(openyamm_configure_physfs)
    set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
    set(PHYSFS_BUILD_DOCS OFF CACHE BOOL "" FORCE)
    set(PHYSFS_BUILD_SHARED OFF CACHE BOOL "" FORCE)
    set(PHYSFS_BUILD_TEST OFF CACHE BOOL "" FORCE)
    set(PHYSFS_INSTALL OFF CACHE BOOL "" FORCE)

    FetchContent_Declare(
        physfs
        GIT_REPOSITORY https://github.com/icculus/physfs.git
        GIT_TAG ${OPENYAMM_PHYSFS_VERSION}
        GIT_SHALLOW TRUE
    )

    FetchContent_MakeAvailable(physfs)
endfunction()

function(openyamm_configure_yaml_cpp)
    set(YAML_CPP_BUILD_CONTRIB OFF CACHE BOOL "" FORCE)
    set(YAML_CPP_BUILD_TESTS OFF CACHE BOOL "" FORCE)
    set(YAML_CPP_BUILD_TOOLS OFF CACHE BOOL "" FORCE)
    set(YAML_CPP_INSTALL OFF CACHE BOOL "" FORCE)

    FetchContent_Declare(
        yaml-cpp
        GIT_REPOSITORY https://github.com/jbeder/yaml-cpp.git
        GIT_TAG ${OPENYAMM_YAML_CPP_VERSION}
        GIT_SHALLOW TRUE
    )

    FetchContent_MakeAvailable(yaml-cpp)

    if (TARGET yaml-cpp AND CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        target_compile_options(yaml-cpp PRIVATE -include cstdint)
    endif()

    if (TARGET yaml-cpp AND NOT TARGET yaml-cpp::yaml-cpp)
        add_library(yaml-cpp::yaml-cpp ALIAS yaml-cpp)
    endif()
endfunction()

function(openyamm_configure_imgui)
    FetchContent_Declare(
        imgui
        GIT_REPOSITORY https://github.com/ocornut/imgui.git
        GIT_TAG ${OPENYAMM_IMGUI_VERSION}
        GIT_SHALLOW TRUE
    )

    openyamm_populate_dependency(imgui imguiSourceDir)

    if (NOT TARGET imgui)
        add_library(imgui STATIC
            ${imguiSourceDir}/imgui.cpp
            ${imguiSourceDir}/imgui_demo.cpp
            ${imguiSourceDir}/imgui_draw.cpp
            ${imguiSourceDir}/imgui_tables.cpp
            ${imguiSourceDir}/imgui_widgets.cpp
        )

        add_library(imgui::imgui ALIAS imgui)

        target_include_directories(imgui
            PUBLIC
                ${imguiSourceDir}
        )

        target_compile_features(imgui PUBLIC cxx_std_20)
    endif()
endfunction()

function(openyamm_fetch_bgfx_stack)
    FetchContent_Declare(
        bx
        GIT_REPOSITORY https://github.com/bkaradzic/bx.git
        GIT_TAG ${OPENYAMM_BX_VERSION}
        GIT_SHALLOW FALSE
    )

    FetchContent_Declare(
        bimg
        GIT_REPOSITORY https://github.com/bkaradzic/bimg.git
        GIT_TAG ${OPENYAMM_BIMG_VERSION}
        GIT_SHALLOW FALSE
    )

    FetchContent_Declare(
        bgfx
        GIT_REPOSITORY https://github.com/bkaradzic/bgfx.git
        GIT_TAG ${OPENYAMM_BGFX_VERSION}
        GIT_SHALLOW FALSE
    )

    openyamm_populate_dependency(bx bxSourceDir)
    openyamm_populate_dependency(bimg bimgSourceDir)
    openyamm_populate_dependency(bgfx bgfxSourceDir)

    include("${CMAKE_CURRENT_FUNCTION_LIST_DIR}/BgfxGlUniformCache.cmake")
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-gl-uniform-cache)
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-gles-unpack-row-length)
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-d3d11-compressed-updates)
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-metal-compressed-updates)
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-anisotropy-level)
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-gl-msaa-depth-resolve)
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-gles-occlusion-query-result)
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-egl-opaque-window)
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-egl-wayland-frame-pacing)
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-metal-ios-depth-format)
    openyamm_patch_bgfx("${bgfxSourceDir}" bgfx-metal-msaa-store)

    if (NOT TARGET openyamm_bgfx_headers)
        add_library(openyamm_bgfx_headers INTERFACE)

        target_include_directories(openyamm_bgfx_headers
            INTERFACE
                ${bxSourceDir}/include
                ${bimgSourceDir}/include
                ${bgfxSourceDir}/include
        )
    endif()

    set(OPENYAMM_BX_SOURCE_DIR "${bxSourceDir}" PARENT_SCOPE)
    set(OPENYAMM_BIMG_SOURCE_DIR "${bimgSourceDir}" PARENT_SCOPE)
    set(OPENYAMM_BGFX_SOURCE_DIR "${bgfxSourceDir}" PARENT_SCOPE)
endfunction()

function(openyamm_fetch_ffmpeg)
    FetchContent_Declare(
        ffmpeg
        GIT_REPOSITORY https://github.com/FFmpeg/FFmpeg.git
        GIT_TAG ${OPENYAMM_FFMPEG_VERSION}
        GIT_SHALLOW TRUE
    )

    openyamm_populate_dependency(ffmpeg ffmpegSourceDir)
    set(OPENYAMM_FFMPEG_SOURCE_DIR "${ffmpegSourceDir}" PARENT_SCOPE)
endfunction()

function(openyamm_configure_dependencies)
    openyamm_configure_sdl3()
    openyamm_configure_fmt()
    openyamm_configure_spdlog()
    openyamm_configure_freetype()
    openyamm_configure_physfs()
    openyamm_configure_yaml_cpp()
    openyamm_configure_imgui()
    openyamm_fetch_bgfx_stack()
    openyamm_fetch_ffmpeg()
endfunction()

openyamm_configure_dependencies()
