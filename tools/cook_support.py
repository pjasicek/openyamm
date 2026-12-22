"""What the cook tools share between Linux, macOS and Windows: a lock file and the reading of a cooker's exit."""
import os
import subprocess
import time

# NTSTATUS exit codes of a Windows program that never reached main().
MISSING_DLL = 0xC0000135
MISSING_ENTRY_POINT = 0xC0000139


class FileLock:
    """One holder of the lock file at a time, across processes; a holder that dies releases it. The file stays."""

    def __init__(self, path):
        self.path = path

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.handle = open(self.path, "a+b")
        try:
            lock(self.handle)
        except BaseException:
            self.handle.close()
            raise
        return self

    def __exit__(self, *_):
        try:
            unlock(self.handle)
        finally:
            self.handle.close()


if os.name == "nt":
    import msvcrt

    def lock(handle):
        # LK_LOCK gives up after ten seconds; a cook may hold the lock for minutes.
        while True:
            handle.seek(0)
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                return
            except PermissionError:
                time.sleep(0.2)

    def unlock(handle):
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
else:
    import fcntl

    def lock(handle):
        fcntl.flock(handle, fcntl.LOCK_EX)

    def unlock(handle):
        fcntl.flock(handle, fcntl.LOCK_UN)


def exit_problem(cooker, code):
    """Why the cooker ended with this exit status, or "" when it ended normally."""
    if code == 0:
        return ""
    status = code & 0xFFFFFFFF
    if status in (MISSING_DLL, MISSING_ENTRY_POINT):
        return (f"{cooker} could not start (0x{status:08X}): Windows found no matching runtime DLL "
                "(libstdc++-6.dll, libgcc_s_seh-1.dll, libwinpthread-1.dll). Run the tool from the MSYS2 UCRT64 shell "
                "that built the cooker, or put that toolchain's folder (C:\\msys64\\ucrt64\\bin) first in PATH")
    if code < 0 and os.name != "nt":
        return f"{cooker} was stopped by signal {-code}"
    return f"{cooker} exited with status {code}" + (f" (0x{status:08X})" if status >= 0x80000000 else "")


def check_cooker_starts(cooker):
    """Refuse a cooker that cannot start at all (Windows without its runtime DLLs), before any work is planned."""
    code = subprocess.run([str(cooker)], capture_output=True).returncode
    if code & 0xFFFFFFFF in (MISSING_DLL, MISSING_ENTRY_POINT):
        raise SystemExit(exit_problem(cooker, code))


def cook_failure(message, cooker, code):
    """`message` with the cooker's own exit problem, when it had one."""
    problem = exit_problem(cooker, code)
    return f"{message}: {problem}" if problem else message
