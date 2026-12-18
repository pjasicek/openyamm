// Review only. Interpolate depth and clay luminance in camera space.
#include <algorithm>
#include <cmath>

struct Point
{
    float x, y, d, light;
};

extern "C" void drawClay(int w, int h, float *image, float *depth, int count, const Point *points)
{
    for (int i = 0; i < count; ++i)
    {
        const Point &a = points[3*i], &b = points[3*i+1], &c = points[3*i+2];
        const float det = (b.x-a.x)*(c.y-a.y) - (b.y-a.y)*(c.x-a.x);
        if (det >= -1e-7f)
            continue;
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
                    continue;
                const float d = a.d+(b.d-a.d)*u+(c.d-a.d)*v;
                const int k = y*w+x;
                if (depth[k] <= d)
                    continue;
                depth[k] = d;
                image[k] = a.light+(b.light-a.light)*u+(c.light-a.light)*v;
            }
        }
    }
}
