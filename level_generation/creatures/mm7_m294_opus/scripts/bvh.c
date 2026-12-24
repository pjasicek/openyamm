// Triangle BVH with nearest point and first hit (geo.py). gcc -O3 -fopenmp -shared -fPIC -o bvh.so bvh.c -lm
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
typedef struct { float lo[3], hi[3]; int32_t left, right, start, count; } Node;
typedef struct { Node *n; int nn; int32_t *order; const float *dummy; float *v; int32_t *f; } Tree;
static float *g_c; static int g_ax;
static int cmp(const void *a, const void *b) { float x = g_c[3 * *(int32_t *)a + g_ax], y = g_c[3 * *(int32_t *)b + g_ax]; return (x > y) - (x < y); }
static int build(Tree *t, int s, int c, float *cen)
{
    int me = t->nn++; Node *n = &t->n[me];
    for (int k = 0; k < 3; k++) { n->lo[k] = 1e30f; n->hi[k] = -1e30f; }
    for (int i = s; i < s + c; i++) for (int j = 0; j < 3; j++) { float *p = t->v + 3 * t->f[3 * t->order[i] + j]; for (int k = 0; k < 3; k++) { if (p[k] < n->lo[k]) n->lo[k] = p[k]; if (p[k] > n->hi[k]) n->hi[k] = p[k]; } }
    n->start = s; n->count = c; n->left = n->right = -1;
    if (c > 4)
    {
        int ax = 0; float e = -1; for (int k = 0; k < 3; k++) if (n->hi[k] - n->lo[k] > e) { e = n->hi[k] - n->lo[k]; ax = k; }
        g_c = cen; g_ax = ax; qsort(t->order + s, c, 4, cmp);
        int l = build(t, s, c / 2, cen), r = build(t, s + c / 2, c - c / 2, cen); t->n[me].left = l; t->n[me].right = r;
    }
    return me;
}
Tree *bvh_new(const float *v, int nv, const int32_t *f, int nf)
{
    Tree *t = calloc(1, sizeof(Tree)); t->v = malloc(12 * nv); t->f = malloc(12 * nf); t->order = malloc(4 * nf); t->n = malloc(sizeof(Node) * (2 * nf + 2));
    for (int i = 0; i < 3 * nv; i++) t->v[i] = v[i];
    for (int i = 0; i < 3 * nf; i++) t->f[i] = f[i];
    float *c = malloc(12 * nf); for (int i = 0; i < nf; i++) { t->order[i] = i; for (int k = 0; k < 3; k++) c[3*i+k] = (v[3*f[3*i]+k] + v[3*f[3*i+1]+k] + v[3*f[3*i+2]+k]) / 3; }
    if (nf) build(t, 0, nf, c); free(c); return t;
}
void bvh_free(Tree *t) { free(t->v); free(t->f); free(t->order); free(t->n); free(t); }
#define D(a, b) ((a)[0]*(b)[0] + (a)[1]*(b)[1] + (a)[2]*(b)[2])
static float close_tri(const float *p, const float *a, const float *b, const float *c, float *o, float *uv)
{
    float ab[3], ac[3], ap[3]; for (int k = 0; k < 3; k++) { ab[k] = b[k] - a[k]; ac[k] = c[k] - a[k]; ap[k] = p[k] - a[k]; }
    float d1 = D(ab, ap), d2 = D(ac, ap), v = 0, w = 0;
    if (d1 <= 0 && d2 <= 0) goto done;
    float bp[3]; for (int k = 0; k < 3; k++) bp[k] = p[k] - b[k];
    float d3 = D(ab, bp), d4 = D(ac, bp); if (d3 >= 0 && d4 <= d3) { v = 1; goto done; }
    float vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) { v = d1 / (d1 - d3); goto done; }
    float cp[3]; for (int k = 0; k < 3; k++) cp[k] = p[k] - c[k];
    float d5 = D(ab, cp), d6 = D(ac, cp); if (d6 >= 0 && d5 <= d6) { w = 1; goto done; }
    float vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) { w = d2 / (d2 - d6); goto done; }
    float va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); v = 1 - w; goto done; }
    float q = 1 / (va + vb + vc); v = vb * q; w = vc * q;
done:;
    float s = 0; for (int k = 0; k < 3; k++) { o[k] = a[k] + ab[k] * v + ac[k] * w; s += (p[k] - o[k]) * (p[k] - o[k]); } uv[0] = v; uv[1] = w; return s;
}
static float boxd(const Node *n, const float *p) { float s = 0; for (int k = 0; k < 3; k++) { float d = p[k] < n->lo[k] ? n->lo[k] - p[k] : p[k] > n->hi[k] ? p[k] - n->hi[k] : 0; s += d * d; } return s; }
void bvh_near(const Tree *t, const float *p, int n, float lim, float *dist, int32_t *id, float *pt, float *uv)
{
#pragma omp parallel for schedule(dynamic, 256)
    for (int i = 0; i < n; i++)
    {
        int st[128], sp = 0; float best = lim * lim; id[i] = -1; st[sp++] = 0; const float *q = p + 3 * i;
        while (sp)
        {
            const Node *nd = &t->n[st[--sp]]; if (boxd(nd, q) >= best) continue;
            if (nd->left < 0) for (int k = nd->start; k < nd->start + nd->count; k++) { int tr = t->order[k]; float o[3], u[2]; float d = close_tri(q, t->v + 3*t->f[3*tr], t->v + 3*t->f[3*tr+1], t->v + 3*t->f[3*tr+2], o, u); if (d < best) { best = d; id[i] = tr; for (int j = 0; j < 3; j++) pt[3*i+j] = o[j]; uv[2*i] = u[0]; uv[2*i+1] = u[1]; } }
            else { float a = boxd(&t->n[nd->left], q), b = boxd(&t->n[nd->right], q); if (a < b) { st[sp++] = nd->right; st[sp++] = nd->left; } else { st[sp++] = nd->left; st[sp++] = nd->right; } }
        }
        dist[i] = sqrtf(best);
    }
}
void bvh_ray(const Tree *t, const float *o, const float *d, int n, float lim, float *dist, int32_t *id, int32_t *hits)
{
#pragma omp parallel for schedule(dynamic, 256)
    for (int i = 0; i < n; i++)
    {
        int st[128], sp = 0; float best = lim; id[i] = -1; hits[i] = 0; st[sp++] = 0; const float *p = o + 3*i, *r = d + 3*i; float inv[3]; for (int k = 0; k < 3; k++) inv[k] = 1 / (fabsf(r[k]) < 1e-12f ? 1e-12f : r[k]);
        while (sp)
        {
            const Node *nd = &t->n[st[--sp]]; float a = 0, b = lim; for (int k = 0; k < 3; k++) { float x = (nd->lo[k] - p[k]) * inv[k], y = (nd->hi[k] - p[k]) * inv[k]; if (x > y) { float z = x; x = y; y = z; } if (x > a) a = x; if (y < b) b = y; }
            if (a > b) continue;
            if (nd->left >= 0) { st[sp++] = nd->left; st[sp++] = nd->right; continue; }
            for (int k = nd->start; k < nd->start + nd->count; k++)
            {
                int tr = t->order[k]; const float *A = t->v + 3*t->f[3*tr], *B = t->v + 3*t->f[3*tr+1], *C = t->v + 3*t->f[3*tr+2]; float e1[3], e2[3], h[3], s[3], q[3];
                for (int j = 0; j < 3; j++) { e1[j] = B[j]-A[j]; e2[j] = C[j]-A[j]; s[j] = p[j]-A[j]; }
                h[0] = r[1]*e2[2]-r[2]*e2[1]; h[1] = r[2]*e2[0]-r[0]*e2[2]; h[2] = r[0]*e2[1]-r[1]*e2[0]; float det = D(e1, h); if (fabsf(det) < 1e-14f) continue;
                float u = D(s, h) / det; if (u < 0 || u > 1) continue; q[0] = s[1]*e1[2]-s[2]*e1[1]; q[1] = s[2]*e1[0]-s[0]*e1[2]; q[2] = s[0]*e1[1]-s[1]*e1[0];
                float v = D(r, q) / det; if (v < 0 || u + v > 1) continue; float x = D(e2, q) / det; if (x > 1e-6f && x < lim) { hits[i]++; if (x < best) { best = x; id[i] = tr; } }
            }
        }
        dist[i] = best;
    }
}
