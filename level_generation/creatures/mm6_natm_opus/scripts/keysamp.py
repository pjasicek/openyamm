"""reading glTF accessors and resampling keys with monotone cubic curves (from our own guard rebuild)"""
import numpy as np
def pchip(t, y, tq):
    """Monotone cubic interpolation per column (Fritsch-Carlson)."""
    t = np.asarray(t, float)
    y = np.asarray(y, float)
    if len(t) == 1:
        return np.repeat(y[:1], len(tq), 0)
    h = np.diff(t)
    d = np.diff(y, axis=0) / h[:, None]
    m = np.zeros_like(y)
    m[0], m[-1] = d[0], d[-1]
    for k in range(1, len(t) - 1):
        a, b = d[k - 1], d[k]
        w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
        with np.errstate(divide='ignore', invalid='ignore'):
            mk = (w1 + w2) / (w1 / a + w2 / b)
        mk[(a * b) <= 0] = 0
        m[k] = np.nan_to_num(mk)
    tq = np.clip(tq, t[0], t[-1])
    idx = np.clip(np.searchsorted(t, tq, side='right') - 1, 0, len(t) - 2)
    hh = h[idx][:, None]
    s = ((tq - t[idx]) / h[idx])[:, None]
    h00, h10 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s
    h01, h11 = -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
    return h00 * y[idx] + h10 * hh * m[idx] + h01 * y[idx + 1] + h11 * hh * m[idx + 1]




def read(g, acc_index):
    acc = g.accessors[acc_index]
    bv = g.bufferViews[acc.bufferView]
    data = g.binary_blob()
    n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[acc.type]
    off = (bv.byteOffset or 0) + (acc.byteOffset or 0)
    stride = bv.byteStride or 4 * n
    raw = np.frombuffer(data, dtype=np.uint8, count=stride * (acc.count - 1) + 4 * n, offset=off)
    out = np.lib.stride_tricks.as_strided(raw.view(np.float32), shape=(acc.count, n), strides=(stride, 4)) \
        if stride != 4 * n else raw.view(np.float32).reshape(acc.count, n)
    return np.array(out, dtype=np.float64)




def quat_continuous(q):
    q = q.copy()
    for k in range(1, len(q)):
        if np.dot(q[k], q[k - 1]) < 0:
            q[k] = -q[k]
    return q




def qnorm(q):
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


