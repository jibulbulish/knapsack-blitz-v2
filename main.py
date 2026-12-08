import os, sys
from bisect import bisect_right
from itertools import accumulate
from operator import itemgetter

g0 = itemgetter(0)
g1 = itemgetter(1)
INF = float('inf')

_CC = {}


def _cc(l, B):
    c = _CC.get((l, B))
    if c is None:
        m = (1 << B) - 1
        o = ((1 << (l * B)) - 1) // m
        c = (o, o << (B - 1), (1 << (l * B)) - 1, m)
        _CC[(l, B)] = c
    return c


def dp_cap(it, W, tv):
    B = tv.bit_length() + 1
    ones, hi, mask, lm = _cc(W + 1, B)
    dp = 0
    b1 = B - 1
    von = {}
    for w, v in it:
        vo = von.get(v)
        if vo is None:
            vo = v * ones
            von[v] = vo
        cand = ((dp + vo) << (w * B)) & mask
        d = (dp + hi) - cand
        g = d & hi
        s = g - (g >> b1)
        dp = cand + (d & s)
    return (dp >> (W * B)) & lm


def dp_val(it, tv, tw, W):
    K = tw.bit_length()
    B = K + 3
    ones, hi, mask, lm = _cc(tv + 1, B)
    inf = 1 << K
    dp = (inf * ones) ^ inf
    b1 = B - 1
    won = {}
    li = {}
    for w, v in it:
        wo = won.get(w)
        if wo is None:
            wo = w * ones
            won[w] = wo
        l = li.get(v)
        if l is None:
            l = inf * (((1 << (v * B)) - 1) // lm)
            li[v] = l
        ad = (((dp + wo) << (v * B)) & mask) | l
        d = (ad + hi) - dp
        g = d & hi
        s = g - (g >> b1)
        dp = ad - (d & s)
    wc = W if W < tw else tw
    ok = ((wc * ones + hi) - dp) & hi
    return ((ok >> b1).bit_length() - 1) // B


def mitm(it, W):
    n = len(it)
    h = n // 2
    lw = [0]
    lv = [0]
    for w, v in it[:h]:
        lw += [x + w for x in lw]
        lv += [x + v for x in lv]
    pairs = sorted(zip(lw, lv))
    fw = []
    fv = []
    best = -1
    for a, b in pairs:
        if a > W:
            break
        if b > best:
            best = b
            fw.append(a)
            fv.append(b)
    rw = [0]
    rv = [0]
    for w, v in it[h:]:
        rw += [x + w for x in rw]
        rv += [x + v for x in rv]
    ans = 0
    br = bisect_right
    for a, b in zip(rw, rv):
        if a > W:
            continue
        i = br(fw, W - a) - 1
        if i >= 0:
            t = b + fv[i]
            if t > ans:
                ans = t
    return ans


def frontier(it, W):
    fr = [(0, 0)]
    for w, v in it:
        new = [(a + w, b + v) for (a, b) in fr if a + w <= W]
        if not new:
            continue
        merged = sorted(fr + new)
        out = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                out.append((a, b))
        fr = out
    return fr[-1][1] if fr else 0


def group_by_weight(it, W):
    if W <= 20000:
        bk = [[] for _ in range(W + 1)]
        for w, v in it:
            if w <= W and v:
                bk[w].append(v)
        out = []
        for w in range(1, W + 1):
            vs = bk[w]
            if vs:
                k = W // w
                if len(vs) > k:
                    vs.sort(reverse=True)
                    del vs[k:]
                out.extend((w, v) for v in vs)
        return out
    by = {}
    for w, v in it:
        if w <= W and v:
            d = by.get(w)
            if d is None:
                by[w] = [v]
            else:
                d.append(v)
    out = []
    for w, vs in by.items():
        k = W // w
        if len(vs) > k:
            vs.sort(reverse=True)
            vs = vs[:k]
        out.extend((w, v) for v in vs)
    return out


def group_by_value(it, tv):
    by = {}
    for w, v in it:
        d = by.get(v)
        if d is None:
            by[v] = [w]
        else:
            d.append(w)
    out = []
    for v, ws in by.items():
        k = tv // v
        if len(ws) > k:
            ws.sort()
            ws = ws[:k]
        out.extend((w, v) for w in ws)
    return out


def peg_fix(it, W):
    cur = list(it)
    cap = W
    off = 0
    for _ in range(2):
        n = len(cur)
        if n < 20:
            break
        tw = sum(map(g0, cur))
        tv = sum(map(g1, cur))
        if tw <= cap:
            return [], cap, off + tv
        srt = sorted(cur, key=lambda p: p[1] / p[0], reverse=True)
        for _ in range(6):
            sw = False
            for i in range(n - 1):
                a = srt[i]
                b = srt[i + 1]
                if a[1] * b[0] < b[1] * a[0]:
                    srt[i] = b
                    srt[i + 1] = a
                    sw = True
            if not sw:
                break
        else:
            from functools import cmp_to_key
            srt = sorted(srt, key=cmp_to_key(lambda a, b: b[1] * a[0] - a[1] * b[0]))
        ws = [p[0] for p in srt]
        vs = [p[1] for p in srt]
        pw = list(accumulate(ws, initial=0))
        pv = list(accumulate(vs, initial=0))
        k = bisect_right(pw, cap) - 1
        if k >= n:
            return [], cap, off + tv
        wb = ws[k]
        vb = vs[k]
        rem = cap - pw[k]
        lb = pv[k]
        g = pv[k]
        r = rem
        for i in range(k + 1, n):
            if ws[i] <= r:
                r -= ws[i]
                g += vs[i]
        if g > lb:
            lb = g
        mv = max(vs)
        if mv > lb:
            lb = mv
        gap = pv[k] * wb + rem * vb - lb * wb
        if gap < 0:
            break
        fw = 0
        fv = 0
        core = []
        ch = False
        for w, v in srt:
            if w * vb - v * wb > gap:
                ch = True
                continue
            if v * wb - w * vb > gap:
                ch = True
                fw += w
                fv += v
                continue
            core.append((w, v))
        if not ch:
            break
        off += fv
        cap -= fw
        cur = core
        if not cur:
            return [], cap, off
    return cur, cap, off


def solve2(it, W, tw, tv):
    if tw <= W:
        return tv
    n = len(it)
    if n > 3 * W and W <= 100000:
        it = group_by_weight(it, W)
        n = len(it)
        tw = sum(map(g0, it))
        tv = sum(map(g1, it))
        if tw <= W:
            return tv
    if n > 3 * tv and tv <= 100000:
        it = group_by_value(it, tv)
        n = len(it)
        tw = sum(map(g0, it))
        tv = sum(map(g1, it))
        if tw <= W:
            return tv
    off = 0
    if n >= 20:
        core, cap, off = peg_fix(it, W)
        it = core
        W = cap
        if not it:
            return off
        n = len(it)
        tw = sum(map(g0, it))
        tv = sum(map(g1, it))
        if tw <= W:
            return off + tv
    bc = tv.bit_length() + 1
    cb = (W + 1) * bc
    cc = n * cb / 30.0 if cb <= 4000000 else INF
    bv = tw.bit_length() + 3
    vb = (tv + 1) * bv
    vc = n * vb / 30.0 if vb <= 4000000 else INF
    mc = (1 << (n // 2 + 1)) * 30.0 if n <= 34 else INF
    if cc <= vc and cc <= mc and cc < INF:
        return off + dp_cap(it, W, tv)
    if vc <= mc and vc < INF:
        return off + dp_val(it, tv, tw, W)
    if mc < INF:
        return off + mitm(it, W)
    return off + frontier(it, W)


def solve_case(items, W):
    us = [(w, v) for w, v in items if w <= W and v > 0]
    if not us:
        return 0
    return solve2(us, W, sum(map(g0, us)), sum(map(g1, us)))


def main():
    try:
        names = sorted(os.listdir('/input'))
    except OSError:
        names = []
    if names:
        fn = names[0]
        stem = fn[:-3] if fn.endswith('.in') else fn
        with open('/input/' + fn, 'rb') as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()
        stem = 'out'
    nums = list(map(int, data.split()))
    if not nums:
        return
    t = nums[0]
    p = 1
    out = []
    for _ in range(t):
        n = nums[p]
        W = nums[p + 1]
        p += 2
        if n == 0:
            out.append('0')
            continue
        ws = nums[p:p + 2 * n:2]
        vs = nums[p + 1:p + 2 * n:2]
        p += 2 * n
        if n > 3 * W and W <= 100000:
            it = group_by_weight(list(zip(ws, vs)), W)
            if not it:
                out.append('0')
                continue
            tw = sum(map(g0, it))
            tv = sum(map(g1, it))
            out.append(str(tv if tw <= W else solve2(it, W, tw, tv)))
            continue
        if max(ws) <= W:
            tw = sum(ws)
            tv = sum(vs)
            if tw <= W:
                out.append(str(tv))
                continue
        it = [(w, v) for w, v in zip(ws, vs) if w <= W and v > 0]
        if not it:
            out.append('0')
            continue
        tw = sum(map(g0, it))
        tv = sum(map(g1, it))
        out.append(str(tv if tw <= W else solve2(it, W, tw, tv)))
    try:
        os.makedirs('/output', exist_ok=True)
        with open('/output/' + stem + '.out', 'w') as f:
            f.write('\n'.join(out) + '\n')
    except OSError:
        sys.stdout.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
