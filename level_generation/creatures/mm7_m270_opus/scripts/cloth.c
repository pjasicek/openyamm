/* Heavy mail skirt: position based cloth on a closed grid (N columns, M rows, row 0 fixed to the belt), capsules for the legs, a floor.
   gcc -O3 -march=native -shared -fPIC -o work/cloth.so scripts/cloth.c -lm */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { double x, y, z; } V;
static inline V sub(V a, V b) { V r = {a.x - b.x, a.y - b.y, a.z - b.z}; return r; }
static inline double dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
typedef struct { int a, b; double l, k; int push; } C;
/* rest: N*M*3; top: F*N*3 fixed row per frame; cap: F*NCAP*8 (ax ay az ra bx by bz rb); floorz per frame; x0 start (N*M*3); out: F*N*M*3; par: gravity, drag, bend, shear, thickness, friction, substeps, iterations, floor friction */
int cloth(int N, int M, int F, const double *rest, const double *top, int NCAP, const double *cap, const double *x0, double *out, const double *par, double dt, const double *goal)
{
    int n = N * M, nc = 0; C *c = malloc(sizeof(C) * n * 8); const V *r = (const V *)rest;
#define ID(i, j) ((((i) % N) + N) % N * M + (j))
#define ADD(A, B, K, P) { int a_ = A, b_ = B; V d = sub(r[a_], r[b_]); c[nc].a = a_; c[nc].b = b_; c[nc].l = sqrt(dot(d, d)); c[nc].k = K; c[nc].push = P; nc++; }
    for (int j = 1; j < M; j++) for (int i = 0; i < N; i++) ADD(ID(i, j - 1), ID(i, j), 1.0, 1)
    for (int j = 1; j < M; j++) for (int i = 0; i < N; i++) ADD(ID(i, j), ID(i + 1, j), 1.0, 0)
    for (int j = 1; j < M; j++) for (int i = 0; i < N; i++) { ADD(ID(i, j - 1), ID(i + 1, j), par[3], 0) ADD(ID(i + 1, j - 1), ID(i, j), par[3], 0) }
    int nb = nc;
    for (int j = 1; j < M; j++) for (int i = 0; i < N; i++) { ADD(ID(i, j), ID(i + 2, j), par[2], 2) if (j + 1 < M) ADD(ID(i, j - 1), ID(i, j + 1), par[2] * 2, 2) }
    V *x = malloc(sizeof(V) * n), *p = malloc(sizeof(V) * n), *v = calloc(n, sizeof(V)); memcpy(x, x0, sizeof(V) * n); int S = (int)par[6], I = (int)par[7]; double h = dt / S, th = par[4];
    for (int f = 0; f < F; f++)
    {
        const V *t0 = (const V *)(top + (f ? f - 1 : 0) * N * 3), *t1 = (const V *)(top + f * N * 3); const double *c0 = cap + (f ? f - 1 : 0) * NCAP * 8, *c1 = cap + f * NCAP * 8;
        for (int s = 1; s <= S; s++)
        {
            double u = (double)s / S, dr = exp(-par[1] * h);
            if (par[16] > 0) for (int k = 0; k < n; k++) { const double *G = goal + (f * n + k) * 3; double w = goal[F * n * 3 + f] * h; v[k].x += (G[0] - x[k].x) * w; v[k].y += (G[1] - x[k].y) * w; v[k].z += (G[2] - x[k].z) * w; }        /* the stiff mail remembers how it hangs */
            for (int k = 0; k < n; k++) { v[k].x = v[k].x * dr + par[12] * (1 - dr); v[k].y = v[k].y * dr + par[13] * (1 - dr); v[k].z = v[k].z * dr - par[0] * h; p[k].x = x[k].x + v[k].x * h; p[k].y = x[k].y + v[k].y * h; p[k].z = x[k].z + v[k].z * h; }
            for (int i = 0; i < N; i++) { V *q = &p[ID(i, 0)]; q->x = t0[i].x + (t1[i].x - t0[i].x) * u; q->y = t0[i].y + (t1[i].y - t0[i].y) * u; q->z = t0[i].z + (t1[i].z - t0[i].z) * u; }
            for (int it = 0; it < I; it++)
            {
                for (int q = 0; q < nc; q++)
                {
                    V *a = &p[c[q].a], *b = &p[c[q].b]; double wa = c[q].a % M ? 1 : 0, wb = c[q].b % M ? 1 : 0; if (wa + wb == 0) continue; V d = sub(*a, *b); double l = sqrt(dot(d, d)) + 1e-12, e = l - c[q].l; double k = c[q].k;
                    if (c[q].push == 0 && e < 0) k *= .35;         /* rings slide together, they do not push much */
                    if (c[q].push == 2 && e > 0) { if (par[15] <= 0) continue; k *= par[15]; }        /* folds hold their shape against opening, weaker than against closing */
                    if (c[q].push == 0 && e > 0) { double sl = par[14] * c[q].l; if (e < sl) continue; e -= sl; }   /* the weave opens a little before it holds */
                    double g = e / l * k / (wa + wb); a->x -= d.x * g * wa; a->y -= d.y * g * wa; a->z -= d.z * g * wa; b->x += d.x * g * wb; b->y += d.y * g * wb; b->z += d.z * g * wb;
                }
                for (int k = 0; k < n; k++)
                {
                    if (k % M == 0) continue; V *q = &p[k];
                    for (int m = 0; m < NCAP; m++)
                    {
                        const double *A = c0 + m * 8, *B = c1 + m * 8; V a = {A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, A[2] + (B[2] - A[2]) * u}, b = {A[4] + (B[4] - A[4]) * u, A[5] + (B[5] - A[5]) * u, A[6] + (B[6] - A[6]) * u}; double ra = A[3], rb = A[7]; V ab = sub(b, a), ap = sub(*q, a); double t = dot(ap, ab) / (dot(ab, ab) + 1e-12); t = t < 0 ? 0 : t > 1 ? 1 : t; V d = {ap.x - ab.x * t, ap.y - ab.y * t, ap.z - ab.z * t}; double R = ra + (rb - ra) * t + th, l = sqrt(dot(d, d)) + 1e-12;
                        if (l < R) { double g = (R - l) / l; q->x += d.x * g; q->y += d.y * g; q->z += d.z * g; double fr = par[5]; double mx = (B[0] - A[0]) / S * (1 - t) + (B[4] - A[4]) / S * t, my = (B[1] - A[1]) / S * (1 - t) + (B[5] - A[5]) / S * t, mz = (B[2] - A[2]) / S * (1 - t) + (B[6] - A[6]) / S * t; q->x += (x[k].x + mx - q->x) * fr; q->y += (x[k].y + my - q->y) * fr; q->z += (x[k].z + mz - q->z) * fr; }
                    }
                    if (q->z < th) { q->z = th; double fr = par[8]; q->x += (x[k].x + par[9] / S - q->x) * fr; q->y += (x[k].y + par[10] / S - q->y) * fr; }
                }
            }
            for (int k = 0; k < n; k++) { v[k].x = (p[k].x - x[k].x) / h; v[k].y = (p[k].y - x[k].y) / h; v[k].z = (p[k].z - x[k].z) / h; x[k] = p[k]; }
            /* friction between the rings: neighbours pull each other's speed together */
            for (int q = 0; q < nb; q++) { int a = c[q].a, b = c[q].b; if (a % M == 0 || b % M == 0) continue; double g = par[11] * h; if (g > .25) g = .25; V d = sub(v[b], v[a]); v[a].x += d.x * g; v[a].y += d.y * g; v[a].z += d.z * g; v[b].x -= d.x * g; v[b].y -= d.y * g; v[b].z -= d.z * g; }
        }
        memcpy(out + f * n * 3, x, sizeof(V) * n);
    }
    free(c); free(x); free(p); free(v); return nc;
}
