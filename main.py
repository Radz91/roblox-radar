"""Undervisited Radar: rank eligible games likely to pass 100k visits in 30 days.

Reads /input/<id>.in, writes /output/<id>.out (one file per snapshot found).
Standard library only; deterministic.
"""
import json
import math
import os
import sys

JUMP = math.log(4)
VIRAL = 0.1
LIMIT = 25000
TARGET = 100000


def slope(y):
    n = len(y)
    if n < 2:
        return 0.0, 0.0
    xm = (n - 1) / 2
    ym = sum(y) / n
    sxx = sum((i - xm) ** 2 for i in range(n))
    sxy = sum((i - xm) * (v - ym) for i, v in enumerate(y))
    b = sxy / sxx
    syy = sum((v - ym) ** 2 for v in y)
    r2 = sxy * sxy / (sxx * syy) if syy > 0 else 0.0
    return b, r2


def drift(games):
    """Platform drift: trimmed mean of 14-day log slopes of established games, per week."""
    s = sorted(slope([math.log(v + 1) for v in g["daily_visits"]])[0]
               for g in games if g["visits"] >= LIMIT and g["days_since_release"] > 30)
    if len(s) < 8:
        return 0.0
    k = len(s) // 4
    mid = s[k:len(s) - k]
    return 7 * sum(mid) / len(mid)


def features(g, d):
    dv = g["daily_visits"]
    age = g["days_since_release"]
    n = max(1, min(age, len(dv)))
    act = dv[-n:]
    p = act.index(max(act))
    jump = 0.0
    if p >= 3:
        pre = sorted(act[:p])
        jump = math.log((act[p] + 1) / (pre[len(pre) // 2] + 1))
        if jump > JUMP:
            # one-day spike: fades back to the pre-spike level
            act = act[:p] + [pre[len(pre) // 2]] * (n - p)
    lg = [math.log(v + 1) for v in act]
    s7, r7 = slope(lg[-7:])
    s10, r10 = slope(lg[-10:])
    s14, r14 = slope(lg)
    base = sum(act[-3:]) / len(act[-3:]) + 1
    prev = sorted(act[:-1])
    med = prev[len(prev) // 2] + 1 if prev else base
    spike = math.log((max(act) + 1) / med) if prev else 0.0
    drop = math.log(base / (max(act) + 1))
    need = TARGET - g["visits"]
    gr = max(-0.15, min(0.3, 0.5 * s7 + 0.5 * s10)) if n >= 4 else 0.0
    fav = g["favorites"] / max(1, g["visits"])
    new = 1.0 if n <= 4 else 0.0
    old = 1.0 - new
    lb = math.log(base / need * 30)
    return [
        1.0,
        lb,
        gr * 10,
        r10 * old,
        spike,
        new,
        math.log(n),
        fav * 10,
        math.log(g["avg_session_min"] + 1),
        d * 5,
        d * 5 * new,
        s14 * 10 * old,
        r14 * s14 * 10 * old,
        drop,
        lb * new,
        fav * 10 * new,
        math.log(g["avg_session_min"] + 1) * new,
        jump,
    ]


# logistic weights fitted on the kit's 12 practice weeks (L2 = 5)
W = [-4.248, 1.1798, 0.4477, -0.3787, 0.4583, -0.0469, -0.0974, 0.5947, 0.8323, 0.8963, 0.5298, 0.7877, 0.4424, -0.0272, -0.1793, 0.1786, 0.1386, 0.1399]


def score(z):
    return 1 / (1 + math.exp(-max(-30, min(30, z))))


def rank(snap, w=W, cut=-0.11, conf=0.0, kmax=10, fixed=0):
    games = snap["games"]
    d = drift(games)
    if d < cut:
        return []
    el = [g for g in games if g["visits"] < LIMIT]
    sc = []
    for g in el:
        f = features(g, d)
        sc.append((score(sum(a * b for a, b in zip(w, f))), g["id"]))
    sc.sort(key=lambda t: (-t[0], t[1]))
    if fixed:
        return [i for _, i in sc[:fixed]]
    if not sc or sc[0][0] < conf:
        return []
    if d > VIRAL:
        # viral week: over 10 breakouts, so the divisor is fixed and every pick can only add
        return [i for _, i in sc[:10]]
    return choose(sc, kmax)


def choose(sc, kmax):
    """Pick list length maximizing expected score under independent probabilities."""
    ps = [p for p, _ in sc[:kmax]]
    exp_n = sum(p for p, _ in sc)
    best, bk = -1.0, 1
    for k in range(1, len(ps) + 1):
        gain = sum(ps[i] / math.log2(i + 2) for i in range(k))
        m = min(10, max(k, round(exp_n)))
        norm = sum(1 / math.log2(i + 2) for i in range(m))
        if gain / norm > best:
            best, bk = gain / norm, k
    return [i for _, i in sc[:bk]]


def main():
    ind = sys.argv[1] if len(sys.argv) > 1 else "/input"
    outd = sys.argv[2] if len(sys.argv) > 2 else "/output"
    os.makedirs(outd, exist_ok=True)
    for name in sorted(os.listdir(ind)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(ind, name), encoding="utf-8-sig") as fh:
            snap = json.load(fh)
        try:
            ids = rank(snap)
        except Exception:
            ids = []
        with open(os.path.join(outd, name[:-3] + ".out"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"ranked": ids}) + "\n")


if __name__ == "__main__":
    main()
