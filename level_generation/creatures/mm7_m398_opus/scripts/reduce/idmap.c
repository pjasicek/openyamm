/* idmap.c: one orthographic view of one posed mesh; out = nearest front face per pixel, -1 empty */
#include <math.h>
#include <stdlib.h>
void idmap(const double *X, const int *F, int nf, const double *D, double step, const double *lo, int w, int h, int *out)
{
    const double *U = D + 3, *W = D + 6; float *z = malloc(sizeof(float) * w * h);
    for (int i = 0; i < w * h; i++) { z[i] = 1e9f; out[i] = -1; }
    for (int t = 0; t < nf; t++)
    {
        double q[3][3];
        for (int c = 0; c < 3; c++) { const double *p = X + 3 * F[3 * t + c]; q[c][0] = (p[0]*U[0]+p[1]*U[1]+p[2]*U[2]-lo[0])/step; q[c][1] = (p[0]*W[0]+p[1]*W[1]+p[2]*W[2]-lo[1])/step; q[c][2] = p[0]*D[0]+p[1]*D[1]+p[2]*D[2]; }
        double A = (q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[1][1]-q[0][1])*(q[2][0]-q[0][0]); if (A < 1e-12) continue;
        int x0 = (int)ceil(fmin(q[0][0],fmin(q[1][0],q[2][0]))-.5), x1 = (int)floor(fmax(q[0][0],fmax(q[1][0],q[2][0]))-.5), y0 = (int)ceil(fmin(q[0][1],fmin(q[1][1],q[2][1]))-.5), y1 = (int)floor(fmax(q[0][1],fmax(q[1][1],q[2][1]))-.5);
        if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > w-1) x1 = w-1; if (y1 > h-1) y1 = h-1;
        for (int j = y0; j <= y1; j++) for (int i = x0; i <= x1; i++)
        {
            double px = i + .5, py = j + .5, b = ((px-q[0][0])*(q[2][1]-q[0][1])-(py-q[0][1])*(q[2][0]-q[0][0]))/A, c = ((q[1][0]-q[0][0])*(py-q[0][1])-(q[1][1]-q[0][1])*(px-q[0][0]))/A;
            if (b < 0 || c < 0 || b + c > 1) continue; double d = q[0][2]*(1-b-c)+q[1][2]*b+q[2][2]*c; if (d < z[j*w+i]) { z[j*w+i] = (float)d; out[j*w+i] = t; }
        }
    }
    free(z);
}
