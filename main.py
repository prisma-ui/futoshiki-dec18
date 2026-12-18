import os

# Precomputed tables per grid size N (4..8), built once and reused:
# peers[cell] = row+column mates; LT[v]/GT[v] = value masks below/above v.
TABLES = {}


def tables(n):
    hit = TABLES.get(n)
    if hit is not None:
        return hit
    peers = []
    for r in range(n):
        for c in range(n):
            mates = [r * n + k for k in range(n) if k != c]
            mates += [k * n + c for k in range(n) if k != r]
            peers.append(mates)
    lt = [0] * (n + 2)
    gt = [0] * (n + 2)
    for v in range(1, n + 1):
        lt[v] = (1 << (v - 1)) - 1          # bits of values < v
        gt[v] = ((1 << n) - 1) ^ ((1 << v) - 1)  # bits of values > v
    hit = (peers, lt, gt)
    TABLES[n] = hit
    return hit


def propagate(dom, queue, peers, lt, gt, smaller, bigger):
    # Queue-driven arc consistency. dom[cell] is a bitmask of values
    # still possible (bit v-1 set means value v). A cell that shrinks
    # pushes: a singleton leaves its row and column; an inequality
    # a < b caps a below b's largest value and lifts b above a's
    # smallest. Returns False on a wiped-out domain.
    inqueue = bytearray(len(dom))
    for cell in queue:
        inqueue[cell] = 1
    head = 0
    while head < len(queue):
        cell = queue[head]
        head += 1
        inqueue[cell] = 0
        mask = dom[cell]
        if mask == 0:
            return False
        if mask & (mask - 1) == 0:
            drop = ~mask
            for mate in peers[cell]:
                old = dom[mate]
                if old & mask:
                    new = old & drop
                    if new == 0:
                        return False
                    dom[mate] = new
                    if not inqueue[mate]:
                        inqueue[mate] = 1
                        queue.append(mate)
        low = (mask & -mask).bit_length()   # smallest value left
        high = mask.bit_length()            # largest value left
        for other in bigger[cell]:          # cell < other
            old = dom[other]
            new = old & gt[low]
            if new != old:
                if new == 0:
                    return False
                dom[other] = new
                if not inqueue[other]:
                    inqueue[other] = 1
                    queue.append(other)
        for other in smaller[cell]:         # other < cell
            old = dom[other]
            new = old & lt[high]
            if new != old:
                if new == 0:
                    return False
                dom[other] = new
                if not inqueue[other]:
                    inqueue[other] = 1
                    queue.append(other)
    return True


def search(dom, peers, lt, gt, smaller, bigger):
    # Branch on the cell with fewest values left (MRV); propagation
    # has already forced every singleton, so 2 is the best possible.
    best = -1
    best_count = 99
    for cell, mask in enumerate(dom):
        count = mask.bit_count()
        if 1 < count < best_count:
            best = cell
            best_count = count
            if count == 2:
                break
    if best < 0:
        return dom
    mask = dom[best]
    while mask:
        bit = mask & -mask
        mask ^= bit
        trial = dom[:]
        trial[best] = bit
        if propagate(trial, [best], peers, lt, gt, smaller, bigger):
            solved = search(trial, peers, lt, gt, smaller, bigger)
            if solved is not None:
                return solved
    return None


def solve_puzzle(n, givens, ineqs):
    peers, lt, gt = tables(n)
    full = (1 << n) - 1
    dom = [full] * (n * n)
    smaller = [[] for _ in range(n * n)]
    bigger = [[] for _ in range(n * n)]
    for a, b in ineqs:
        bigger[a].append(b)
        smaller[b].append(a)
    # Inequality chains bound values outright: a cell with a chain of
    # L smaller cells beneath it is at least L+1, and symmetrically at
    # most N minus the longest chain of bigger cells above it.
    below = [-1] * (n * n)
    above = [-1] * (n * n)

    def chain(cell, links, memo):
        if memo[cell] < 0:
            memo[cell] = 0
            for nxt in links[cell]:
                memo[cell] = max(memo[cell], chain(nxt, links, memo) + 1)
        return memo[cell]

    for cell in range(n * n):
        lo = chain(cell, smaller, below) + 1
        hi = n - chain(cell, bigger, above)
        if lo > 1 or hi < n:
            dom[cell] &= ((1 << hi) - 1) ^ ((1 << (lo - 1)) - 1)
    queue = []
    for cell, value in enumerate(givens):
        if value:
            dom[cell] = 1 << (value - 1)
            queue.append(cell)
    # Cells in an inequality also seed the queue: their bounds trim
    # neighbours even before any given is placed.
    seen = bytearray(n * n)
    for cell in queue:
        seen[cell] = 1
    for a, b in ineqs:
        for cell in (a, b):
            if not seen[cell]:
                seen[cell] = 1
                queue.append(cell)
    propagate(dom, queue, peers, lt, gt, smaller, bigger)
    solved = search(dom, peers, lt, gt, smaller, bigger)
    rows = []
    for r in range(n):
        row = solved[r * n : (r + 1) * n]
        rows.append(" ".join(str(mask.bit_length()) for mask in row))
    return rows


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        nums = list(map(int, fh.read().split()))
    i = 1
    out = []
    for _ in range(nums[0]):
        n, k = nums[i], nums[i + 1]
        i += 2
        givens = nums[i : i + n * n]
        i += n * n
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[i : i + 4]
            i += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        out.extend(solve_puzzle(n, givens, ineqs))
    with open("/output/" + name[:-3] + ".out", "w") as fh:
        fh.write("\n".join(out) + "\n")


main()
