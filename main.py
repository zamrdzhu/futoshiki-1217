import os
import sys
sys.setrecursionlimit(10000)


_GEOMETRY = {}


def _geometry(n):
    got = _GEOMETRY.get(n)
    if got is not None:
        return got
    peers = []
    for r in range(n):
        for c in range(n):
            ps = []
            base = r * n
            for k in range(n):
                if k != c:
                    ps.append(base + k)
                if k != r:
                    ps.append(k * n + c)
            peers.append(tuple(ps))
    units = []
    for r in range(n):
        units.append(tuple(range(r * n, r * n + n)))
    for c in range(n):
        units.append(tuple(r * n + c for r in range(n)))
    full = (1 << n) - 1
    # above[v] = bits for values > v ; below[v] = bits for values < v
    above = [full & ~((1 << v) - 1) for v in range(n + 1)]
    below = [(1 << (v - 1)) - 1 if v else 0 for v in range(n + 1)]
    got = (tuple(peers), tuple(units), above, below)
    _GEOMETRY[n] = got
    return got


def solve_one(n, givens, ineq):
    nn = n * n
    full = (1 << n) - 1
    peers, units, above, below = _geometry(n)

    smaller = [[] for _ in range(nn)]  # cells that must be > i
    larger = [[] for _ in range(nn)]   # cells that must be < i
    degree = [0] * nn
    for a, b in ineq:
        smaller[a].append(b)
        larger[b].append(a)
        degree[a] += 1
        degree[b] += 1

    # Longest inequality chains give initial value bounds for every cell:
    # a cell with L cells forced below it is at least L+1, and a cell with
    # U cells forced above it is at most n-U.
    lo = [1] * nn
    hi = [n] * nn
    for _ in range(nn):
        changed = False
        for a, b in ineq:
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1
                changed = True
        if not changed:
            break

    masks = [0] * nn
    for i in range(nn):
        g = givens[i]
        if g:
            masks[i] = 1 << (g - 1)
        else:
            masks[i] = full & ~((1 << (lo[i] - 1)) - 1) & ((1 << hi[i]) - 1)

    def propagate(masks, queue):
        while True:
            while queue:
                i = queue.pop()
                m = masks[i]
                if not m:
                    return False
                if m & (m - 1) == 0:
                    for p in peers[i]:
                        pm = masks[p]
                        if pm & m:
                            pm &= ~m
                            if not pm:
                                return False
                            masks[p] = pm
                            queue.append(p)
                # i < j  =>  j > min(i)
                keep = above[(m & -m).bit_length()]
                for j in smaller[i]:
                    jm = masks[j]
                    new = jm & keep
                    if new != jm:
                        if not new:
                            return False
                        masks[j] = new
                        queue.append(j)
                # j < i  =>  j < max(i)
                keep = below[m.bit_length()]
                for j in larger[i]:
                    jm = masks[j]
                    new = jm & keep
                    if new != jm:
                        if not new:
                            return False
                        masks[j] = new
                        queue.append(j)
            # Hidden singles: a value that fits in only one cell of a
            # row or column must go there.
            forced = None
            for unit in units:
                cnt = [0] * (n + 1)
                pos = [0] * (n + 1)
                for cell in unit:
                    m = masks[cell]
                    while m:
                        b = m & -m
                        v = b.bit_length()
                        cnt[v] += 1
                        pos[v] = cell
                        m ^= b
                for v in range(1, n + 1):
                    cv = cnt[v]
                    if cv == 0:
                        return False
                    if cv == 1:
                        cell = pos[v]
                        bit = 1 << (v - 1)
                        if masks[cell] != bit:
                            if forced is None:
                                forced = {}
                            prev = forced.get(cell)
                            if prev is not None and prev != bit:
                                return False
                            forced[cell] = bit
            if not forced:
                return True
            for cell, bit in forced.items():
                masks[cell] = bit
                queue.append(cell)

    def search(masks):
        # Branch on the undecided cell with fewest candidates (MRV),
        # breaking ties toward the most inequality-constrained cell.
        best = -1
        best_cnt = n + 1
        best_deg = -1
        for i in range(nn):
            m = masks[i]
            c = m.bit_count()
            if 1 < c < best_cnt or (c == best_cnt and degree[i] > best_deg):
                best = i
                best_cnt = c
                best_deg = degree[i]
                if c == 2 and degree[i] >= 4:
                    break
        if best < 0:
            return masks
        m = masks[best]
        while m:
            b = m & -m
            m ^= b
            child = masks[:]
            child[best] = b
            if propagate(child, [best]):
                got = search(child)
                if got is not None:
                    return got
        return None

    if not propagate(masks, list(range(nn))):
        return None
    solved = search(masks)
    return [m.bit_length() for m in solved]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for entry in os.listdir(in_dir):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is None:
        data = sys.stdin.buffer.read()
        to_stdout = True
    else:
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        to_stdout = False

    nums = iter(map(int, data.split()))
    t = next(nums, 0)
    out = []
    for _ in range(t):
        n = next(nums)
        k = next(nums)
        givens = [next(nums) for _ in range(n * n)]
        ineq = []
        for _ in range(k):
            r1 = next(nums); c1 = next(nums); r2 = next(nums); c2 = next(nums)
            ineq.append((r1 * n + c1, r2 * n + c2))
        grid = solve_one(n, givens, ineq)
        for r in range(n):
            out.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    text = "\n".join(out) + ("\n" if out else "")
    if to_stdout:
        sys.stdout.write(text)
    else:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
