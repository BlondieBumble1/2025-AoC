# day8_kruskal.py
from typing import List, Tuple
import math

class DSU:
    def __init__(self, n: int):
        self.p = list(range(n))
        self.sz = [1]*n

    def find(self, x: int) -> int:
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra = self.find(a)
        rb = self.find(b)
        if ra == rb:
            return False
        if self.sz[ra] < self.sz[rb]:
            ra, rb = rb, ra
        self.p[rb] = ra
        self.sz[ra] += self.sz[rb]
        return True

    def component_sizes(self) -> List[int]:
        roots = {}
        for i in range(len(self.p)):
            r = self.find(i)
            roots.setdefault(r, 0)
            roots[r] += 1
        return sorted(roots.values(), reverse=True)

def read_points(filename: str) -> List[Tuple[int,int,int]]:
    pts = []
    with open(filename, "r") as f:
        for ln in f:
            s = ln.strip()
            if not s:
                continue
            x,y,z = s.split(",")
            pts.append((int(x), int(y), int(z)))
    return pts

def squared_dist(a: Tuple[int,int,int], b: Tuple[int,int,int]) -> int:
    dx = a[0]-b[0]; dy = a[1]-b[1]; dz = a[2]-b[2]
    return dx*dx + dy*dy + dz*dz

def product_top_three(sizes: List[int]) -> int:
    prod = 1
    for v in sizes[:3]:
        prod *= v
    return prod

def main():
    points = read_points("Day8_input.txt")
    n = len(points)
    if n < 2:
        print("Not enough points.")
        return

    # Build full edge list (i < j) with squared distances
    edges = []
    for i in range(n):
        xi, yi, zi = points[i]
        for j in range(i+1, n):
            dsq = squared_dist(points[i], points[j])
            edges.append((dsq, i, j))
    # sort ascending by distance
    edges.sort(key=lambda t: t[0])

    # --- Kruskal to build full MST ---
    dsu_mst = DSU(n)
    mst_edges = []  # (i, j, dist)
    mst_weight = 0.0
    for dsq, i, j in edges:
        added = dsu_mst.union(i, j)
        if added:
            w = math.sqrt(dsq)
            mst_edges.append((i, j, w))
            mst_weight += w
            if len(mst_edges) == n-1:
                break

    print(f"MST edges count: {len(mst_edges)} (should be {n-1})")
    print(f"MST total weight (sum of Euclidean distances): {mst_weight:.6f}")
    # Optional: print first few MST edges
    print("First 10 MST edges (i, j, dist):")
    for e in mst_edges[:10]:
        print(" ", e)

    # --- Process the 1000 closest pairs (first k edges in sorted order) ---
    k = min(1000, len(edges))
    dsu_k = DSU(n)
    # iterate the edges in ascending order, applying union for each of the first k
    for idx in range(k):
        _, i, j = edges[idx]
        dsu_k.union(i, j)   # union returns False if already connected; we still count this as "connected pair"

    sizes_after_k = dsu_k.component_sizes()
    print(f"\nAfter connecting the {k} closest pairs:")
    print("Component sizes (desc):", sizes_after_k[:20])
    product = product_top_three(sizes_after_k)
    print("Product of top three component sizes:", product)

if __name__ == "__main__":
    main()
