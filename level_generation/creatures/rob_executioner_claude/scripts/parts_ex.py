"""Executioner part rules for clean_ex.py (piece centre c, box lo..hi, vertex count n, in the devil frame, floor -1.368,
front -y). The Meshy Executioner comes in many pieces: the skin is split into torso with arms (largest), legs with
hips, head, hands with wrist bands, bare feet; armour: collar and shoulder plates, chest skull/pentagram piece,
greaves, eyes, ~30 hanging skirt strips (pteruges) and the gold studs at their ends.
Labels as the archdevil's rig_ad.py reads them: 1 skin, 2 horns, 3 rigid torso pieces, 4 shoulder plates,
8 small head pieces, 9 greaves, 11 skirt strips (thigh share halved below the belt), 12 strip studs."""
OPEN_PARTS = (4, 11, 12, 99)


def classify(is_main, c, lo, hi, n):
    sz = hi - lo
    if is_main:
        return 1
    if c[2] > 0.6 and abs(c[0]) > 0.08 and n >= 100:
        return 2                                            # horns
    if n >= 300:
        if c[2] > 0.5 and abs(c[0]) < 0.1:
            return 1                                        # head
        if c[2] > 0.3 and sz[0] > 0.4:
            return 4                                        # collar and shoulder plates
        if c[2] > 0.0 and sz[0] < 0.25 and abs(c[0]) < 0.1:
            return 3                                        # chest skull / pentagram
        if -1.2 < c[2] < -0.75 and sz[2] < 0.6:
            return 9                                        # greave
        return 1                                            # legs, hands, feet
    if c[2] > 0.45 and abs(c[0]) < 0.12:
        return 8                                            # eyes, teeth
    if c[2] > 0.3 and abs(c[0]) > 0.15:
        return 4                                            # shoulder spikes
    if c[2] > -0.1 and abs(c[0]) < 0.12 and sz[2] < 0.1:
        return 3                                            # cuirass studs
    if -0.75 < c[2] < -0.3 and sz[2] < 0.2:
        return 12                                           # strip studs
    if -1.2 < c[2] < -0.75:
        return 9                                            # greave bits
    return 11                                               # skirt strips, front flap
