// Many short rays against a small triangle soup, for cloak_settle.py (ctypes). g++ -O3 -shared -fPIC -o work/rays.so scripts/rays.cpp -lpthread
#include <algorithm>
#include <cmath>
#include <thread>
#include <vector>
// sign: +1 only faces that look against the ray (entering), -1 only faces that look along it (leaving), 0 any. t: first hit or -1; id: its triangle; uv: its place in it.
extern "C" void rays(const float *o, const float *d, int n, const float *tri, int m, float tmin, float tmax, int sign, float mincos, float *t, int *id, float *uv, int threads)
{
    struct T { float a[3], e[3], f[3], n[3], lo[3], hi[3]; };
    std::vector<T> q(m);
    for (int k = 0; k < m; k++)
    {
        const float *p = tri + 9 * k; T &x = q[k]; for (int i = 0; i < 3; i++) { x.a[i] = p[i]; x.e[i] = p[3 + i] - p[i]; x.f[i] = p[6 + i] - p[i]; x.lo[i] = std::min({p[i], p[3 + i], p[6 + i]}) - 1e-5f; x.hi[i] = std::max({p[i], p[3 + i], p[6 + i]}) + 1e-5f; }
        x.n[0] = x.e[1] * x.f[2] - x.e[2] * x.f[1]; x.n[1] = x.e[2] * x.f[0] - x.e[0] * x.f[2]; x.n[2] = x.e[0] * x.f[1] - x.e[1] * x.f[0]; float l = std::sqrt(x.n[0] * x.n[0] + x.n[1] * x.n[1] + x.n[2] * x.n[2]) + 1e-20f; for (float &v : x.n) v /= l;
    }
    auto work = [&](int a, int b)
    {
        for (int r = a; r < b; r++)
        {
            const float *O = o + 3 * r, *D = d + 3 * r; float best = tmax; t[r] = -1; id[r] = -1; float lo[3], hi[3]; for (int i = 0; i < 3; i++) { float e = O[i] + D[i] * tmax; lo[i] = std::min(O[i], e); hi[i] = std::max(O[i], e); }
            for (int k = 0; k < m; k++)
            {
                const T &x = q[k]; if (x.lo[0] > hi[0] || x.hi[0] < lo[0] || x.lo[1] > hi[1] || x.hi[1] < lo[1] || x.lo[2] > hi[2] || x.hi[2] < lo[2]) continue;
                float c = x.n[0] * D[0] + x.n[1] * D[1] + x.n[2] * D[2]; if ((sign > 0 && c > -mincos) || (sign < 0 && c < mincos)) continue;
                float px = D[1] * x.f[2] - D[2] * x.f[1], py = D[2] * x.f[0] - D[0] * x.f[2], pz = D[0] * x.f[1] - D[1] * x.f[0], det = x.e[0] * px + x.e[1] * py + x.e[2] * pz; if (std::fabs(det) < 1e-14f) continue;
                float s[3] = {O[0] - x.a[0], O[1] - x.a[1], O[2] - x.a[2]}, u = (s[0] * px + s[1] * py + s[2] * pz) / det; if (u < -1e-4f || u > 1.0001f) continue;
                float qx = s[1] * x.e[2] - s[2] * x.e[1], qy = s[2] * x.e[0] - s[0] * x.e[2], qz = s[0] * x.e[1] - s[1] * x.e[0], v = (D[0] * qx + D[1] * qy + D[2] * qz) / det; if (v < -1e-4f || u + v > 1.0001f) continue;
                float h = (x.f[0] * qx + x.f[1] * qy + x.f[2] * qz) / det; if (h > tmin && h < best) { best = h; t[r] = h; id[r] = k; uv[2 * r] = u; uv[2 * r + 1] = v; }
            }
        }
    };
    std::vector<std::thread> w; for (int i = 0; i < threads; i++) w.emplace_back(work, int((long long)n * i / threads), int((long long)n * (i + 1) / threads)); for (auto &x : w) x.join();
}
