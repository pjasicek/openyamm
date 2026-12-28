/* Small rasteriser for the far levels: both faces where two is set, texture by the mip that fits the triangle, light on the stored normal as the game does. gcc -O3 -march=native -shared -fPIC -o work/far.so scripts/far.c -lm
   p T*9 screen x,y,depth (small = near), n T*9 view normals (x right, y down, z away), uv T*6 (row 0 top), mips: L levels of float rgb, sizes ts, glow the same */
#include <math.h>
void far_raster(int T, const float *p, const float *n, const float *uv, int two, int L, const float **tex, const float **glow, const int *ts, int W, int H, float *z, float *out, float *lit)
{
    for (int t = 0; t < T; t++)
    {
        const float *a = p + t * 9, *b = a + 3, *c = a + 6; float d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (fabsf(d) < 1e-9f || (!two && d > 0)) continue;
        const float *q = uv + t * 6; float ta = fabsf((q[2] - q[0]) * (q[5] - q[1]) - (q[4] - q[0]) * (q[3] - q[1])) * ts[0] * (float)ts[0]; int l = L ? (int)floorf(.5f * log2f(fmaxf(ta / fabsf(d), 1e-9f)) + .5f) : 0; l = l < 0 ? 0 : l >= L ? L - 1 : l;
        int x0 = (int)fmaxf(0, floorf(fminf(a[0], fminf(b[0], c[0])))), x1 = (int)fminf(W - 1, ceilf(fmaxf(a[0], fmaxf(b[0], c[0])))), y0 = (int)fmaxf(0, floorf(fminf(a[1], fminf(b[1], c[1])))), y1 = (int)fminf(H - 1, ceilf(fmaxf(a[1], fmaxf(b[1], c[1]))));
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++)
        {
            float px = x + .5f, py = y + .5f, u = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d, v = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d, w = 1 - u - v; if (u < 0 || v < 0 || w < 0) continue;
            float g = w * a[2] + u * b[2] + v * c[2]; int k = y * W + x; if (g >= z[k]) continue; z[k] = g; const float *m = n + t * 9; float N[3], s = 0; for (int i = 0; i < 3; i++) { N[i] = w * m[i] + u * m[3 + i] + v * m[6 + i]; s += N[i] * N[i]; } s = 1 / sqrtf(s + 1e-12f);
            float key = (-.45f * N[0] - .65f * N[1] - .6f * N[2]) * s / .993f, lt = .42f - .20f * N[1] * s + .85f * fmaxf(key, 0); float col[3] = {.5f, .5f, .5f}, gl[3] = {0, 0, 0};
            if (L) { int S = ts[l]; int ix = (int)((w * q[0] + u * q[2] + v * q[4]) * S), iy = (int)((w * q[1] + u * q[3] + v * q[5]) * S); ix = ix < 0 ? 0 : ix >= S ? S - 1 : ix; iy = iy < 0 ? 0 : iy >= S ? S - 1 : iy; for (int i = 0; i < 3; i++) { col[i] = tex[l][(iy * S + ix) * 3 + i]; if (glow) gl[i] = glow[l][(iy * S + ix) * 3 + i]; } }
            for (int i = 0; i < 3; i++) out[k * 3 + i] = col[i] * lt + gl[i] * 1.5f; lit[k] = 1;
        }
    }
}
