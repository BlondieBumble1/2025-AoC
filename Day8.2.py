# day8_part2_last_union.py
from typing import List, Tuple
import math

class DSU:
    def __init__(self, n: int):
        self.p = list(range(n))
        self.sz = [1]*n
        self.components = n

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
        self.components -= 1
        return True

def read_points(fname: str) -> List[Tuple[int,int,int]]:
    pts = []
    with open(fname, "r") as f:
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

def find_last_union_product(points: List[Tuple[int,int,int]]):
    n = len(points)
    if n < 2:
        raise ValueError("Need at least two points")

    # build full sorted edge list
    edges = []
    for i in range(n):
        for j in range(i+1, n):
            dsq = squared_dist(points[i], points[j])
            edges.append((dsq, i, j))
    edges.sort(key=lambda t: t[0])

    dsu = DSU(n)
    last_pair = None
    for dsq, i, j in edges:
        did_union = dsu.union(i, j)
        if did_union:
            # if this union reduced components to 1, record and stop
            if dsu.components == 1:
                last_pair = (i, j)
                break

    if last_pair is None:
        raise RuntimeError("Graph never became fully connected (check input)")

    i, j = last_pair
    xi = points[i][0]
    xj = points[j][0]
    product = xi * xj
    return (i, j, xi, xj, product)

if __name__ == "__main__":
    pts = read_points("Day8_input.txt")
    i, j, xi, xj, prod = find_last_union_product(pts)
    print(f"Last union connected indices {i} and {j}")
    print(f"Points: {pts[i]} and {pts[j]}")
    print(f"X coordinates: {xi}, {xj}")
    print(f"Product: {prod}")
