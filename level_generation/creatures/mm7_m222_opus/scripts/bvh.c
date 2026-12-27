/* Bounding volume tree over triangles: nearest hit of many rays with triangle and weights (trace), and share of open sky (occlude). gcc -O3 -fopenmp */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef struct { float lo[3], hi[3]; int a, n; } Node;            /* n > 0: leaf with n triangles from a; else children a, a + 1 */
static Node *N; static int nn; static int *ix; static float *T; static float *C;
static void bounds(Node *q, int a, int n) { for (int k = 0; k < 3; k++) { q->lo[k] = 1e30f; q->hi[k] = -1e30f; } for (int i = a; i < a + n; i++) for (int c = 0; c < 3; c++) for (int k = 0; k < 3; k++) { float x = T[ix[i] * 9 + c * 3 + k]; if (x < q->lo[k]) q->lo[k] = x; if (x > q->hi[k]) q->hi[k] = x; } }
static void split(int self, int a, int n) {
    bounds(&N[self], a, n); if (n <= 4) { N[self].a = a; N[self].n = n; return; }
    float lo[3] = {1e30f, 1e30f, 1e30f}, hi[3] = {-1e30f, -1e30f, -1e30f}; for (int i = a; i < a + n; i++) for (int k = 0; k < 3; k++) { float x = C[ix[i] * 3 + k]; if (x < lo[k]) lo[k] = x; if (x > hi[k]) hi[k] = x; }
    int k = 0; for (int j = 1; j < 3; j++) if (hi[j] - lo[j] > hi[k] - lo[k]) k = j;
    float m = (lo[k] + hi[k]) * .5f; int i = a, j = a + n - 1; while (i <= j) { if (C[ix[i] * 3 + k] < m) i++; else { int t = ix[i]; ix[i] = ix[j]; ix[j--] = t; } }
    int l = i - a; if (l == 0 || l == n) l = n / 2; int ch = nn; nn += 2; N[self].a = ch; N[self].n = 0; split(ch, a, l); split(ch + 1, a + l, n - l); }
void build(int nt, const float *t) { free(N); free(ix); free(T); free(C); N = malloc(sizeof(Node) * (2 * nt + 4)); ix = malloc(sizeof(int) * nt); T = malloc(sizeof(float) * 9 * nt); C = malloc(sizeof(float) * 3 * nt); memcpy(T, t, sizeof(float) * 9 * nt);
    for (int i = 0; i < nt; i++) { ix[i] = i; for (int k = 0; k < 3; k++) C[i * 3 + k] = (t[i * 9 + k] + t[i * 9 + 3 + k] + t[i * 9 + 6 + k]) / 3; } nn = 1; split(0, 0, nt); }
/* side: 0 any face, 1 only faces that look against the ray (its front is met) */
static float ray(const float *o, const float *d, float tm, int side, int *hit, float *uv) {
    float inv[3]; for (int k = 0; k < 3; k++) inv[k] = 1.f / (fabsf(d[k]) < 1e-12f ? 1e-12f : d[k]); int st[96], s = 0; st[s++] = 0; *hit = -1;
    while (s) { Node *q = &N[st[--s]]; float a = 0, b = tm; for (int k = 0; k < 3; k++) { float x = (q->lo[k] - o[k]) * inv[k], y = (q->hi[k] - o[k]) * inv[k]; if (x > y) { float t = x; x = y; y = t; } if (x > a) a = x; if (y < b) b = y; } if (a > b * 1.00001f + 1e-7f) continue;
        if (!q->n) { st[s++] = q->a; st[s++] = q->a + 1; continue; }
        for (int i = q->a; i < q->a + q->n; i++) { const float *t = T + ix[i] * 9; float e[3], f[3], p[3], r[3], c[3]; for (int k = 0; k < 3; k++) { e[k] = t[3 + k] - t[k]; f[k] = t[6 + k] - t[k]; r[k] = o[k] - t[k]; }
            p[0] = d[1] * f[2] - d[2] * f[1]; p[1] = d[2] * f[0] - d[0] * f[2]; p[2] = d[0] * f[1] - d[1] * f[0]; float det = e[0] * p[0] + e[1] * p[1] + e[2] * p[2]; if (fabsf(det) < 1e-16f || (side && det < 0)) continue; float w = 1.f / det, u = (r[0] * p[0] + r[1] * p[1] + r[2] * p[2]) * w; if (u < -1e-5f || u > 1.00001f) continue;
            c[0] = r[1] * e[2] - r[2] * e[1]; c[1] = r[2] * e[0] - r[0] * e[2]; c[2] = r[0] * e[1] - r[1] * e[0]; float v = (d[0] * c[0] + d[1] * c[1] + d[2] * c[2]) * w; if (v < -1e-5f || u + v > 1.00001f) continue; float x = (f[0] * c[0] + f[1] * c[1] + f[2] * c[2]) * w; if (x > 0 && x < tm) { tm = x; *hit = ix[i]; uv[0] = u; uv[1] = v; } } }
    return tm; }
void trace(int n, const float *o, const float *d, float tm, int side, float *t, int *hit, float *uv) {
#pragma omp parallel for schedule(dynamic, 2048)
    for (int i = 0; i < n; i++) t[i] = ray(o + 3 * i, d + 3 * i, tm, side, hit + i, uv + 2 * i); }
/* share of the hemisphere (weighted by the cosine) that is open; a hit at distance x shades by 1 - x / R */
void occlude(int n, const float *p, const float *q, int m, const float *dirs, float R, float lift, float *out) {
#pragma omp parallel for schedule(dynamic, 512)
    for (int i = 0; i < n; i++) { const float *w = q + 3 * i; float a[3], b[3]; int k = fabsf(w[0]) < .57f ? 0 : fabsf(w[1]) < .57f ? 1 : 2; float h[3] = {0, 0, 0}; h[k] = 1; a[0] = w[1] * h[2] - w[2] * h[1]; a[1] = w[2] * h[0] - w[0] * h[2]; a[2] = w[0] * h[1] - w[1] * h[0]; float l = sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); for (int j = 0; j < 3; j++) a[j] /= l;
        b[0] = w[1] * a[2] - w[2] * a[1]; b[1] = w[2] * a[0] - w[0] * a[2]; b[2] = w[0] * a[1] - w[1] * a[0]; float o[3]; for (int j = 0; j < 3; j++) o[j] = p[3 * i + j] + w[j] * lift; unsigned s = i * 2654435761u; float an = (s >> 8) * (6.2831853f / 16777216.f), ca = cosf(an), sa = sinf(an), sum = 0;
        for (int g = 0; g < m; g++) { const float *e = dirs + 3 * g; float x = e[0] * ca - e[1] * sa, y = e[0] * sa + e[1] * ca, d[3], uv[2]; int hit; for (int j = 0; j < 3; j++) d[j] = a[j] * x + b[j] * y + w[j] * e[2]; float t = ray(o, d, R, 0, &hit, uv); if (hit >= 0) sum += 1.f - t / R; } out[i] = 1.f - sum / m; } }
void threads(int n) { omp_set_num_threads(n); }
