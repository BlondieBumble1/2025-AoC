# Day12 solver: pack polyomino-shaped presents into rectangular regions.
# Reads "Day12_input.txt" from the current directory and prints the number of regions
# that can fit all their listed presents.
#
# No external libraries required.

import re
from functools import lru_cache

def parse_input(path="Day12_input.txt"):
    with open(path, "r") as f:
        lines = [ln.rstrip("\n") for ln in f]

    # find first region line (e.g., "12x5: 1 0 1 0 2 2")
    region_start = None
    region_pattern = re.compile(r'^\d+x\d+:\s*')
    for i, ln in enumerate(lines):
        if region_pattern.match(ln):
            region_start = i
            break
    if region_start is None:
        raise ValueError("No region lines found in input")

    shape_lines = lines[:region_start]
    region_lines = lines[region_start:]

    # parse shapes
    shapes = {}  # index -> list[str] grid rows
    i = 0
    while i < len(shape_lines):
        ln = shape_lines[i].strip()
        if not ln:
            i += 1
            continue
        m = re.match(r'^(\d+):\s*$', ln)
        if not m:
            i += 1
            continue
        idx = int(m.group(1))
        i += 1
        grid = []
        while i < len(shape_lines) and shape_lines[i].strip() != "" and not re.match(r'^\d+:\s*$', shape_lines[i].strip()) and not region_pattern.match(shape_lines[i]):
            grid.append(shape_lines[i])
            i += 1
        # normalize by trimming trailing/leading empty rows/cols if any
        # but shapes as given should be tight
        shapes[idx] = grid

    # parse regions: each line "WxH: n0 n1 n2 ..."
    regions = []
    for ln in region_lines:
        ln = ln.strip()
        if not ln:
            continue
        m = re.match(r'^(\d+)x(\d+):\s*(.*)$', ln)
        if not m:
            continue
        W = int(m.group(1))
        H = int(m.group(2))
        counts = [int(x) for x in m.group(3).split()]
        regions.append((W, H, counts))
    return shapes, regions

# Convert shape grid to set of coordinates where '#' occurs
def grid_to_coords(grid):
    coords = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == '#':
                coords.append((r, c))
    return coords

# generate all unique orientations (rotations and flips) of a shape
def generate_orientations(coords):
    # coords: list of (r,c)
    variants = set()
    for flip_y in (False, True):
        for rot in (0, 1, 2, 3):  # 90-degree steps
            pts = []
            for (r, c) in coords:
                x, y = r, c
                if flip_y:
                    y = -y
                # rotate rot times 90deg: (x,y) -> (-y, x) for one rotation
                rx, ry = x, y
                for _ in range(rot):
                    rx, ry = -ry, rx
                pts.append((rx, ry))
            # normalize: translate so min coords are (0,0)
            minx = min(p[0] for p in pts)
            miny = min(p[1] for p in pts)
            norm = tuple(sorted(((p[0]-minx, p[1]-miny) for p in pts)))
            variants.add(norm)
    # return list of lists
    return [list(v) for v in variants]

# compute bitmask of placement for given orientation at top-left position (r0,c0) within W,H
def placement_mask(orientation, r0, c0, W, H):
    mask = 0
    for (r, c) in orientation:
        rr = r0 + r
        cc = c0 + c
        if not (0 <= rr < H and 0 <= cc < W):
            return None
        pos = rr * W + cc
        mask |= (1 << pos)
    return mask

def popcount(x):
    return x.bit_count()

def can_fit_region(W, H, shapes_coords, counts):
    # shapes_coords: dict idx->coords list
    # counts: list counts for shape indices (some indices might be absent in shapes_coords; treat as area 0)
    # build shape orientations and placements for this region:
    shape_orients = {}  # idx -> list of orientation coord lists
    shape_area = {}
    for idx, coords in shapes_coords.items():
        orients = generate_orientations(coords)
        shape_orients[idx] = orients
        shape_area[idx] = len(coords)

    # create list of piece instances to place: for indices present in counts
    pieces = []
    for idx, cnt in enumerate(counts):
        for _ in range(cnt):
            # if shape idx not defined -> impossible
            if idx not in shapes_coords:
                return False
            pieces.append(idx)
    if not pieces:
        return True

    total_cells_needed = sum(shape_area[idx] for idx in pieces)
    if total_cells_needed > W * H:
        return False

    # precompute all possible placements for each shape index in this region
    placements_by_shape = {}
    for idx in set(pieces):
        placements = []
        for orient in shape_orients[idx]:
            # compute bounding box of orient to know r0,c0 ranges
            maxr = max(r for r,c in orient)
            maxc = max(c for r,c in orient)
            for r0 in range(0, H - maxr):
                for c0 in range(0, W - maxc):
                    mask = placement_mask(orient, r0, c0, W, H)
                    if mask is not None:
                        placements.append(mask)
        placements_by_shape[idx] = placements
        if not placements and counts[idx] > 0:
            return False

    # sort pieces order: prefer shape with fewest placements first, tie-breaker larger area first
    piece_order = sorted(pieces, key=lambda idx: (len(placements_by_shape[idx]), -shape_area[idx]))

    # convert to tuple for indexing
    piece_order = tuple(piece_order)

    # Precompute sum of areas suffix for pruning
    areas = [shape_area[idx] for idx in piece_order]
    suffix_area = [0] * (len(areas) + 1)
    for i in range(len(areas)-1, -1, -1):
        suffix_area[i] = suffix_area[i+1] + areas[i]

    # caching attempted states: (occupancy, depth) -> False to prune
    seen = set()

    @lru_cache(maxsize=None)
    def dfs(occupancy, depth):
        if depth == len(piece_order):
            return True
        # simple pruning: if available cells less than needed
        free_cells = W*H - popcount(occupancy)
        if free_cells < suffix_area[depth]:
            return False
        key = (occupancy, depth)
        if key in seen:
            return False
        idx = piece_order[depth]
        possible = placements_by_shape[idx]
        # try each placement that doesn't overlap
        for pm in possible:
            if pm & occupancy:
                continue
            if dfs(occupancy | pm, depth+1):
                return True
        seen.add(key)
        return False

    return dfs(0, 0)

def main():
    shapes, regions = parse_input("Day12_input.txt")
    # convert shapes to coords
    shapes_coords = {}
    for idx, grid in shapes.items():
        shapes_coords[idx] = grid_to_coords(grid)

    fit_count = 0
    for (W, H, counts) in regions:
        ok = can_fit_region(W, H, shapes_coords, counts)
        if ok:
            fit_count += 1
    print(fit_count)

if __name__ == "__main__":
    main()
