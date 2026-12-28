/* seen.c: orthographic views of one posed mesh, nearest hit per pixel over FRONT faces only when the engine culls back faces; n[t] counts the pixels that show triangle t */
#include <math.h>
#include <stdlib.h>
void seen(const double *X, const int *F, int nf, const double *dirs, int nd, double step, int *out)
{
    #pragma omp parallel for schedule(dynamic)
    for (int v = 0; v < nd; v++)
    {
        const double *D = dirs + 9 * v, *U = D + 3, *W = D + 6; double lo[2] = {1e9, 1e9}, hi[2] = {-1e9, -1e9}; double *Q = malloc(sizeof(double) * 9 * nf);
        for (int t = 0; t < nf; t++) for (int c = 0; c < 3; c++)
        {
            const double *p = X + 3 * F[3 * t + c]; double *q = Q + 9 * t + 3 * c; q[0] = p[0]*U[0]+p[1]*U[1]+p[2]*U[2]; q[1] = p[0]*W[0]+p[1]*W[1]+p[2]*W[2]; q[2] = p[0]*D[0]+p[1]*D[1]+p[2]*D[2];
            for (int k = 0; k < 2; k++) { if (q[k] < lo[k]) lo[k] = q[k]; if (q[k] > hi[k]) hi[k] = q[k]; }
        }
        int w = (int)((hi[0]-lo[0])/step)+2, h = (int)((hi[1]-lo[1])/step)+2; float *dep = malloc(sizeof(float)*w*h); int *id = malloc(sizeof(int)*w*h); for (int i = 0; i < w*h; i++) { dep[i] = 1e9f; id[i] = -1; }
        for (int t = 0; t < nf; t++)
        {
            double *a = Q+9*t, *b = a+3, *c = a+6; double A = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if (A < 1e-14) continue;
            double x0 = fmin(a[0],fmin(b[0],c[0])), x1 = fmax(a[0],fmax(b[0],c[0])), y0 = fmin(a[1],fmin(b[1],c[1])), y1 = fmax(a[1],fmax(b[1],c[1]));
            for (int j = (int)ceil((y0-lo[1])/step-.5); j <= (y1-lo[1])/step-.5; j++) for (int i = (int)ceil((x0-lo[0])/step-.5); i <= (x1-lo[0])/step-.5; i++)
            {
                double x = lo[0]+(i+.5)*step, y = lo[1]+(j+.5)*step; double u = ((b[0]-x)*(c[1]-y)-(b[1]-y)*(c[0]-x))/A, z = ((c[0]-x)*(a[1]-y)-(c[1]-y)*(a[0]-x))/A, r = 1-u-z; if (u < 0 || z < 0 || r < 0) continue;
                float d = (float)(u*a[2]+z*b[2]+r*c[2]); int p = j*w+i; if (d < dep[p]) { dep[p] = d; id[p] = t; }
            }
        }
        for (int p = 0; p < w*h; p++) if (id[p] >= 0) {
            #pragma omp atomic
            out[id[p]]++; }
        free(Q); free(dep); free(id);
    }
}
