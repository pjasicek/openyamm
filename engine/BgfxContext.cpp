#include "engine/BgfxContext.h"

#include <SDL3/SDL.h>
#include <SDL3/SDL_properties.h>
#include <SDL3/SDL_video.h>
#if defined(__APPLE__)
#include <SDL3/SDL_metal.h>
#endif
#if defined(__linux__) && !defined(__ANDROID__)
#include <dlfcn.h>
#endif

#include <algorithm>
#include <cstdarg>
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <iostream>
#include <mutex>
#include <optional>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Engine
{
namespace
{
std::mutex g_screenshotMutex;
// Finished captures not yet consumed, oldest first. A video capture keeps a few frames in flight; an abandoned capture
// (timed out) is dropped once the list is full.
constexpr size_t ScreenshotCaptureLimit = 8;
std::vector<BgfxContext::ScreenshotCapture> g_screenshotCaptures;
bool g_bgfxInitialized = false;

bgfx::RendererType::Enum selectRendererType(bool useNoopRenderer)
{
    if (useNoopRenderer)
    {
        return bgfx::RendererType::Noop;
    }

#if defined(__ANDROID__)
    return bgfx::RendererType::OpenGLES;
#elif defined(OPENYAMM_USE_VULKAN)
    return bgfx::RendererType::Vulkan;
#elif defined(__APPLE__)
    return bgfx::RendererType::Metal;
#else
    return bgfx::RendererType::OpenGL;
#endif
}

#if defined(__linux__) && !defined(__ANDROID__)
// NVIDIA's EGL for Wayland (seen with egl-wayland 1.1.21 and driver 580) gives the Wayland objects it makes on the
// game's connection interface descriptions from libwayland-server, and libglvnd unloads both when bgfx shuts EGL down.
// The objects outlive them, so the next dispatch on the connection (SDL's roundtrip when it destroys the window) read
// unmapped memory and crashed on exit. RTLD_NODELETE keeps the library mapped until the process ends; no handle is
// needed. Drop this once fixed drivers are common.
void keepWaylandServerLoaded()
{
    dlopen("libwayland-server.so.0", RTLD_LAZY | RTLD_NODELETE);
}
#endif
}

class BgfxContext::Callback final : public bgfx::CallbackI
{
public:
    void fatal(const char *pFilePath, uint16_t line, bgfx::Fatal::Enum code, const char *pMessage) override
    {
        std::cerr
            << "bgfx fatal"
            << " [" << (pFilePath != nullptr ? pFilePath : "?") << ":" << line << "] "
            << (pMessage != nullptr ? pMessage : "")
            << '\n';

#if defined(OPENYAMM_BGFX_ABORT_ON_CHECK)
        std::abort();
#else
        if (code != bgfx::Fatal::DebugCheck)
        {
            std::abort();
        }
#endif
    }

    // bgfx traces only in diagnostic builds (OPENYAMM_BGFX_DEBUG): the GL driver's strings, shader link logs, warnings.
    // They go through std::cerr, which openyamm.log copies: C stderr reaches no file on Windows.
    void traceVargs(const char *pFilePath, uint16_t line, const char *pFormat, va_list argList) override
    {
        char message[4096] = {};
        std::vsnprintf(message, sizeof(message), pFormat, argList);
        std::string text = "bgfx trace [" + std::string(pFilePath != nullptr ? pFilePath : "?") + ":"
            + std::to_string(line) + "] " + message;

        if (text.back() != '\n')
        {
            text += '\n';
        }

        std::cerr << text;
    }

    void profilerBegin(const char *, uint32_t, const char *, uint16_t) override
    {
    }

    void profilerBeginLiteral(const char *, uint32_t, const char *, uint16_t) override
    {
    }

    void profilerEnd() override
    {
    }

    uint32_t cacheReadSize(uint64_t) override
    {
        return 0;
    }

    bool cacheRead(uint64_t, void *, uint32_t) override
    {
        return false;
    }

    void cacheWrite(uint64_t, const void *, uint32_t) override
    {
    }

    void screenShot(
        const char *pFilePath,
        uint32_t width,
        uint32_t height,
        uint32_t pitch,
        bgfx::TextureFormat::Enum format,
        const void *pData,
        uint32_t size,
        bool yFlip) override
    {
        if (pFilePath == nullptr || pData == nullptr || width == 0 || height == 0 || pitch < width * 4)
        {
            return;
        }

        const size_t expectedSize = static_cast<size_t>(pitch) * static_cast<size_t>(height);

        if (size < expectedSize)
        {
            return;
        }

        ScreenshotCapture capture = {};
        capture.token = pFilePath;
        capture.width = width;
        capture.height = height;
        capture.bgraPixels.resize(static_cast<size_t>(width) * static_cast<size_t>(height) * 4);

        const uint8_t *pSourceBytes = static_cast<const uint8_t *>(pData);

        for (uint32_t y = 0; y < height; ++y)
        {
            const uint32_t sourceY = yFlip ? (height - 1 - y) : y;
            const uint8_t *pSourceRow = pSourceBytes + static_cast<size_t>(sourceY) * pitch;
            uint8_t *pDestinationRow = capture.bgraPixels.data() + static_cast<size_t>(y) * width * 4;

            if (format == bgfx::TextureFormat::RGBA8)
            {
                for (uint32_t x = 0; x < width; ++x)
                {
                    const size_t sourceIndex = static_cast<size_t>(x) * 4;
                    const size_t destinationIndex = static_cast<size_t>(x) * 4;
                    pDestinationRow[destinationIndex + 0] = pSourceRow[sourceIndex + 2];
                    pDestinationRow[destinationIndex + 1] = pSourceRow[sourceIndex + 1];
                    pDestinationRow[destinationIndex + 2] = pSourceRow[sourceIndex + 0];
                }
            }
            else
            {
                std::memcpy(pDestinationRow, pSourceRow, static_cast<size_t>(width) * 4);
            }

            // The backbuffer's alpha is whatever UI blending left there; a captured frame is always opaque.
            for (uint32_t x = 0; x < width; ++x)
            {
                pDestinationRow[static_cast<size_t>(x) * 4 + 3] = 255;
            }
        }

        std::scoped_lock lock(g_screenshotMutex);

        if (g_screenshotCaptures.size() >= ScreenshotCaptureLimit)
        {
            g_screenshotCaptures.erase(g_screenshotCaptures.begin());
        }

        g_screenshotCaptures.push_back(std::move(capture));
    }

    void captureBegin(uint32_t, uint32_t, uint32_t, bgfx::TextureFormat::Enum, bool) override
    {
    }

    void captureEnd() override
    {
    }

    void captureFrame(const void *, uint32_t) override
    {
    }
};

BgfxContext::BgfxContext()
    : m_isInitialized(false)
    , m_verticalSync(false)
    , m_maxAnisotropy(1)
    , m_rendererType(bgfx::RendererType::Noop)
    , m_pCallback(std::make_unique<Callback>())
{
}

BgfxContext::~BgfxContext()
{
    shutdown();
}

uint32_t bgfxResetFlags(bool verticalSync, uint8_t maxAnisotropy)
{
    uint32_t flags = BGFX_RESET_NONE;

    // Anisotropic samplers filter up to this level (the device maximum clamps it); without the flag they are trilinear.
    if (maxAnisotropy > 1)
    {
        flags |= BGFX_RESET_MAXANISOTROPY | BGFX_RESET_MAXANISOTROPY_LEVEL(maxAnisotropy);
    }

    if (verticalSync)
    {
        flags |= BGFX_RESET_VSYNC;
    }

    return flags;
}

bool BgfxContext::initialize(
    SDL_Window *pWindow, int windowWidth, int windowHeight, bool verticalSync, uint8_t maxAnisotropy)
{
    shutdown();

    bgfx::Init init = {};
    const char *pVideoDriver = SDL_GetCurrentVideoDriver();
    const bool useNoopRenderer = (pVideoDriver != nullptr) && (SDL_strcmp(pVideoDriver, "dummy") == 0);

    init.type = selectRendererType(useNoopRenderer);
    init.vendorId = BGFX_PCI_ID_NONE;
    init.platformData = resolvePlatformData(pWindow);
#if defined(__linux__) && !defined(__ANDROID__)
    if (init.platformData.type == bgfx::NativeWindowHandleType::Wayland)
    {
        keepWaylandServerLoaded();
    }
#endif
#if defined(__APPLE__)
    if (!useNoopRenderer)
    {
        m_pMetalView = SDL_Metal_CreateView(pWindow);
        if (m_pMetalView == nullptr)
        {
            std::cerr << "SDL_Metal_CreateView failed: " << SDL_GetError() << '\n';
            return false;
        }
        init.platformData.nwh = SDL_Metal_GetLayer(m_pMetalView);
    }
#endif
    init.resolution.width = static_cast<uint32_t>(windowWidth);
    init.resolution.height = static_cast<uint32_t>(windowHeight);
    init.resolution.reset = bgfxResetFlags(verticalSync, maxAnisotropy);
    init.callback = m_pCallback.get();

    if (!bgfx::init(init))
    {
        std::cerr << "bgfx::init failed.\n";
#if defined(__APPLE__)
        SDL_Metal_DestroyView(m_pMetalView);
        m_pMetalView = nullptr;
#endif
        return false;
    }

    g_bgfxInitialized = true;
    m_isInitialized = true;
    m_verticalSync = verticalSync;
    m_maxAnisotropy = maxAnisotropy;
    m_rendererType = bgfx::getRendererType();

    bgfx::setDebug(BGFX_DEBUG_NONE);
    bgfx::setViewClear(0, BGFX_CLEAR_COLOR | BGFX_CLEAR_DEPTH, 0x000000ff, 1.0f, 0);

    return true;
}

void BgfxContext::resize(SDL_Window *pWindow, int windowWidth, int windowHeight) const
{
    if (!m_isInitialized || windowWidth <= 0 || windowHeight <= 0)
    {
        return;
    }

#if defined(__ANDROID__)
    // Foreground transitions can replace the native surface without resizing it.
    bgfx::setPlatformData(resolvePlatformData(pWindow));
#else
    static_cast<void>(pWindow);
#endif

    bgfx::reset(
        static_cast<uint32_t>(windowWidth),
        static_cast<uint32_t>(windowHeight),
        bgfxResetFlags(m_verticalSync, m_maxAnisotropy));
}

void BgfxContext::shutdown()
{
    if (!m_isInitialized)
    {
        return;
    }

    bgfx::shutdown();
#if defined(__APPLE__)
    if (m_pMetalView != nullptr)
    {
        SDL_Metal_DestroyView(m_pMetalView);
        m_pMetalView = nullptr;
    }
#endif
    m_isInitialized = false;
    m_verticalSync = false;
    m_maxAnisotropy = 1;
    m_rendererType = bgfx::RendererType::Noop;
    g_bgfxInitialized = false;
}

bool BgfxContext::isInitialized() const
{
    return m_isInitialized;
}

bool BgfxContext::isBgfxInitialized()
{
    return g_bgfxInitialized;
}

bgfx::RendererType::Enum BgfxContext::getRendererType() const
{
    return m_rendererType;
}

std::optional<BgfxContext::ScreenshotCapture> BgfxContext::consumeScreenshot(const std::string &token)
{
    std::scoped_lock lock(g_screenshotMutex);

    const auto found = std::find_if(g_screenshotCaptures.begin(), g_screenshotCaptures.end(),
        [&token](const ScreenshotCapture &capture) { return capture.token == token; });

    if (found == g_screenshotCaptures.end())
    {
        return std::nullopt;
    }

    std::optional<ScreenshotCapture> capture = std::move(*found);
    g_screenshotCaptures.erase(found);
    return capture;
}

bgfx::PlatformData BgfxContext::resolvePlatformData(SDL_Window *pWindow)
{
    bgfx::PlatformData platformData = {};

    if (pWindow == nullptr)
    {
        return platformData;
    }

    const SDL_PropertiesID windowProperties = SDL_GetWindowProperties(pWindow);

    if (windowProperties == 0)
    {
        return platformData;
    }

#if defined(SDL_PROP_WINDOW_ANDROID_WINDOW_POINTER)
    void *pAndroidWindow = SDL_GetPointerProperty(windowProperties, SDL_PROP_WINDOW_ANDROID_WINDOW_POINTER, nullptr);

    if (pAndroidWindow != nullptr)
    {
        platformData.nwh = pAndroidWindow;
        platformData.type = bgfx::NativeWindowHandleType::Default;
        return platformData;
    }
#endif

    void *pWaylandDisplay = SDL_GetPointerProperty(windowProperties, SDL_PROP_WINDOW_WAYLAND_DISPLAY_POINTER, nullptr);
    void *pWaylandSurface = SDL_GetPointerProperty(windowProperties, SDL_PROP_WINDOW_WAYLAND_SURFACE_POINTER, nullptr);

    if (pWaylandDisplay != nullptr && pWaylandSurface != nullptr)
    {
        platformData.ndt = pWaylandDisplay;
        platformData.nwh = pWaylandSurface;
        platformData.type = bgfx::NativeWindowHandleType::Wayland;
        return platformData;
    }

    void *pX11Display = SDL_GetPointerProperty(windowProperties, SDL_PROP_WINDOW_X11_DISPLAY_POINTER, nullptr);
    const Sint64 x11WindowNumber = SDL_GetNumberProperty(windowProperties, SDL_PROP_WINDOW_X11_WINDOW_NUMBER, 0);

    if (pX11Display != nullptr && x11WindowNumber != 0)
    {
        platformData.ndt = pX11Display;
        platformData.nwh = reinterpret_cast<void *>(static_cast<uintptr_t>(x11WindowNumber));
        platformData.type = bgfx::NativeWindowHandleType::Default;
        return platformData;
    }

    void *pWin32Handle = SDL_GetPointerProperty(windowProperties, SDL_PROP_WINDOW_WIN32_HWND_POINTER, nullptr);

    if (pWin32Handle != nullptr)
    {
        platformData.nwh = pWin32Handle;
        platformData.type = bgfx::NativeWindowHandleType::Default;
        return platformData;
    }

    void *pCocoaWindow = SDL_GetPointerProperty(windowProperties, SDL_PROP_WINDOW_COCOA_WINDOW_POINTER, nullptr);

    if (pCocoaWindow != nullptr)
    {
        platformData.nwh = pCocoaWindow;
        platformData.type = bgfx::NativeWindowHandleType::Default;
        return platformData;
    }

    return platformData;
}
}
