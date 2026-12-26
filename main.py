#!/usr/bin/env python3
"""Rush Hour Blitz solver: fewest single-cell slides to bring car A to column 5.

Breadth-first search over positions packed into one integer (3 bits per
vehicle: its offset along its own line).  The frontier also carries the
36-bit occupancy mask of each state, updated incrementally on every slide
(clear the leaving cell, set the entering cell), so expanding a state never
rebuilds occupancy from scratch.  Vehicles whose reachable cells never touch
the reachable cells of A's connected component cannot influence A and are
dropped before the search.
"""
import os
import sys


def solve_one(rows):
    # rows: tuple of 6 bytes objects, each 6 chars.  Collect vehicles.
    # letter -> [min_row, min_col, max_row, max_col]
    info = {}
    for r in range(6):
        row = rows[r]
        for c in range(6):
            ch = row[c]
            if ch != 46:  # '.'
                e = info.get(ch)
                if e is None:
                    info[ch] = [r, c, r, c]
                else:
                    if r > e[2]:
                        e[2] = r
                    if c > e[3]:
                        e[3] = c
    a = info.pop(65)  # 'A', horizontal, row 2, length 2
    apos = a[1]
    if apos == 4:
        return 0
    # vehicles: list of [horiz, fixed_line, length, pos]
    vehs = [[True, 2, 2, apos]]
    for r0, c0, r1, c1 in info.values():
        if r0 == r1:  # horizontal
            if r0 == 2 and c0 > apos + 1:
                return -1  # can never leave row 2; A can never pass it
            vehs.append([True, r0, c1 - c0 + 1, c0])
        else:  # vertical
            vehs.append([False, c0, r1 - r0 + 1, r0])

    # Reachable-cell mask of each vehicle (every cell it can ever occupy).
    reach = []
    for horiz, line, length, _pos in vehs:
        m = 0
        if horiz:
            base = line * 6
            for c in range(6):
                m |= 1 << (base + c)
        else:
            for r in range(6):
                m |= 1 << (r * 6 + line)
        reach.append(m)
    # Connected component of A under reachable-cell overlap.
    keep = [True] + [False] * (len(vehs) - 1)
    comp_mask = reach[0]
    changed = True
    while changed:
        changed = False
        for i in range(1, len(vehs)):
            if not keep[i] and reach[i] & comp_mask:
                keep[i] = True
                comp_mask |= reach[i]
                changed = True
    vehs = [v for v, k in zip(vehs, keep) if k]
    n = len(vehs)

    # Per-vehicle move tables.  For position p:
    #   fwd: enter bit fe[p], leave bit fl[p]   (p < maxp)
    #   bwd: enter bit be[p], leave bit bl[p]   (p > 0)
    tables = []
    state = 0
    occ = 0
    for i, (horiz, line, length, pos) in enumerate(vehs):
        maxp = 6 - length
        fe = [0] * 6
        fl = [0] * 6
        be = [0] * 6
        bl = [0] * 6
        for p in range(6):
            if horiz:
                base = line * 6
                if p < maxp:
                    fe[p] = 1 << (base + p + length)
                    fl[p] = 1 << (base + p)
                if p > 0:
                    be[p] = 1 << (base + p - 1)
                    bl[p] = 1 << (base + p + length - 1)
            else:
                if p < maxp:
                    fe[p] = 1 << ((p + length) * 6 + line)
                    fl[p] = 1 << (p * 6 + line)
                if p > 0:
                    be[p] = 1 << ((p - 1) * 6 + line)
                    bl[p] = 1 << ((p + length - 1) * 6 + line)
        tables.append((3 * i, 1 << (3 * i), maxp, tuple(fe), tuple(fl), tuple(be), tuple(bl)))
        state |= pos << (3 * i)
        if horiz:
            base = line * 6 + pos
            for k in range(length):
                occ |= 1 << (base + k)
        else:
            base = pos * 6 + line
            for k in range(length):
                occ |= 1 << (base + 6 * k)

    if n == 1:
        return 4 - apos

    others = tables[1:]
    # A's forward enter bits by position (row 2, length 2): cell (2, p+2).
    a_fe = tables[0][3]
    a_fl = tables[0][4]
    a_be = tables[0][5]
    a_bl = tables[0][6]

    seen = {state}
    seen_add = seen.add
    frontier = [(state, occ)]
    depth = 0
    while frontier:
        depth += 1
        nxt = []
        nxt_append = nxt.append
        for s, o in frontier:
            # Car A first: reaching position 4 ends the search at this depth.
            p = s & 7
            if p < 4:
                e = a_fe[p]
                if not o & e:
                    if p == 3:
                        return depth
                    ns = s + 1
                    if ns not in seen:
                        seen_add(ns)
                        nxt_append((ns, o ^ a_fl[p] ^ e))
            if p > 0:
                e = a_be[p]
                if not o & e:
                    ns = s - 1
                    if ns not in seen:
                        seen_add(ns)
                        nxt_append((ns, o ^ a_bl[p] ^ e))
            for shift, delta, maxp, fe, fl, be, bl in others:
                p = (s >> shift) & 7
                if p < maxp:
                    e = fe[p]
                    if not o & e:
                        ns = s + delta
                        if ns not in seen:
                            seen_add(ns)
                            nxt_append((ns, o ^ fl[p] ^ e))
                if p > 0:
                    e = be[p]
                    if not o & e:
                        ns = s - delta
                        if ns not in seen:
                            seen_add(ns)
                            nxt_append((ns, o ^ bl[p] ^ e))
        frontier = nxt
    return -1


def solve_data(data):
    toks = data.split()
    if not toks:
        return b""
    t = int(toks[0])
    out = []
    idx = 1
    for _ in range(t):
        rows = toks[idx:idx + 6]
        idx += 6
        out.append(str(solve_one(rows)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    try:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    except OSError:
        names = []
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            result = solve_data(data)
            with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
                fh.write(result)
    else:
        # Local check only: grading always mounts /input (stdin is closed).
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.buffer.write(solve_data(data))


if __name__ == "__main__":
    main()
