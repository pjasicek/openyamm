/* Small software rasteriser for clip pictures: back faces culled like the game, textures by nearest texel, three lights. gcc -O3 -march=native -shared -fPIC -o work/quick.so scripts/quick.c -lm
   p: T*9 screen x, y, depth (small = near); n: T*9 normals in view space (x right, y down, z away); uv: T*6 (row 0 top); tid: texture of a triangle or -1 (col); tex: list of N*N*3 bytes; glow per triangle */
#include <math.h>
void raster(int T, const float *p, const float *n, const float *uv, const int *tid, const float *col, const float *glow, const unsigned char **tex, const int *ts, int W, int H, float *z, float *out, int *id)
{
    for (int t = 0; t < T; t++)
    {
        const float *a = p + t * 9, *b = a + 3, *c = a + 6; float d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (d >= -1e-9f) continue;       /* culled */
        int x0 = (int)fmaxf(0, floorf(fminf(a[0], fminf(b[0], c[0])))), x1 = (int)fminf(W - 1, ceilf(fmaxf(a[0], fmaxf(b[0], c[0])))), y0 = (int)fmaxf(0, floorf(fminf(a[1], fminf(b[1], c[1])))), y1 = (int)fminf(H - 1, ceilf(fmaxf(a[1], fmaxf(b[1], c[1]))));
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++)
        {
            float px = x + .5f, py = y + .5f, u = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d, v = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d, w = 1 - u - v; if (u < 0 || v < 0 || w < 0) continue;
            float q = w * a[2] + u * b[2] + v * c[2]; int k = y * W + x; if (q >= z[k]) continue; z[k] = q; id[k] = t;
            const float *m = n + t * 9; float N[3]; for (int i = 0; i < 3; i++) N[i] = w * m[i] + u * m[3 + i] + v * m[6 + i]; float l = 1 / (sqrtf(N[0] * N[0] + N[1] * N[1] + N[2] * N[2]) + 1e-9f);
            float k1 = fmaxf(0, (-.45f * N[0] - .62f * N[1] - .64f * N[2]) * l), k2 = fmaxf(0, (.75f * N[0] - .1f * N[1] - .65f * N[2]) * l), L = .34f + .85f * k1 + .28f * k2 + .10f * fmaxf(0, -N[1] * l), C[3];
            if (tid[t] >= 0) { int S = ts[tid[t]]; const float *e = uv + t * 6; float U = w * e[0] + u * e[2] + v * e[4], Vv = w * e[1] + u * e[3] + v * e[5]; int i = (int)floorf(U * S), j = (int)floorf(Vv * S); i = i < 0 ? 0 : i >= S ? S - 1 : i; j = j < 0 ? 0 : j >= S ? S - 1 : j; const unsigned char *g = tex[tid[t]] + (j * S + i) * 3; for (int h = 0; h < 3; h++) { C[h] = g[h] / 255.f; C[h] *= C[h]; } }
            else for (int h = 0; h < 3; h++) C[h] = col[t * 3 + h];
            for (int h = 0; h < 3; h++) out[k * 3 + h] = C[h] * (glow[t] > 0 ? 1 : L);
        }
    }
}
