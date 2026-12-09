#!/usr/bin/env python3
"""Names the functions of a Windows crash report in an openyamm.log.

A crash on Windows appends lines like "  #3 openyamm.exe+0x1a2b3c" to the log (engine/CrashHandler.cpp). The release
executable has no debug info, but its symbol table is kept, so each offset resolves to the function that holds it.
Use the openyamm.exe of the same release as the log (app/<version>/openyamm.exe in the Windows package).

    tools/resolve_crash_stack.py <openyamm.exe> <openyamm.log>
"""

import bisect
import re
import subprocess
import sys

MINGW_PREFIX = "x86_64-w64-mingw32-"
FRAME = re.compile(r"(#\d+ |at )([^\s+]+)\+0x([0-9a-fA-F]+)")


def image_base(executable):
    output = subprocess.run([MINGW_PREFIX + "objdump", "-p", executable], check=True, capture_output=True,
                            text=True).stdout
    match = re.search(r"^ImageBase\s+([0-9a-fA-F]+)", output, re.MULTILINE)
    if not match:
        sys.exit(f"{executable}: no ImageBase in the PE header")
    return int(match.group(1), 16)


def function_symbols(executable):
    output = subprocess.run([MINGW_PREFIX + "nm", "-C", "--defined-only", executable], check=True,
                            capture_output=True, text=True).stdout
    symbols = []
    for line in output.splitlines():
        parts = line.split(" ", 2)
        if len(parts) == 3 and parts[1] in ("T", "t"):
            symbols.append((int(parts[0], 16), parts[2]))
    if not symbols:
        sys.exit(f"{executable}: no function symbols (a stripped build cannot be resolved)")
    symbols.sort()
    return symbols


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    executable, log = sys.argv[1], sys.argv[2]
    module = executable.replace("\\", "/").rsplit("/", 1)[-1].lower()
    base = image_base(executable)
    symbols = function_symbols(executable)
    addresses = [address for address, _ in symbols]

    with open(log, encoding="utf-8", errors="replace") as file:
        for line in file:
            line = line.rstrip("\n")
            if not line.startswith(("Crash", "  #")):
                continue
            match = FRAME.search(line)
            if match and match.group(2).lower() == module:
                address = base + int(match.group(3), 16)
                index = bisect.bisect_right(addresses, address) - 1
                if index >= 0:
                    start, name = symbols[index]
                    line += f"  {name}+0x{address - start:x}"
            print(line)


if __name__ == "__main__":
    main()
