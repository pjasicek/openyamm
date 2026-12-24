// Position based cloth (XPBD, small steps) against moving round cones, the floor and itself. cloth <in.bin> <out.bin>; clothlib.py writes and reads the files.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
struct V { double x, y, z; };
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V operator*(V a, double s) { return {a.x * s, a.y * s, a.z * s}; }
static double dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static double len(V a) { return std::sqrt(dot(a, a)); }
template <class T> static std::vector<T> rd(FILE *f, size_t n)
{
    std::vector<T> v(n);
    if (n && fread(v.data(), sizeof(T), n, f) != n) { fprintf(stderr, "short read\n"); exit(2); }
    return v;
}
int main(int, char **av)
{
    FILE *f = fopen(av[1], "rb");
    std::vector<int32_t> h = rd<int32_t>(f, 8);
    int N = h[0], E = h[1], T = h[2], K = h[3], F = h[4], SUB = h[5], NP = h[6], IT = h[7];
    std::vector<float> p = rd<float>(f, 12);
    double dt = p[0], damp = p[1], mu = p[2], thick = p[3], grav = p[4], aeroN = p[5], aeroT = p[6], selfR = p[7], vmax = p[8], floorZ = p[9], muF = p[10] > 0 ? p[10] : mu * 1.5;      // muF: friction on the floor
    std::vector<float> x0 = rd<float>(f, N * 3), im = rd<float>(f, N);
    std::vector<uint32_t> mask = rd<uint32_t>(f, N);
    std::vector<float> wf = rd<float>(f, N);       // share of the wind each particle feels
    std::vector<int32_t> ei = rd<int32_t>(f, E * 3);
    std::vector<float> ef = rd<float>(f, E * 2);
    std::vector<int32_t> tri = rd<int32_t>(f, T * 3), pin = rd<int32_t>(f, NP);
    std::vector<float> pt = rd<float>(f, size_t(F) * NP * 3), cn = rd<float>(f, size_t(F) * K * 8), wind = rd<float>(f, F * 3);
    fclose(f);
    std::vector<V> x(N), q(N), v(N, V{0, 0, 0}), acc(N), rest(N);
    for (int i = 0; i < N; i++) rest[i] = x[i] = {x0[i * 3], x0[i * 3 + 1], x0[i * 3 + 2]};
    std::vector<double> lam(E);
    FILE *o = fopen(av[2], "wb");
    double hs = dt / SUB;
    std::vector<int> nxt(N), head(1 << 17);
    auto key = [&](int a, int b, int c) { return ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & ((1 << 17) - 1); };
    std::vector<std::pair<int, int>> pairs;
    std::vector<V> dN(N);
    for (int fr = 0; fr < F; fr++)
    {
        int f0 = std::max(0, fr - 1);
        for (int s = 0; s < SUB; s++)
        {
            double t1 = double(s + 1) / SUB, t0 = double(s) / SUB;
            if (selfR > 0 && s % 4 == 0)
            {   // near pairs, refreshed a few times per frame
                pairs.clear(); std::fill(head.begin(), head.end(), -1); double c = selfR * 1.5;
                for (int i = 0; i < N; i++) { int k = key(int(std::floor(x[i].x / c)), int(std::floor(x[i].y / c)), int(std::floor(x[i].z / c))); nxt[i] = head[k]; head[k] = i; }
                for (int i = 0; i < N; i++)
                {
                    int a = int(std::floor(x[i].x / c)), b = int(std::floor(x[i].y / c)), g = int(std::floor(x[i].z / c));
                    for (int da = -1; da < 2; da++) for (int db = -1; db < 2; db++) for (int dg = -1; dg < 2; dg++)
                        for (int j = head[key(a + da, b + db, g + dg)]; j >= 0; j = nxt[j])
                            if (j < i && len(x[i] - x[j]) < c && len(rest[i] - rest[j]) > 0) pairs.push_back({i, j});
                }
                std::sort(pairs.begin(), pairs.end()); pairs.erase(std::unique(pairs.begin(), pairs.end()), pairs.end());
            }
            std::fill(acc.begin(), acc.end(), V{0, 0, grav});
            V w{wind[fr * 3], wind[fr * 3 + 1], wind[fr * 3 + 2]};
            if (aeroN > 0 || aeroT > 0)
                for (int t = 0; t < T; t++)
                {
                    int a = tri[t * 3], b = tri[t * 3 + 1], c = tri[t * 3 + 2]; V n = cross(x[b] - x[a], x[c] - x[a]); double l = len(n); if (l < 1e-12) continue;
                    n = n * (1 / l); V r = w * ((wf[a] + wf[b] + wf[c]) / 3.) - (v[a] + v[b] + v[c]) * (1 / 3.); double rn = dot(r, n); V fo = n * (rn * aeroN * std::min(1.0, std::fabs(rn) * .5 + .5)) + (r - n * rn) * aeroT;
                    acc[a] = acc[a] + fo * (1 / 6.); acc[b] = acc[b] + fo * (1 / 6.); acc[c] = acc[c] + fo * (1 / 6.);
                }
            for (int i = 0; i < N; i++) { q[i] = x[i]; if (im[i] > 0) { v[i] = (v[i] + acc[i] * hs) * std::exp(-damp * hs); double l = len(v[i]); if (l > vmax) v[i] = v[i] * (vmax / l); x[i] = x[i] + v[i] * hs; } }
            for (int k = 0; k < NP; k++)
            {
                int i = pin[k]; const float *a = &pt[(size_t(f0) * NP + k) * 3], *b = &pt[(size_t(fr) * NP + k) * 3];
                x[i] = {a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1, a[2] + (b[2] - a[2]) * t1};
            }
            std::fill(lam.begin(), lam.end(), 0.0);
            for (int it = 0; it < IT; it++)
            {
                for (int e0 = 0; e0 < E; e0++)
                {
                    int e = (it + s) & 1 ? E - 1 - e0 : e0; int a = ei[e * 3], b = ei[e * 3 + 1], kind = ei[e * 3 + 2]; double wa = im[a], wb = im[b]; if (wa + wb <= 0) continue;
                    V d = x[a] - x[b]; double l = len(d), C = l - ef[e * 2]; if (l < 1e-9 || (kind == 1 && C < 0) || (kind == 2 && C > 0)) continue;
                    double al = ef[e * 2 + 1] / (hs * hs), dl = (-C - al * lam[e]) / (wa + wb + al); lam[e] += dl; V g = d * (dl / l); x[a] = x[a] + g * wa; x[b] = x[b] - g * wb;
                }
                for (auto &pr : pairs)
                {
                    int a = pr.first, b = pr.second; double wa = im[a], wb = im[b]; if (wa + wb <= 0) continue; V d = x[a] - x[b]; double l = len(d), R = std::min(selfR, len(rest[a] - rest[b]) > 0 ? selfR : 0.0); if (l >= R || l < 1e-9) continue;
                    V g = d * ((R - l) / l / (wa + wb)); x[a] = x[a] + g * wa; x[b] = x[b] - g * wb;
                    V va = x[a] - q[a], vb = x[b] - q[b], r = (va - vb) * (.10 / (wa + wb)); x[a] = x[a] - r * wa; x[b] = x[b] + r * wb;
                }
                for (int i = 0; i < N; i++)
                {
                    if (im[i] <= 0) continue;
                    for (int k = 0; k < K; k++)
                    {
                        if (mask[i] >> k & 1) continue;
                        const float *A = &cn[(size_t(f0) * K + k) * 8], *B = &cn[(size_t(fr) * K + k) * 8]; double c[8], c_[8];
                        for (int m = 0; m < 8; m++) { c[m] = A[m] + (B[m] - A[m]) * t1; c_[m] = A[m] + (B[m] - A[m]) * t0; }
                        V a{c[0], c[1], c[2]}, b{c[4], c[5], c[6]}, ab = b - a; double L2 = dot(ab, ab), u = L2 > 0 ? std::clamp(dot(x[i] - a, ab) / L2, 0., 1.) : 0;
                        double L = std::sqrt(L2), sl = L > 0 ? (c[7] - c[3]) / L : 0; V pr = a + ab * u; double di = len(x[i] - pr);
                        if (L > 0) { u = std::clamp(u + di * sl / L / std::sqrt(std::max(.05, 1 - sl * sl)), 0., 1.); pr = a + ab * u; di = len(x[i] - pr); }
                        double R = c[3] + (c[7] - c[3]) * u + thick; if (di >= R || di < 1e-9) continue;
                        V n = (x[i] - pr) * (1 / di); double pen = R - di; x[i] = x[i] + n * pen;
                        V a_{c_[0], c_[1], c_[2]}, b_{c_[4], c_[5], c_[6]}; V mv = pr - (a_ + (b_ - a_) * u), sl_ = (x[i] - q[i]) - mv; sl_ = sl_ - n * dot(sl_, n); double st = len(sl_); if (st > 1e-9) x[i] = x[i] - sl_ * std::min(1.0, mu * pen / st);
                    }
                    if (x[i].z < floorZ + thick * .5) { V sl_ = x[i] - q[i]; double pen = floorZ + thick * .5 - x[i].z; x[i].z += pen; sl_.z = 0; double st = len(sl_); if (st > 1e-9) x[i] = x[i] - sl_ * std::min(1.0, muF * pen / st); }
                }
            }
            for (int i = 0; i < N; i++) v[i] = (x[i] - q[i]) * (1 / hs);
        }
        std::vector<float> out(N * 3); for (int i = 0; i < N; i++) { out[i * 3] = float(x[i].x); out[i * 3 + 1] = float(x[i].y); out[i * 3 + 2] = float(x[i].z); }
        fwrite(out.data(), 4, out.size(), o);
    }
    fclose(o); double vm = 0; for (V &a : v) vm = std::max(vm, len(a)); printf("cloth %d particles %d frames, last speed max %.3f m/s\n", N, F, vm);
}
