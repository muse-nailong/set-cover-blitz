import os, sys
sys.setrecursionlimit(10000)

def solve_one(U, sets):
    full = (1 << U) - 1
    uniq = list({s for s in sets if s})
    uniq.sort(key=lambda s: -s.bit_count())
    kept = []
    for s in uniq:
        if any(s | k == k for k in kept):
            continue
        kept.append(s)
    sets = kept
    union = 0
    for s in sets: union |= s
    if union != full:
        return -1
    cover = [[] for _ in range(U)]
    for s in sets:
        m = s
        while m:
            lsb = m & -m
            cover[lsb.bit_length() - 1].append(s)
            m ^= lsb
    neigh = [0] * U
    for e in range(U):
        m = 0
        for s in cover[e]: m |= s
        neigh[e] = m
    maxsize = max(s.bit_count() for s in sets)
    uncovered, ub = full, 0
    while uncovered:
        s = max(sets, key=lambda s: (s & uncovered).bit_count())
        uncovered &= ~s; ub += 1
    best = [ub]
    seen = {}
    order = sorted(range(U), key=lambda e: len(cover[e]))

    def lower_bound(uncovered):
        cnt, blocked = 0, 0
        for e in order:
            bit = 1 << e
            if uncovered & bit and not (blocked & bit):
                cnt += 1
                blocked |= neigh[e]
        bits = uncovered.bit_count()
        return max(cnt, -(-bits // maxsize))

    def search(uncovered, depth):
        if not uncovered:
            if depth < best[0]: best[0] = depth
            return
        if depth + lower_bound(uncovered) >= best[0]:
            return
        prev = seen.get(uncovered)
        if prev is not None and prev <= depth:
            return
        seen[uncovered] = depth
        chosen_sets = None
        m = uncovered
        while m:
            lsb = m & -m; e = lsb.bit_length() - 1; m ^= lsb
            cs = cover[e]
            if chosen_sets is None or len(cs) < len(chosen_sets):
                chosen_sets = cs
                if len(cs) <= 2: break
        for s in sorted(chosen_sets, key=lambda s: -(s & uncovered).bit_count()):
            search(uncovered & ~s, depth + 1)

    search(full, 0)
    return best[0]

def solve_bytes(data):
    nums = list(map(int, data.split()))
    if not nums: return ""
    it = iter(nums); t = next(it); out = []
    for _ in range(t):
        try: U = next(it); M = next(it)
        except StopIteration: break
        sets = []
        for _ in range(M):
            k = next(it); mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            sets.append(mask)
        out.append(str(solve_one(U, sets)))
    return "\n".join(out) + ("\n" if out else "")

def main():
    I = os.environ.get("MAKEFUN_INPUT_DIR", "/input"); O = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    files = sorted(f for f in os.listdir(I) if f.endswith(".in")) if os.path.isdir(I) else []
    if files:
        os.makedirs(O, exist_ok=True)
        for f in files:
            with open(os.path.join(I, f), "rb") as fh: data = fh.read()
            with open(os.path.join(O, f[:-3] + ".out"), "w") as fh: fh.write(solve_bytes(data))
    else:
        sys.stdout.write(solve_bytes(sys.stdin.buffer.read()))

if __name__ == "__main__":
    main()
