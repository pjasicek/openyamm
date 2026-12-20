#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TMPDIR="$s/../work"
run_blender() {
    "$root/tools/heavy.sh" 16 timeout -k 15s 10m /snap/bin/blender --background --factory-startup --threads 4 \
        --python-exit-code 1 --python "$s/$1.py" -- "${@:2}"
}
mkdir -p "$TMPDIR" "$s/../review"
if [[ ${1:-} == stage4 ]]; then
    shift
    exec bash "$s/stage4.sh" "$@"
fi
if [[ ${1:-} == stage3 ]]; then
    shift
    exec bash "$s/stage3.sh" "$@"
fi
if [[ ${1:-} == stage2 ]]; then
    shift
    exec bash "$s/stage2.sh" "$@"
fi
if [[ $# -gt 0 ]]; then
    run_blender "$@"
    exit
fi
# The generation tree only keeps scripts in version control. Build the small review raster here.
g++ -O3 -std=c++20 -shared -fPIC -x c++ - -o "$s/../work/clay.so" <<'CPP'
// Review only. Interpolate depth and clay luminance in camera space.
#include <algorithm>
#include <cmath>

struct Point
{
    float x, y, d, light;
};

extern "C" void drawClay(int w, int h, float *pImage, float *pDepth, int count, const Point *pPoints)
{
    for (int i = 0; i < count; ++i)
    {
        const Point &a = pPoints[3*i], &b = pPoints[3*i+1], &c = pPoints[3*i+2];
        const float det = (b.x-a.x)*(c.y-a.y) - (b.y-a.y)*(c.x-a.x);
        if (det >= -1e-7f)
        {
            continue;
        }
        const int x0 = std::max(0, int(std::min({a.x, b.x, c.x})));
        const int x1 = std::min(w-1, int(std::max({a.x, b.x, c.x})));
        const int y0 = std::max(0, int(std::min({a.y, b.y, c.y})));
        const int y1 = std::min(h-1, int(std::max({a.y, b.y, c.y})));
        for (int y = y0; y <= y1; ++y)
        {
            for (int x = x0; x <= x1; ++x)
            {
                const float dx = x+.5f-a.x, dy = y+.5f-a.y;
                const float u = (dx*(c.y-a.y)-dy*(c.x-a.x))/det;
                const float v = ((b.x-a.x)*dy-(b.y-a.y)*dx)/det;
                if (u < 0 || v < 0 || u+v > 1)
                {
                    continue;
                }
                const float d = a.d+(b.d-a.d)*u+(c.d-a.d)*v;
                const int k = y*w+x;
                if (pDepth[k] <= d)
                {
                    continue;
                }
                pDepth[k] = d;
                pImage[k] = a.light+(b.light-a.light)*u+(c.light-a.light)*v;
            }
        }
    }
}
CPP
run_blender stage1
run_blender refine
run_blender trials
"$root/tools/heavy.sh" 4 python3 -B "$s/review.py"
