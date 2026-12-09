#pragma once

#include <filesystem>

namespace OpenYAMM::Engine
{
// Windows only, elsewhere it does nothing. On a crash (an exception no one handles: access violation, stack overflow,
// illegal instruction...) appends the exception, the faulting module and a short call stack as module+offset lines to
// the log file, and writes a minidump next to it. The process then ends as it would have without the handler.
// Call once, after the log file is open.
void installCrashHandler(const std::filesystem::path &logPath);
}
