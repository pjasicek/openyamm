// Small helpers for fast.py: a z-buffer rasteriser and nearest points on a triangle mesh. Built with gcc by fast.py.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f;
// tri: nt*3 vertices (x,y in pixels, z depth, smaller = nearer), nrm: nt*9, col: nt*3; img: H*W*3, z: H*W (initialised by the caller), id: H*W
void raster(int nt, const f *tri, const f *nrm, const f *col, int W, int H, f *z, f *img, int *id, const f *L, int cull)
{
    for (int t = 0; t < nt; t++)
    {
        const f *a = tri + 9 * t, *b = a + 3, *c = a + 6;
        f A = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        if (fabsf(A) < 1e-9f || (cull && A < 0)) continue;
        int x0 = (int)floorf(fminf(a[0], fminf(b[0], c[0]))), x1 = (int)ceilf(fmaxf(a[0], fmaxf(b[0], c[0])));
        int y0 = (int)floorf(fminf(a[1], fminf(b[1], c[1]))), y1 = (int)ceilf(fmaxf(a[1], fmaxf(b[1], c[1])));
        if (x0 < 0) x0 = 0;
        if (y0 < 0) y0 = 0;
        if (x1 > W - 1) x1 = W - 1;
        if (y1 > H - 1) y1 = H - 1;
        for (int y = y0; y <= y1; y++)
            for (int x = x0; x <= x1; x++)
            {
                f px = x + .5f, py = y + .5f;
                f u = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) / A, v = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) / A, w = 1 - u - v;
                if (u < 0 || v < 0 || w < 0) continue;
                f d = u * a[2] + v * b[2] + w * c[2];
                int k = y * W + x;
                if (d >= z[k]) continue;
                z[k] = d;
                id[k] = t;
                const f *n = nrm + 9 * t;
                f N[3], l = 0;
                for (int i = 0; i < 3; i++) { N[i] = u * n[i] + v * n[3 + i] + w * n[6 + i]; l += N[i] * N[i]; }
                l = 1 / sqrtf(l + 1e-12f);
                f s = A < 0 ? -1.f : 1.f, k1 = 0, k2 = 0, sp = 0;
                for (int i = 0; i < 3; i++) { N[i] *= l * s; k1 += N[i] * L[i]; k2 += N[i] * L[3 + i]; sp += N[i] * L[6 + i]; }
                f e = .20f + .72f * fmaxf(k1, 0) + .26f * fmaxf(k2, 0), g = .16f * powf(fmaxf(sp, 0), 24);
                for (int i = 0; i < 3; i++) img[3 * k + i] = col[3 * t + i] * e + g;
            }
    }
}
static f closest(const f *p, const f *a, const f *b, const f *c, f *q)
{
    f ab[3], ac[3], ap[3], bp[3], cp[3]; f d1 = 0, d2 = 0, d3 = 0, d4 = 0, d5 = 0, d6 = 0;
    for (int i = 0; i < 3; i++) { ab[i] = b[i] - a[i]; ac[i] = c[i] - a[i]; ap[i] = p[i] - a[i]; bp[i] = p[i] - b[i]; cp[i] = p[i] - c[i]; }
    for (int i = 0; i < 3; i++) { d1 += ab[i] * ap[i]; d2 += ac[i] * ap[i]; d3 += ab[i] * bp[i]; d4 += ac[i] * bp[i]; d5 += ab[i] * cp[i]; d6 += ac[i] * cp[i]; }
    f v = 0, w = 0, vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
    if (d1 <= 0 && d2 <= 0) { }
    else if (d3 >= 0 && d4 <= d3) v = 1;
    else if (vc <= 0 && d1 >= 0 && d3 <= 0) v = d1 / (d1 - d3);
    else if (d6 >= 0 && d5 <= d6) w = 1;
    else if (vb <= 0 && d2 >= 0 && d6 <= 0) w = d2 / (d2 - d6);
    else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); v = 1 - w; }
    else { f k = 1 / (va + vb + vc); v = vb * k; w = vc * k; }
    f r = 0;
    for (int i = 0; i < 3; i++) { q[i] = a[i] + v * ab[i] + w * ac[i]; r += (p[i] - q[i]) * (p[i] - q[i]); }
    return r;
}
// signed distance of np points to nt triangles (tv: nt*9) within radius R; hit: triangle or -1. Negative = behind the nearest face.
void nearest(int np, const f *P, int nt, const f *tv, f R, f *dist, int *hit)
{
    f lo[3] = {1e9f, 1e9f, 1e9f}, hi[3] = {-1e9f, -1e9f, -1e9f};
    for (int i = 0; i < nt * 3; i++) for (int k = 0; k < 3; k++) { f x = tv[3 * i + k]; if (x < lo[k]) lo[k] = x; if (x > hi[k]) hi[k] = x; }
    f cs = fmaxf(R, .02f); int D[3];
    for (int k = 0; k < 3; k++) { lo[k] -= R; D[k] = (int)((hi[k] + R - lo[k]) / cs) + 1; }
    int nc = D[0] * D[1] * D[2]; int *start = calloc(nc + 1, sizeof(int)); int *items = 0;
    for (int pass = 0; pass < 2; pass++)
    {
        for (int t = 0; t < nt; t++)
        {
            int a[3], b[3];
            for (int k = 0; k < 3; k++) { f x = fminf(tv[9 * t + k], fminf(tv[9 * t + 3 + k], tv[9 * t + 6 + k])), y = fmaxf(tv[9 * t + k], fmaxf(tv[9 * t + 3 + k], tv[9 * t + 6 + k])); a[k] = (int)((x - R - lo[k]) / cs); b[k] = (int)((y + R - lo[k]) / cs); if (a[k] < 0) a[k] = 0; if (b[k] > D[k] - 1) b[k] = D[k] - 1; }
            for (int i = a[0]; i <= b[0]; i++) for (int j = a[1]; j <= b[1]; j++) for (int l = a[2]; l <= b[2]; l++) { int c = (i * D[1] + j) * D[2] + l; if (pass) items[--start[c]] = t; else start[c]++; }
        }
        if (!pass) { int s = 0; for (int c = 0; c <= nc; c++) { s += c < nc ? start[c] : 0; start[c] = s; } items = malloc(sizeof(int) * (s + 1)); }
    }
    for (int p = 0; p < np; p++)
    {
        f best = R * R, bs = 1; hit[p] = -1; dist[p] = R; int c[3], ok = 1;
        for (int k = 0; k < 3; k++) { f x = (P[3 * p + k] - lo[k]) / cs; if (x < 0 || x >= D[k]) ok = 0; c[k] = (int)x; }
        if (!ok) continue;
        int cell = (c[0] * D[1] + c[1]) * D[2] + c[2]; f bn = 0;
        for (int i = start[cell]; i < start[cell + 1]; i++)
        {
            const f *t = tv + 9 * items[i]; f q[3], r = closest(P + 3 * p, t, t + 3, t + 6, q);
            if (r > best + 1e-10f) continue;
            f u[3], v[3], n[3], s = 0, l = 0;
            for (int k = 0; k < 3; k++) { u[k] = t[3 + k] - t[k]; v[k] = t[6 + k] - t[k]; }
            n[0] = u[1] * v[2] - u[2] * v[1]; n[1] = u[2] * v[0] - u[0] * v[2]; n[2] = u[0] * v[1] - u[1] * v[0];
            for (int k = 0; k < 3; k++) { s += (P[3 * p + k] - q[k]) * n[k]; l += n[k] * n[k]; }
            s /= sqrtf(l + 1e-20f);
            if (r < best - 1e-10f || fabsf(s) > fabsf(bn)) { bn = s; bs = s < 0 ? -1.f : 1.f; hit[p] = items[i]; }      // at a shared edge the face that sees the point best decides
            if (r < best) best = r;
        }
        dist[p] = hit[p] < 0 ? R : bs * sqrtf(best);
    }
    free(start); free(items);
}
// mesh against mesh: number of edges of mesh A (ne*2 points, 6 floats each) that pierce triangles of B, and one flag per edge
int pierce(int ne, const f *E, int nt, const f *tv, unsigned char *flag)
{
    int n = 0; f lo[3] = {1e9f, 1e9f, 1e9f}, hi[3] = {-1e9f, -1e9f, -1e9f};
    for (int i = 0; i < nt * 3; i++) for (int k = 0; k < 3; k++) { f x = tv[3 * i + k]; if (x < lo[k]) lo[k] = x; if (x > hi[k]) hi[k] = x; }
    for (int e = 0; e < ne; e++)
    {
        const f *p = E + 6 * e, *q = p + 3; flag[e] = 0; f d[3] = {q[0] - p[0], q[1] - p[1], q[2] - p[2]}; int out = 0;
        for (int k = 0; k < 3; k++) if (fmaxf(p[k], q[k]) < lo[k] || fminf(p[k], q[k]) > hi[k]) out = 1;
        if (out) continue;
        for (int t = 0; t < nt; t++)
        {
            const f *a = tv + 9 * t; int o = 0;
            for (int k = 0; k < 3; k++) { f x = fminf(a[k], fminf(a[3 + k], a[6 + k])), y = fmaxf(a[k], fmaxf(a[3 + k], a[6 + k])); if (fmaxf(p[k], q[k]) < x || fminf(p[k], q[k]) > y) { o = 1; break; } }
            if (o) continue;
            f u[3], v[3], s[3], h[3], r[3];
            for (int k = 0; k < 3; k++) { u[k] = a[3 + k] - a[k]; v[k] = a[6 + k] - a[k]; s[k] = p[k] - a[k]; }
            h[0] = d[1] * v[2] - d[2] * v[1]; h[1] = d[2] * v[0] - d[0] * v[2]; h[2] = d[0] * v[1] - d[1] * v[0];
            f det = u[0] * h[0] + u[1] * h[1] + u[2] * h[2]; if (fabsf(det) < 1e-12f) continue;
            f a1 = (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]) / det; if (a1 < 0 || a1 > 1) continue;
            r[0] = s[1] * u[2] - s[2] * u[1]; r[1] = s[2] * u[0] - s[0] * u[2]; r[2] = s[0] * u[1] - s[1] * u[0];
            f b1 = (d[0] * r[0] + d[1] * r[1] + d[2] * r[2]) / det; if (b1 < 0 || a1 + b1 > 1) continue;
            f w = (v[0] * r[0] + v[1] * r[1] + v[2] * r[2]) / det; if (w >= 0 && w <= 1) { flag[e] = 1; n++; break; }
        }
    }
    return n;
}

// rays (nr*6: origin, unit direction) against triangles: distance of the farthest (far=1) or nearest hit, -1 without one
void cast(int nr, const double *ray, int nt, const double *tv, int far, double *out)
{
    double *sp = malloc(sizeof(double) * 4 * nt);
    for (int t = 0; t < nt; t++)
    {
        const double *a = tv + 9 * t; double r = 0;
        for (int k = 0; k < 3; k++) sp[4 * t + k] = (a[k] + a[3 + k] + a[6 + k]) / 3;
        for (int i = 0; i < 3; i++) { double q = 0; for (int k = 0; k < 3; k++) q += (a[3 * i + k] - sp[4 * t + k]) * (a[3 * i + k] - sp[4 * t + k]); if (q > r) r = q; }
        sp[4 * t + 3] = r * 1.0001;
    }
    for (int i = 0; i < nr; i++)
    {
        const double *o = ray + 6 * i, *d = o + 3; double best = -1;
        for (int t = 0; t < nt; t++)
        {
            const double *s = sp + 4 * t; double m[3] = {s[0] - o[0], s[1] - o[1], s[2] - o[2]}, b = m[0] * d[0] + m[1] * d[1] + m[2] * d[2];
            if (m[0] * m[0] + m[1] * m[1] + m[2] * m[2] - b * b > s[3]) continue;
            const double *a = tv + 9 * t; double u[3], v[3], h[3], q[3], r[3];
            for (int k = 0; k < 3; k++) { u[k] = a[3 + k] - a[k]; v[k] = a[6 + k] - a[k]; q[k] = o[k] - a[k]; }
            h[0] = d[1] * v[2] - d[2] * v[1]; h[1] = d[2] * v[0] - d[0] * v[2]; h[2] = d[0] * v[1] - d[1] * v[0];
            double det = u[0] * h[0] + u[1] * h[1] + u[2] * h[2];
            if (det > -1e-15 && det < 1e-15) continue;
            double p = (q[0] * h[0] + q[1] * h[1] + q[2] * h[2]) / det;
            if (p < -1e-6 || p > 1 + 1e-6) continue;
            r[0] = q[1] * u[2] - q[2] * u[1]; r[1] = q[2] * u[0] - q[0] * u[2]; r[2] = q[0] * u[1] - q[1] * u[0];
            double w = (d[0] * r[0] + d[1] * r[1] + d[2] * r[2]) / det;
            if (w < -1e-6 || p + w > 1 + 1e-6) continue;
            double x = (v[0] * r[0] + v[1] * r[1] + v[2] * r[2]) / det;
            if (x > 0 && (best < 0 || (far ? x > best : x < best))) best = x;
        }
        out[i] = best;
    }
    free(sp);
}
