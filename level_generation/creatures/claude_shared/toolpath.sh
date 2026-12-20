# Sourced by a creature project's build scripts (scripts/rebuild.sh, scripts/build_runtime.sh), so that they run on
# any checkout and not only on our machine. It sets:
#
#   OY_BLENDER   Blender's binary: BLENDER=<path> from the environment, else `blender` on PATH, else
#                /snap/bin/blender when that exists. None of them: an error and a non-zero return.
#   oy_heavy     a function to put in front of a heavy step: `oy_heavy 16 <command...>` runs the command through
#                tools/heavy.sh with that cap (the memory guard of AGENTS.md "Heavy jobs and memory"), or directly.
#
# HEAVY chooses: unset, the guard runs when this machine can satisfy it (systemd-run, /proc/meminfo, and RAM of at
# least the cap plus heavy.sh's reserve, RESERVE_GB or 24 GB), else the command runs directly and one line says so;
# HEAVY=off never uses the guard; HEAVY=<cap GB> always uses it, with that cap instead of the script's.
#
#   . "$(dirname "$0")/../../claude_shared/toolpath.sh"
#   oy_heavy 16 "$OY_BLENDER" --background --python scripts/step.py
OY_TOOL_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)" || return 1

if [ -n "${BLENDER:-}" ]; then
    OY_BLENDER="$BLENDER"
elif command -v blender > /dev/null 2>&1; then
    OY_BLENDER="$(command -v blender)"
elif [ -x /snap/bin/blender ]; then
    OY_BLENDER=/snap/bin/blender
else
    echo "toolpath.sh: Blender not found: put \`blender\` on PATH or set BLENDER=<path to Blender 5.x>." >&2
    return 1
fi

if ! command -v "$OY_BLENDER" > /dev/null 2>&1; then
    echo "toolpath.sh: BLENDER=$OY_BLENDER is not a program." >&2
    return 1
fi

oy_heavy_said=
oy_heavy() {
    local cap="$1"
    shift
    case "${HEAVY:-}" in
        off)
            "$@"
            return
            ;;
        "")
            local total_gb=0
            if [ -r /proc/meminfo ]; then
                total_gb=$(( $(awk '$1 == "MemTotal:" {print $2}' /proc/meminfo) / 1048576 ))
            fi
            if ! command -v systemd-run > /dev/null 2>&1 || (( total_gb < cap + ${RESERVE_GB:-24} )); then
                if [ -z "$oy_heavy_said" ]; then
                    echo "toolpath.sh: running without tools/heavy.sh (it needs systemd-run and" \
                        "$(( cap + ${RESERVE_GB:-24} )) GB of RAM; HEAVY=<cap GB> forces it)." >&2
                    oy_heavy_said=1
                fi
                "$@"
                return
            fi
            ;;
        *[!0-9]*)
            echo "toolpath.sh: HEAVY is a cap in GB or 'off', not '$HEAVY'." >&2
            return 2
            ;;
        *)
            cap="$HEAVY"
            ;;
    esac
    "$OY_TOOL_ROOT/tools/heavy.sh" "$cap" "$@"
}
