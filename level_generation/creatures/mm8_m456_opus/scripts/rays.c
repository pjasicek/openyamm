// Ray casts and nearest points on a triangle mesh (own code; built by nb.py into work/). At most 6 threads.
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
#define NT 6
typedef struct { float lo[3], hi[3]; int a, n; } Node;            // n > 0: leaf with n triangles from a; else children a, a + 1
typedef struct { int nt, nn; double *t; int *id; Node *nd; } Tree;
static __thread double *gc; static __thread int gax;
typedef struct { double c; int i; } Key;
static int cmp(const void *a, const void *b) { double x = ((Key *)a)->c, y = ((Key *)b)->c; return x < y ? -1 : x > y; }
static void box(Tree *T, Node *n, int a, int b) {
    for (int k = 0; k < 3; k++) { double l = 1e30, h = -1e30; for (int i = a; i < b; i++) for (int v = 0; v < 3; v++) { double x = T->t[T->id[i] * 9 + v * 3 + k]; if (x < l) l = x; if (x > h) h = x; } n->lo[k] = (float)l - 1e-6f; n->hi[k] = (float)h + 1e-6f; } }
static void build(Tree *T, int me, int a, int b, const double *c, Key *tmp) {
    Node *n = &T->nd[me]; box(T, n, a, b); if (b - a <= 4) { n->a = a; n->n = b - a; return; }
    int ax = 0; double e = -1; for (int k = 0; k < 3; k++) { double l = 1e30, h = -1e30; for (int i = a; i < b; i++) { double x = c[T->id[i] * 3 + k]; if (x < l) l = x; if (x > h) h = x; } if (h - l > e) { e = h - l; ax = k; } }
    for (int i = a; i < b; i++) { tmp[i].c = c[T->id[i] * 3 + ax]; tmp[i].i = T->id[i]; } qsort(tmp + a, b - a, sizeof(Key), cmp); for (int i = a; i < b; i++) T->id[i] = tmp[i].i;
    int m = (a + b) / 2, l = T->nn; T->nn += 2; T->nd[me].a = l; T->nd[me].n = 0; build(T, l, a, m, c, tmp); build(T, l + 1, m, b, c, tmp); }
Tree *tree_new(const double *t, int nt) {
    Tree *T = calloc(1, sizeof(Tree)); T->nt = nt; T->t = malloc(sizeof(double) * 9 * nt); memcpy(T->t, t, sizeof(double) * 9 * nt); T->id = malloc(sizeof(int) * nt); T->nd = malloc(sizeof(Node) * (2 * nt + 2)); double *c = malloc(sizeof(double) * 3 * nt); Key *k = malloc(sizeof(Key) * nt);
    for (int i = 0; i < nt; i++) { T->id[i] = i; for (int q = 0; q < 3; q++) c[i * 3 + q] = (t[i * 9 + q] + t[i * 9 + 3 + q] + t[i * 9 + 6 + q]) / 3; } T->nn = 1; build(T, 0, 0, nt, c, k); free(c); free(k); return T; }
void tree_free(Tree *T) { free(T->t); free(T->id); free(T->nd); free(T); }
static void ray1(Tree *T, const double *o, const double *d, double tm, int any, double *rt, int *ri, double *uv) {
    int st[96], sp = 0; st[sp++] = 0; *ri = -1; double best = tm; double inv[3]; for (int k = 0; k < 3; k++) inv[k] = 1.0 / (fabs(d[k]) < 1e-14 ? (d[k] < 0 ? -1e-14 : 1e-14) : d[k]);
    while (sp) { Node *n = &T->nd[st[--sp]]; double t0 = 0, t1 = best; for (int k = 0; k < 3; k++) { double a = (n->lo[k] - o[k]) * inv[k], b = (n->hi[k] - o[k]) * inv[k]; if (a > b) { double x = a; a = b; b = x; } if (a > t0) t0 = a; if (b < t1) t1 = b; } if (t0 > t1) continue;
        if (!n->n) { st[sp++] = n->a; st[sp++] = n->a + 1; continue; }
        for (int i = n->a; i < n->a + n->n; i++) { const double *p = T->t + T->id[i] * 9; double e1[3], e2[3], q[3], s[3], h[3]; for (int k = 0; k < 3; k++) { e1[k] = p[3 + k] - p[k]; e2[k] = p[6 + k] - p[k]; s[k] = o[k] - p[k]; }
            h[0] = d[1] * e2[2] - d[2] * e2[1]; h[1] = d[2] * e2[0] - d[0] * e2[2]; h[2] = d[0] * e2[1] - d[1] * e2[0]; double a = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2]; if (fabs(a) < 1e-20) continue; double f = 1 / a, u = f * (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]); if (u < -1e-9 || u > 1 + 1e-9) continue;
            q[0] = s[1] * e1[2] - s[2] * e1[1]; q[1] = s[2] * e1[0] - s[0] * e1[2]; q[2] = s[0] * e1[1] - s[1] * e1[0]; double v = f * (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]); if (v < -1e-9 || u + v > 1 + 1e-9) continue; double t = f * (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]);
            if (t > 1e-9 && t < best) { best = t; *ri = T->id[i]; uv[0] = u; uv[1] = v; if (any) { *rt = t; return; } } } }
    *rt = best; }
static void near1(Tree *T, const double *p, double rm, double *out, int *ri, double *rd) {
    int st[96], sp = 0; st[sp++] = 0; *ri = -1; double best = rm * rm;
    while (sp) { Node *n = &T->nd[st[--sp]]; double b = 0; for (int k = 0; k < 3; k++) { double x = p[k] < n->lo[k] ? n->lo[k] - p[k] : p[k] > n->hi[k] ? p[k] - n->hi[k] : 0; b += x * x; } if (b >= best) continue;
        if (!n->n) { Node *L = &T->nd[n->a], *R = L + 1; double dl = 0, dr = 0; for (int k = 0; k < 3; k++) { double x = (L->lo[k] + L->hi[k]) * .5 - p[k], y = (R->lo[k] + R->hi[k]) * .5 - p[k]; dl += x * x; dr += y * y; } if (dl < dr) { st[sp++] = n->a + 1; st[sp++] = n->a; } else { st[sp++] = n->a; st[sp++] = n->a + 1; } continue; }
        for (int i = n->a; i < n->a + n->n; i++) { const double *t = T->t + T->id[i] * 9; double ab[3], ac[3], ap[3], c[3]; for (int k = 0; k < 3; k++) { ab[k] = t[3 + k] - t[k]; ac[k] = t[6 + k] - t[k]; ap[k] = p[k] - t[k]; }
#define D(x, y) (x[0] * y[0] + x[1] * y[1] + x[2] * y[2])
            double d1 = D(ab, ap), d2 = D(ac, ap), v = 0, w = 0; if (d1 <= 0 && d2 <= 0) ; else { double bp[3], cp[3]; for (int k = 0; k < 3; k++) { bp[k] = p[k] - t[3 + k]; cp[k] = p[k] - t[6 + k]; } double d3 = D(ab, bp), d4 = D(ac, bp), d5 = D(ab, cp), d6 = D(ac, cp), vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
                if (d3 >= 0 && d4 <= d3) v = 1; else if (vc <= 0 && d1 >= 0 && d3 <= 0) v = d1 / (d1 - d3); else if (d6 >= 0 && d5 <= d6) w = 1; else if (vb <= 0 && d2 >= 0 && d6 <= 0) w = d2 / (d2 - d6); else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); v = 1 - w; } else { double q = 1 / (va + vb + vc); v = vb * q; w = vc * q; } }
            double e = 0; for (int k = 0; k < 3; k++) { c[k] = t[k] + ab[k] * v + ac[k] * w; e += (p[k] - c[k]) * (p[k] - c[k]); } if (e < best) { best = e; *ri = T->id[i]; out[0] = c[0]; out[1] = c[1]; out[2] = c[2]; } } }
    *rd = sqrt(best); }
typedef struct { Tree *T; int kind, a, b, any; const double *o, *d, *tm; double *t, *uv; int *id; } Job;
static void *work(void *x) { Job *j = x; for (int i = j->a; i < j->b; i++) if (j->kind == 0) ray1(j->T, j->o + 3 * i, j->d + 3 * i, j->tm[i], j->any, j->t + i, j->id + i, j->uv + 2 * i); else near1(j->T, j->o + 3 * i, j->tm[i], j->uv + 3 * i, j->id + i, j->t + i); return 0; }
void batch(Tree *T, int kind, int n, const double *o, const double *d, const double *tm, int any, double *t, int *id, double *uv) {
    int k = n < 400 ? 1 : NT; pthread_t th[NT]; Job J[NT]; for (int i = 0; i < k; i++) { J[i] = (Job){T, kind, (int)((long)n * i / k), (int)((long)n * (i + 1) / k), any, o, d, tm, t, uv, id}; if (k == 1) work(&J[0]); else pthread_create(&th[i], 0, work, &J[i]); } if (k > 1) for (int i = 0; i < k; i++) pthread_join(th[i], 0); }
