# day10_solve.py
# Reads Day10_input.txt and prints the sum of minimal button presses for all machines.

import re
from collections import deque

# parse input file
with open("Day10_input.txt", "r") as f:
    lines = [ln.rstrip("\n") for ln in f if ln.strip()]

line_re = re.compile(r"""^\s*(\[[^\]]+\])\s*((?:\([^\)]*\)\s*)*)(\{[^\}]*\})?\s*$""")
button_re = re.compile(r"\(([^)]*)\)")

def parse_line(ln):
    m = line_re.match(ln)
    if not m:
        raise RuntimeError("Bad line: " + ln)
    pat = m.group(1)[1:-1]
    buttons_blob = m.group(2)
    btns = []
    for b in button_re.findall(buttons_blob):
        b = b.strip()
        if b == "":
            btns.append([])
        else:
            ids = [int(x.strip()) for x in b.split(",") if x.strip()!='']
            btns.append(ids)
    return pat, btns

# Gaussian elimination over GF(2) producing one particular solution and nullspace basis
def gauss_gf2(A, b):
    m = len(A)
    n = len(A[0]) if A else 0
    use_mask = (n <= 60)
    if use_mask:
        rows = []
        for i in range(m):
            mask = 0
            for j in range(n):
                if A[i][j]:
                    mask |= (1 << j)
            rows.append([mask, b[i] & 1])
    else:
        rows = [[A[i][:], b[i] & 1] for i in range(m)]

    row = 0
    pivot = {}
    for col in range(n):
        sel = None
        for r in range(row, m):
            if use_mask:
                if (rows[r][0] >> col) & 1:
                    sel = r; break
            else:
                if rows[r][0][col]:
                    sel = r; break
        if sel is None:
            continue
        if sel != row:
            rows[sel], rows[row] = rows[row], rows[sel]
        pivot[row] = col
        # eliminate other rows
        for r in range(m):
            if r == row: continue
            if use_mask:
                if ((rows[r][0] >> col) & 1):
                    rows[r][0] ^= rows[row][0]
                    rows[r][1] ^= rows[row][1]
            else:
                if rows[r][0][col]:
                    rows[r][1] ^= rows[row][1]
                    for c in range(n):
                        rows[r][0][c] ^= rows[row][0][c]
        row += 1
        if row == m:
            break

    # inconsistency?
    for r in range(m):
        if use_mask:
            if rows[r][0] == 0 and rows[r][1] == 1:
                return False, None, None
        else:
            if all(v == 0 for v in rows[r][0]) and rows[r][1] == 1:
                return False, None, None

    pivot_cols = set(pivot.values())
    x_part = [0]*n
    for r, col in pivot.items():
        x_part[col] = rows[r][1] & 1

    free_cols = [c for c in range(n) if c not in pivot_cols]
    nullspace = []
    for f in free_cols:
        vec = [0]*n
        vec[f] = 1
        for r, pcol in pivot.items():
            if use_mask:
                if (rows[r][0] >> f) & 1:
                    vec[pcol] = 1
            else:
                if rows[r][0][f]:
                    vec[pcol] = 1
        nullspace.append(vec)

    return True, x_part, nullspace

def popcount(x):
    return x.bit_count() if hasattr(x, "bit_count") else bin(x).count("1")

total_presses = 0

for ln in lines:
    pat, buttons = parse_line(ln)
    m = len(pat)
    n = len(buttons)
    A = [[0]*n for _ in range(m)]
    bvec = [1 if ch == '#' else 0 for ch in pat]
    for j, btn in enumerate(buttons):
        for idx in btn:
            if idx < 0 or idx >= m:
                raise RuntimeError("Button index out of range")
            A[idx][j] = 1

    ok, xpart, nulls = gauss_gf2(A, bvec)
    if not ok:
        raise RuntimeError("No solution (unexpected)")

    k = len(nulls)
    best = None

    # if number of variables small enough, use bitmask enumeration for speed
    if n <= 60:
        part_mask = 0
        for j in range(n):
            if xpart[j]:
                part_mask |= (1 << j)
        basis_masks = []
        for vec in nulls:
            mask = 0
            for j in range(n):
                if vec[j]:
                    mask |= (1 << j)
            basis_masks.append(mask)

        if k <= 25:
            best = n+1
            # enumerate all combinations of nullspace basis
            for s in range(1 << k):
                mask = part_mask
                bs = s
                bit = 0
                while bs:
                    lsb = bs & -bs
                    idx = (lsb.bit_length() - 1)
                    mask ^= basis_masks[idx]
                    bs ^= lsb
                wt = popcount(mask)
                if wt < best:
                    best = wt
        else:
            # greedy hill-climb if nullspace large (rare)
            cur = part_mask
            cur_w = popcount(cur)
            improved = True
            while improved:
                improved = False
                for bm in basis_masks:
                    nm = cur ^ bm
                    nw = popcount(nm)
                    if nw < cur_w:
                        cur, cur_w = nm, nw
                        improved = True
            best = cur_w
    else:
        # n > 60: list-based enumeration if k small, else heuristic
        if k <= 25:
            best = n+1
            for s in range(1 << k):
                x = xpart[:]
                for bit in range(k):
                    if (s >> bit) & 1:
                        vec = nulls[bit]
                        for j in range(n):
                            x[j] ^= vec[j]
                wt = sum(x)
                if wt < best:
                    best = wt
        else:
            cur = xpart[:]
            cur_w = sum(cur)
            improved = True
            while improved:
                improved = False
                for vec in nulls:
                    cand = [ (cur[j] ^ vec[j]) for j in range(n) ]
                    nw = sum(cand)
                    if nw < cur_w:
                        cur, cur_w = cand, nw
                        improved = True
            best = cur_w

    total_presses += best

print(total_presses)
