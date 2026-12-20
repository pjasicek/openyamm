#include "game/app/GameRestart.h"

#include <SDL3/SDL_process.h>
#include <SDL3/SDL_properties.h>

#include <filesystem>
#include <fstream>
#include <iterator>
#include <vector>

#if defined(_WIN32)
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <shellapi.h>
#endif

namespace OpenYAMM::Game
{
namespace
{
#if defined(_WIN32)
std::string utf8(const wchar_t *pText)
{
    const int size = WideCharToMultiByte(CP_UTF8, 0, pText, -1, nullptr, 0, nullptr, nullptr);

    if (size <= 1)
    {
        return {};
    }

    std::string text(size_t(size - 1), '\0');
    WideCharToMultiByte(CP_UTF8, 0, pText, -1, text.data(), size, nullptr, nullptr);
    return text;
}
#endif

// The executable and its arguments as this process was started; empty when they cannot be read.
std::vector<std::string> ownCommandLine()
{
    std::vector<std::string> arguments;
#if defined(_WIN32)
    wchar_t path[MAX_PATH * 4] = {};
    const DWORD length = GetModuleFileNameW(nullptr, path, DWORD(std::size(path)));

    if (length == 0 || length >= std::size(path))
    {
        return {};
    }

    arguments.push_back(utf8(path));
    int count = 0;
    LPWSTR *pArguments = CommandLineToArgvW(GetCommandLineW(), &count);

    for (int index = 1; pArguments != nullptr && index < count; ++index)
    {
        arguments.push_back(utf8(pArguments[index]));
    }

    LocalFree(pArguments);
#elif defined(__linux__) && !defined(__ANDROID__)
    std::error_code error;
    const std::filesystem::path executable = std::filesystem::read_symlink("/proc/self/exe", error);

    if (error)
    {
        return {};
    }

    arguments.push_back(executable.string());
    std::ifstream file("/proc/self/cmdline", std::ios::binary);
    const std::string text((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    size_t start = text.find('\0');

    // The first is the name it was started by; the executable's own path replaces it.
    while (start != std::string::npos && start + 1 < text.size())
    {
        const size_t end = text.find('\0', start + 1);
        arguments.push_back(text.substr(start + 1, end == std::string::npos ? std::string::npos : end - start - 1));
        start = end;
    }
#endif
    return arguments;
}
}

bool startGameAgain(std::string &errorMessage)
{
    const std::vector<std::string> arguments = ownCommandLine();

    if (arguments.empty())
    {
        errorMessage = "this platform does not tell the game how it was started";
        return false;
    }

    std::vector<const char *> pointers;

    for (const std::string &argument : arguments)
    {
        pointers.push_back(argument.c_str());
    }

    pointers.push_back(nullptr);
    const SDL_PropertiesID properties = SDL_CreateProperties();
    SDL_SetPointerProperty(properties, SDL_PROP_PROCESS_CREATE_ARGS_POINTER, pointers.data());
#if defined(_WIN32)
    // A Windows GUI program usually has no standard handles, and duplicating them fails.
    SDL_SetNumberProperty(properties, SDL_PROP_PROCESS_CREATE_STDIN_NUMBER, SDL_PROCESS_STDIO_NULL);
    SDL_SetNumberProperty(properties, SDL_PROP_PROCESS_CREATE_STDOUT_NUMBER, SDL_PROCESS_STDIO_NULL);
    SDL_SetNumberProperty(properties, SDL_PROP_PROCESS_CREATE_STDERR_NUMBER, SDL_PROCESS_STDIO_NULL);
#else
    SDL_SetNumberProperty(properties, SDL_PROP_PROCESS_CREATE_STDOUT_NUMBER, SDL_PROCESS_STDIO_INHERITED);
    SDL_SetNumberProperty(properties, SDL_PROP_PROCESS_CREATE_STDERR_NUMBER, SDL_PROCESS_STDIO_INHERITED);
#endif
    SDL_SetBooleanProperty(properties, SDL_PROP_PROCESS_CREATE_BACKGROUND_BOOLEAN, true);
    SDL_Process *pProcess = SDL_CreateProcessWithProperties(properties);
    SDL_DestroyProperties(properties);

    if (pProcess == nullptr)
    {
        errorMessage = "cannot start " + arguments.front() + ": " + SDL_GetError();
        return false;
    }

    SDL_DestroyProcess(pProcess);
    return true;
}
}
