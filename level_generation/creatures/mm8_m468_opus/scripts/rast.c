// Small z-buffer rasteriser for clay and colour checks (rast.py). gcc -O3 -shared -fPIC -o rast.so rast.c -lm
#include <math.h>
#include <string.h>
#include <stdint.h>
// p: screen x, y and depth per vertex (depth: smaller is nearer); f: triangles; writes nearest depth, triangle index and barycentrics
void rast(const float *p, const int32_t *f, int nf, int W, int H, float *zb, int32_t *id, float *bc)
{
    for (int i = 0; i < W * H; i++) { zb[i] = 1e30f; id[i] = -1; }
    for (int t = 0; t < nf; t++)
    {
        const float *a = p + 3 * f[3*t], *b = p + 3 * f[3*t+1], *c = p + 3 * f[3*t+2];
        float ar = (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1]);
        if (fabsf(ar) < 1e-9f || !(a[2] > -1e20f && b[2] > -1e20f && c[2] > -1e20f)) continue;
        float x0 = fminf(a[0], fminf(b[0], c[0])), x1 = fmaxf(a[0], fmaxf(b[0], c[0])), y0 = fminf(a[1], fminf(b[1], c[1])), y1 = fmaxf(a[1], fmaxf(b[1], c[1]));
        int ix0 = (int)fmaxf(0, ceilf(x0 - .5f)), ix1 = (int)fminf(W - 1, floorf(x1 - .5f)), iy0 = (int)fmaxf(0, ceilf(y0 - .5f)), iy1 = (int)fminf(H - 1, floorf(y1 - .5f));
        for (int y = iy0; y <= iy1; y++) for (int x = ix0; x <= ix1; x++)
        {
            float px = x + .5f, py = y + .5f;
            float u = ((b[0]-px)*(c[1]-py) - (c[0]-px)*(b[1]-py)) / ar, v = ((c[0]-px)*(a[1]-py) - (a[0]-px)*(c[1]-py)) / ar, w = 1 - u - v;
            if (u < -1e-5f || v < -1e-5f || w < -1e-5f) continue;
            float z = u*a[2] + v*b[2] + w*c[2]; int k = y * W + x;
            if (z < zb[k]) { zb[k] = z; id[k] = t; bc[3*k] = u; bc[3*k+1] = v; bc[3*k+2] = w; }
        }
    }
}
