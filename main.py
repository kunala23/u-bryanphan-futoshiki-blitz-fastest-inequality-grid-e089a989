import os
import sys
sys.setrecursionlimit(10000)

# Precomputed peer lists per N: peers[i] = tuple of cells sharing row/col.
_PEERS = {}
_UNITS = {}


def peers_for(n):
    p = _PEERS.get(n)
    if p is None:
        p = []
        for r in range(n):
            for c in range(n):
                s = [r * n + cc for cc in range(n) if cc != c]
                s += [rr * n + c for rr in range(n) if rr != r]
                p.append(tuple(s))
        _PEERS[n] = p
        units = []
        for r in range(n):
            units.append(tuple(r * n + c for c in range(n)))
        for c in range(n):
            units.append(tuple(r * n + c for r in range(n)))
        _UNITS[n] = units
    return p


def propagate(dom, n, peers, ineq, queue, units=()):
    """Queue-driven propagation. dom: list of bitmasks (bit v set = value v
    possible). ineq[i]: list of (j, i_is_smaller). queue: cells to process.
    Returns False on contradiction."""
    inq = bytearray(n * n)
    stack = []
    for i in queue:
        if not inq[i]:
            inq[i] = 1
            stack.append(i)
    while stack:
        i = stack.pop()
        inq[i] = 0
        di = dom[i]
        if di == 0:
            return False
        if di & (di - 1) == 0:
            # Singleton: remove value from all peers.
            for j in peers[i]:
                dj = dom[j]
                if dj & di:
                    dj &= ~di
                    if dj == 0:
                        return False
                    dom[j] = dj
                    if not inq[j]:
                        inq[j] = 1
                        stack.append(j)
        # Inequality bounds through this cell.
        for j, i_smaller in ineq[i]:
            dj = dom[j]
            if i_smaller:
                # i < j: j > min(i); i < max(j)
                lo = (di & -di).bit_length() - 1  # min value of i
                ndj = dj & ~((1 << (lo + 1)) - 1)
                hi = dj.bit_length() - 1  # max value of j
                ndi = di & ((1 << hi) - 1)
            else:
                # j < i: j < max(i); i > min(j)
                hi = di.bit_length() - 1
                ndj = dj & ((1 << hi) - 1)
                lo = (dj & -dj).bit_length() - 1
                ndi = di & ~((1 << (lo + 1)) - 1)
            if ndj != dj:
                if ndj == 0:
                    return False
                dom[j] = ndj
                if not inq[j]:
                    inq[j] = 1
                    stack.append(j)
            if ndi != di:
                if ndi == 0:
                    return False
                dom[i] = ndi
                di = ndi
                if not inq[i]:
                    inq[i] = 1
                    stack.append(i)
        if not stack and units:
            # Hidden singles: a value with one placement in a row/column
            # must go there. Assign all found, then propagate again.
            assigned = False
            for unit in units:
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                hidden = once & ~twice
                if not hidden:
                    continue
                for i in unit:
                    d = dom[i]
                    h = d & hidden
                    if h and h != d:
                        if h & (h - 1):
                            return False
                        dom[i] = h
                        assigned = True
                        if not inq[i]:
                            inq[i] = 1
                            stack.append(i)
            if not assigned:
                break
    return True


def solve(dom, n, peers, ineq, units, degree):
    # MRV: fewest candidates, tie-break on inequality degree.
    best = -1
    best_key = (99, 99)
    for i, d in enumerate(dom):
        c = d.bit_count()
        if c > 1:
            key = (c, -degree[i])
            if key < best_key:
                best_key = key
                best = i
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        nd = dom[:]
        nd[best] = bit
        if propagate(nd, n, peers, ineq, (best,), units):
            r = solve(nd, n, peers, ineq, units, degree)
            if r is not None:
                return r
    return None


def solve_puzzle(n, givens, ineq_pairs):
    peers = peers_for(n)
    full = (1 << (n + 1)) - 2  # bits 1..n
    dom = [full] * (n * n)
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << v
    ineq = [[] for _ in range(n * n)]
    for a, b in ineq_pairs:  # a < b
        ineq[a].append((b, True))
        ineq[b].append((a, False))
    units = _UNITS[n]
    degree = [len(x) for x in ineq]
    if not propagate(dom, n, peers, ineq, range(n * n), units):
        return dom
    sol = solve(dom, n, peers, ineq, units, degree)
    return sol if sol is not None else dom


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]; pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]; k = nums[pos + 1]; pos += 2
        givens = nums[pos:pos + n * n]; pos += n * n
        pairs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]; pos += 4
            pairs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_puzzle(n, givens, pairs)
        for r in range(n):
            row = sol[r * n:(r + 1) * n]
            out_lines.append(" ".join(str(d.bit_length() - 1) for d in row))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = run(data)
        os.makedirs(out_dir, exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(run(data))


if __name__ == "__main__":
    main()
