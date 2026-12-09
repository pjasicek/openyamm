#include "engine/CrashHandler.h"

#if defined(_WIN32)
#include <windows.h>
#include <dbghelp.h>

#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cwchar>
#include <string>
#endif

namespace OpenYAMM::Engine
{
#if defined(_WIN32)
namespace
{
using MiniDumpWriteDumpFunction = BOOL(WINAPI *)(HANDLE, DWORD, HANDLE, MINIDUMP_TYPE,
    PMINIDUMP_EXCEPTION_INFORMATION, PMINIDUMP_USER_STREAM_INFORMATION, PMINIDUMP_CALLBACK_INFORMATION);

constexpr const wchar_t *DumpFileName = L"openyamm-crash.dmp";
constexpr int MaxStackFrames = 32;
// How long a crashing thread waits for the report before the process ends anyway.
constexpr DWORD ReportTimeoutMs = 10000;

// Set up at install. While a crash is reported nothing here allocates.
struct CrashHandlerState
{
    HANDLE logFile = INVALID_HANDLE_VALUE;
    std::wstring dumpPath;
    MiniDumpWriteDumpFunction pWriteDump = nullptr;
    LPTOP_LEVEL_EXCEPTION_FILTER pPreviousFilter = nullptr;
    HANDLE reportDone = nullptr;
    volatile LONG reporting = 0;
    volatile DWORD reporterThreadId = 0;
};

CrashHandlerState &crashHandlerState()
{
    static CrashHandlerState state;
    return state;
}

// What the reporting thread needs to know about the crashed one.
struct CrashReport
{
    EXCEPTION_POINTERS *pException = nullptr;
    DWORD threadId = 0;
    DWORD64 stackBase = 0;
    DWORD64 stackLimit = 0;
};

void appendToLog(const char *pFormat, ...)
{
    const CrashHandlerState &state = crashHandlerState();
    char line[640] = {};
    va_list arguments;
    va_start(arguments, pFormat);
    const int length = std::vsnprintf(line, sizeof(line), pFormat, arguments);
    va_end(arguments);

    if (length <= 0)
    {
        return;
    }

    const DWORD size = length < int(sizeof(line)) ? DWORD(length) : DWORD(sizeof(line) - 1);
    DWORD written = 0;
    WriteFile(state.logFile, line, size, &written, nullptr);
}

const char *exceptionName(DWORD code)
{
    switch (code)
    {
    case EXCEPTION_ACCESS_VIOLATION:
        return "access violation";
    case EXCEPTION_STACK_OVERFLOW:
        return "stack overflow";
    case EXCEPTION_ILLEGAL_INSTRUCTION:
        return "illegal instruction";
    case EXCEPTION_PRIV_INSTRUCTION:
        return "privileged instruction";
    case EXCEPTION_INT_DIVIDE_BY_ZERO:
        return "integer divide by zero";
    case EXCEPTION_IN_PAGE_ERROR:
        return "in-page error";
    case EXCEPTION_BREAKPOINT:
        return "breakpoint";
    case EXCEPTION_DATATYPE_MISALIGNMENT:
        return "misaligned data";
    case 0xC0000374:
        return "heap corruption";
    case 0xC0000409:
        return "stack buffer overrun";
    default:
        return "exception";
    }
}

// The module's file name, without its folder (which can hold the player's user name), and the offset in it.
void describeAddress(DWORD64 address, char *pModuleName, size_t moduleNameSize, DWORD64 &offset)
{
    HMODULE module = nullptr;
    wchar_t path[MAX_PATH] = {};

    if (address == 0
        || !GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
            reinterpret_cast<LPCWSTR>(address), &module)
        || GetModuleFileNameW(module, path, MAX_PATH) == 0)
    {
        std::snprintf(pModuleName, moduleNameSize, "?");
        offset = address;
        return;
    }

    const wchar_t *pName = path;

    for (const wchar_t *pCharacter = path; *pCharacter != L'\0'; ++pCharacter)
    {
        if (*pCharacter == L'\\' || *pCharacter == L'/')
        {
            pName = pCharacter + 1;
        }
    }

    if (WideCharToMultiByte(CP_UTF8, 0, pName, -1, pModuleName, int(moduleNameSize), nullptr, nullptr) == 0)
    {
        std::snprintf(pModuleName, moduleNameSize, "?");
    }

    offset = address - reinterpret_cast<DWORD64>(module);
}

void appendFrame(int index, DWORD64 address)
{
    char moduleName[MAX_PATH] = {};
    DWORD64 offset = 0;
    describeAddress(address, moduleName, sizeof(moduleName), offset);
    appendToLog("  #%d %s+0x%llx\n", index, moduleName, (unsigned long long)offset);
}

bool insideStack(const CrashReport &report, DWORD64 address)
{
    return address >= report.stackLimit && address + sizeof(DWORD64) <= report.stackBase;
}

// Walks the crashed thread's stack with the x64 unwind tables; stops at the first frame that leaves the stack.
void appendCallStack(const CrashReport &report)
{
#if defined(__x86_64__) || defined(_M_X64)
    CONTEXT context = *report.pException->ContextRecord;
    appendToLog("Crash call stack (resolve with the same release's openyamm.exe):\n");

    for (int frame = 0; frame < MaxStackFrames && context.Rip != 0; ++frame)
    {
        appendFrame(frame, context.Rip);

        if (!insideStack(report, context.Rsp))
        {
            break;
        }

        DWORD64 imageBase = 0;
        PRUNTIME_FUNCTION pFunction = RtlLookupFunctionEntry(context.Rip, &imageBase, nullptr);

        if (pFunction == nullptr)
        {
            // A leaf function: the return address is on top of the stack.
            context.Rip = *reinterpret_cast<const DWORD64 *>(context.Rsp);
            context.Rsp += sizeof(DWORD64);
            continue;
        }

        void *pHandlerData = nullptr;
        DWORD64 establisherFrame = 0;
        RtlVirtualUnwind(UNW_FLAG_NHANDLER, imageBase, context.Rip, pFunction, &context, &pHandlerData,
            &establisherFrame, nullptr);
    }
#else
    (void)report;
#endif
}

void writeDump(const CrashReport &report)
{
    const CrashHandlerState &state = crashHandlerState();

    if (state.pWriteDump == nullptr)
    {
        return;
    }

    const HANDLE dumpFile = CreateFileW(
        state.dumpPath.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);

    if (dumpFile == INVALID_HANDLE_VALUE)
    {
        appendToLog("Crash dump not written: cannot create the file (error %lu)\n", GetLastError());
        return;
    }

    MINIDUMP_EXCEPTION_INFORMATION exceptionInformation = {};
    exceptionInformation.ThreadId = report.threadId;
    exceptionInformation.ExceptionPointers = report.pException;
    exceptionInformation.ClientPointers = FALSE;
    const MINIDUMP_TYPE type =
        MINIDUMP_TYPE(MiniDumpNormal | MiniDumpWithThreadInfo | MiniDumpWithUnloadedModules);

    if (state.pWriteDump(GetCurrentProcess(), GetCurrentProcessId(), dumpFile, type, &exceptionInformation, nullptr,
            nullptr))
    {
        appendToLog("Crash dump written: openyamm-crash.dmp (in the folder of this log)\n");
    }
    else
    {
        appendToLog("Crash dump not written (error %lu)\n", GetLastError());
    }

    CloseHandle(dumpFile);
}

DWORD WINAPI writeCrashReport(void *pParameter)
{
    const CrashReport &report = *static_cast<const CrashReport *>(pParameter);
    const EXCEPTION_RECORD &record = *report.pException->ExceptionRecord;
    char moduleName[MAX_PATH] = {};
    DWORD64 offset = 0;
    describeAddress(reinterpret_cast<DWORD64>(record.ExceptionAddress), moduleName, sizeof(moduleName), offset);

    appendToLog("\nCrash: %s 0x%08lX at %s+0x%llx (thread %lu)\n", exceptionName(record.ExceptionCode),
        record.ExceptionCode, moduleName, (unsigned long long)offset, report.threadId);

    if (record.ExceptionCode == EXCEPTION_ACCESS_VIOLATION && record.NumberParameters >= 2)
    {
        const ULONG_PTR operation = record.ExceptionInformation[0];
        const char *pOperation = operation == 0 ? "reading" : operation == 1 ? "writing" : "executing";
        appendToLog("Crash: %s address 0x%llx\n", pOperation, (unsigned long long)record.ExceptionInformation[1]);
    }

    appendCallStack(report);
    writeDump(report);
    return 0;
}

LONG WINAPI crashFilter(EXCEPTION_POINTERS *pException)
{
    CrashHandlerState &state = crashHandlerState();

    // The filter that was there first decides first. MinGW's resumes a C++ throw that reaches it, so an uncaught
    // exception still ends in std::terminate, and raises signals that have handlers. Only what it lets through is a
    // crash.
    if (state.pPreviousFilter != nullptr)
    {
        const LONG action = state.pPreviousFilter(pException);

        if (action != EXCEPTION_CONTINUE_SEARCH)
        {
            return action;
        }
    }

    if (InterlockedCompareExchange(&state.reporting, 1, 0) != 0)
    {
        // Another thread is reporting a crash: let it finish before this one ends the process.
        if (GetCurrentThreadId() != state.reporterThreadId)
        {
            WaitForSingleObject(state.reportDone, ReportTimeoutMs);
        }

        return EXCEPTION_CONTINUE_SEARCH;
    }

    CrashReport report;
    report.pException = pException;
    report.threadId = GetCurrentThreadId();
    const NT_TIB *pThreadBlock = reinterpret_cast<const NT_TIB *>(NtCurrentTeb());
    report.stackBase = reinterpret_cast<DWORD64>(pThreadBlock->StackBase);
    report.stackLimit = reinterpret_cast<DWORD64>(pThreadBlock->StackLimit);

    // Reported from a fresh thread: after a stack overflow this thread has almost no stack left.
    DWORD reporterThreadId = 0;
    const HANDLE reporter =
        CreateThread(nullptr, 256 * 1024, writeCrashReport, &report, CREATE_SUSPENDED, &reporterThreadId);

    if (reporter != nullptr)
    {
        state.reporterThreadId = reporterThreadId;
        ResumeThread(reporter);
        WaitForSingleObject(reporter, ReportTimeoutMs);
        CloseHandle(reporter);
    }
    else
    {
        writeCrashReport(&report);
    }

    SetEvent(state.reportDone);
    return EXCEPTION_CONTINUE_SEARCH;
}
}

void installCrashHandler(const std::filesystem::path &logPath)
{
    CrashHandlerState &state = crashHandlerState();

    if (state.logFile != INVALID_HANDLE_VALUE)
    {
        return;
    }

    std::error_code error;
    const std::filesystem::path absoluteLogPath = std::filesystem::absolute(logPath, error);

    if (error)
    {
        return;
    }

    // A second handle that only appends: the report goes after whatever the log holds when the game crashes.
    state.logFile = CreateFileW(absoluteLogPath.c_str(), FILE_APPEND_DATA,
        FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, nullptr, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, nullptr);

    if (state.logFile == INVALID_HANDLE_VALUE)
    {
        return;
    }

    state.dumpPath = (absoluteLogPath.parent_path() / DumpFileName).wstring();
    state.reportDone = CreateEventW(nullptr, TRUE, FALSE, nullptr);

    // Loaded now, not while the process is crashing; only from the system folder.
    if (const HMODULE dbghelp = LoadLibraryExW(L"dbghelp.dll", nullptr, LOAD_LIBRARY_SEARCH_SYSTEM32))
    {
        state.pWriteDump =
            reinterpret_cast<MiniDumpWriteDumpFunction>(GetProcAddress(dbghelp, "MiniDumpWriteDump"));
    }

    state.pPreviousFilter = SetUnhandledExceptionFilter(crashFilter);
}
#else
void installCrashHandler(const std::filesystem::path &)
{
}
#endif
}
