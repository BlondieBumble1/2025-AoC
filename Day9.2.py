# day9_part2_compressed.py
from collections import deque

# --- read ordered red points ---
reds = []
with open("Day9_input.txt", "r") as f:
    for ln in f:
        s = ln.strip()
        if not s:
            continue
        x_str, y_str = s.split(",")
        reds.append((int(x_str), int(y_str)))
if not reds:
    raise RuntimeError("No input points")

# --- build coordinate cut points for compression ---
# For any integer-range segment [a .. b] inclusive, the edges where the cell layout changes
# are at a and b+1. We'll include x and x+1 for all red points and all segment endpoints.
xs_set = set()
ys_set = set()

n = len(reds)
for i in range(n):
    x1, y1 = reds[i]
    x2, y2 = reds[(i+1) % n]
    # include the single red tile coordinate and the half-open endpoint (coord+1)
    xs_set.add(x1); xs_set.add(x1 + 1)
    ys_set.add(y1); ys_set.add(y1 + 1)
    xs_set.add(x2); xs_set.add(x2 + 1)
    ys_set.add(y2); ys_set.add(y2 + 1)
    # for a segment between (x1,y1) and (x2,y2), include the +1 of the far endpoint as cut
    if x1 == x2:
        # vertical segment occupies y in [min..max] inclusive -> include max+1 already above
        pass
    elif y1 == y2:
        pass
    else:
        raise RuntimeError("Input guarantees consecutive red tiles are axis-aligned")

# Add a 1-cell padding around bounding box so outside flood-fill can start
xs_all = sorted(xs_set)
ys_all = sorted(ys_set)
minx, maxx = min(xs_all), max(xs_all)
miny, maxy = min(ys_all), max(ys_all)
# include padding cut points
xs_set.add(minx - 1); xs_set.add(maxx + 1)
ys_set.add(miny - 1); ys_set.add(maxy + 1)

xs = sorted(xs_set)
ys = sorted(ys_set)

# Build mapping value -> index for cut points
x_to_idx = {x: i for i, x in enumerate(xs)}
y_to_idx = {y: i for i, y in enumerate(ys)}

# Number of compressed cells in each dimension:
W = len(xs) - 1  # columns
H = len(ys) - 1  # rows

# cell (r,c) corresponds to original x in [ xs[c] .. xs[c+1]-1 ], y in [ ys[r] .. ys[r+1]-1 ]
# width of column c: xs[c+1] - xs[c], height of row r: ys[r+1] - ys[r]

# Sanity check size
if W <= 0 or H <= 0 or W * H > 50_000_000:
    raise RuntimeError(f"Compressed grid too large: W={W}, H={H}, area={W*H}")

# --- build compressed grid: 0 empty, 1 green, 2 red ---
grid = [[0] * W for _ in range(H)]

def coord_to_cell(x, y):
    """Given integer tile coordinate (x,y) return compressed cell indices (r,c)
       where that single tile lives: we find c such that xs[c] == x (cut point exists for x).
       Because we included x and x+1 for every tile coordinate, xs must contain x exactly.
    """
    c = x_to_idx[x]
    r = y_to_idx[y]
    # the tile at (x,y) is inside compressed cell (r, c) which spans x..x or possibly larger,
    # but because we made cuts exactly at x and x+1, that compressed cell will have width>=1.
    return r, c

# mark red tiles: for each red at (x,y) mark the compressed cell that contains that tile
for x, y in reds:
    r, c = coord_to_cell(x, y)
    if not (0 <= r < H and 0 <= c < W):
        raise RuntimeError("Red tile outside compressed grid")
    grid[r][c] = 2

# mark boundary green segments between consecutive reds (wrap)
for i in range(n):
    x1, y1 = reds[i]
    x2, y2 = reds[(i + 1) % n]
    if x1 == x2:
        # vertical: constant x -> find column index c such that xs[c] == x1
        c = x_to_idx[x1]
        y_start = min(y1, y2)
        y_end = max(y1, y2)
        # cover tiles y in [y_start .. y_end] inclusive -> compressed rows r from index(y_start) to index(y_end+1)-1
        r0 = y_to_idx[y_start]
        r1 = y_to_idx[y_end + 1]  # exclusive
        for r in range(r0, r1):
            if grid[r][c] != 2:
                grid[r][c] = 1
    else:
        # horizontal: constant y
        r = y_to_idx[y1]
        x_start = min(x1, x2)
        x_end = max(x1, x2)
        c0 = x_to_idx[x_start]
        c1 = x_to_idx[x_end + 1]  # exclusive
        for c in range(c0, c1):
            if grid[r][c] != 2:
                grid[r][c] = 1

# --- flood fill from outside to find exterior empty cells (treat red/green as walls) ---
from collections import deque
seen = [[False] * W for _ in range(H)]
q = deque()

# enqueue all boundary compressed cells
for c in range(W):
    q.append((0, c)); q.append((H - 1, c))
for r in range(H):
    q.append((r, 0)); q.append((r, W - 1))

while q:
    r, c = q.popleft()
    if r < 0 or r >= H or c < 0 or c >= W:
        continue
    if seen[r][c]:
        continue
    # we flood only empty cells; treat non-empty (1 or 2) as walls
    if grid[r][c] != 0:
        seen[r][c] = True
        continue
    seen[r][c] = True
    # neighbors
    if r - 1 >= 0 and not seen[r - 1][c]:
        q.append((r - 1, c))
    if r + 1 < H and not seen[r + 1][c]:
        q.append((r + 1, c))
    if c - 1 >= 0 and not seen[r][c - 1]:
        q.append((r, c - 1))
    if c + 1 < W and not seen[r][c + 1]:
        q.append((r, c + 1))

# any empty cell not seen is interior -> becomes green
for r in range(H):
    for c in range(W):
        if grid[r][c] == 0 and not seen[r][c]:
            grid[r][c] = 1

# --- build prefix-sum of valid AREA (green or red) ---
# weight of cell (r,c) in original tile count:
widths = [xs[c+1] - xs[c] for c in range(W)]
heights = [ys[r+1] - ys[r] for r in range(H)]

# ps of areas: ps[r+1][c+1] stores sum area of valid cells in rectangle 0..r,0..c
ps = [[0] * (W + 1) for _ in range(H + 1)]
for r in range(H):
    row_acc = 0
    for c in range(W):
        valid = 1 if grid[r][c] in (1, 2) else 0
        area = widths[c] * heights[r] if valid else 0
        row_acc += area
        ps[r + 1][c + 1] = ps[r][c + 1] + row_acc

def area_sum_in_rect(c0, c1_ex, r0, r1_ex):
    """Sum area of compressed cells with columns [c0..c1_ex-1] and rows [r0..r1_ex-1]."""
    return ps[r1_ex][c1_ex] - ps[r0][c1_ex] - ps[r1_ex][c0] + ps[r0][c0]

# --- helper to translate original inclusive coordinates to compressed index ranges ---
def x_interval_indices(x_left, x_right):
    # left inclusive at x_left, right inclusive at x_right
    c0 = x_to_idx[x_left]
    c1_ex = x_to_idx[x_right + 1]
    return c0, c1_ex

def y_interval_indices(y_top, y_bottom):
    r0 = y_to_idx[y_top]
    r1_ex = y_to_idx[y_bottom + 1]
    return r0, r1_ex

# --- iterate unordered red pairs and check rectangles ---
m = len(reds)
max_area = 0
pairs_checked = 0
total_pairs = m * (m - 1) // 2

for i in range(m):
    x1, y1 = reds[i]
    for j in range(i + 1, m):
        x2, y2 = reds[j]
        pairs_checked += 1
        if x1 == x2 or y1 == y2:
            continue
        left = min(x1, x2); right = max(x1, x2)
        top = min(y1, y2); bottom = max(y1, y2)
        # candidate true tile area (inclusive)
        candidate_area = (right - left + 1) * (bottom - top + 1)
        if candidate_area <= max_area:
            continue
        # map to compressed index ranges
        c0, c1_ex = x_interval_indices(left, right)
        r0, r1_ex = y_interval_indices(top, bottom)
        # area sum of valid cells in compressed rectangle
        valid_area = area_sum_in_rect(c0, c1_ex, r0, r1_ex)
        if valid_area == candidate_area:
            max_area = candidate_area

print("Checked pairs:", pairs_checked, "total_pairs:", total_pairs)
print("Largest area (red+green rectangle with red corners):", max_area)
