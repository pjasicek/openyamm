/* ras.c: depth and triangle number per pixel for back-culled triangles; x y in pixels, z greater = nearer. gcc -O2 -shared -fPIC */
#include <math.h>
void ras(int n, const double *t, const double *z, int w, int h, float *D, int *I)
{
    for (int k = 0; k < n; k++)
    {
        const double *a = t + 6 * k, *q = z + 3 * k; double e = (a[2] - a[0]) * (a[5] - a[1]) - (a[4] - a[0]) * (a[3] - a[1]);
        if (e <= 1e-9) continue;
        int x0 = (int)ceil(fmax(0, fmin(a[0], fmin(a[2], a[4])))), x1 = (int)floor(fmin(w - 1, fmax(a[0], fmax(a[2], a[4])))), y0 = (int)ceil(fmax(0, fmin(a[1], fmin(a[3], a[5])))), y1 = (int)floor(fmin(h - 1, fmax(a[1], fmax(a[3], a[5]))));
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++)
        {
            double u = ((x - a[0]) * (a[5] - a[1]) - (a[4] - a[0]) * (y - a[1])) / e, v = ((a[2] - a[0]) * (y - a[1]) - (x - a[0]) * (a[3] - a[1])) / e;
            if (u < 0 || v < 0 || u + v > 1) continue;
            float d = (float)(q[0] + u * (q[1] - q[0]) + v * (q[2] - q[0])); int i = y * w + x;
            if (d > D[i]) { D[i] = d; I[i] = k; }
        }
    }
}
