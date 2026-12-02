#!/usr/bin/env python3
# day11_count_fast.py
# Counts simple paths from svr -> out that include both 'dac' and 'fft'.
# Uses only Python stdlib and includes pruning + DAG fast-path.

import sys
from collections import deque

def parse_lines(lines):
    adj = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if ':' not in line:
            continue
        name, rest = line.split(':', 1)
        name = name.strip()
        neighbors = [tok for tok in rest.strip().split() if tok]
        adj[name] = neighbors
    return adj

def reachable_from(start, adj):
    seen = set()
    q = deque([start])
    while q:
        u = q.popleft()
        if u in seen:
            continue
        seen.add(u)
        for v in adj.get(u, ()):
            if v not in seen:
                q.append(v)
    return seen

def reverse_graph(adj):
    radj = {}
    for u, neighs in adj.items():
        radj.setdefault(u, [])
        for v in neighs:
            radj.setdefault(v, [])
            radj[v].append(u)
    return radj

def nodes_that_reach(goal, adj):
    radj = reverse_graph(adj)
    return reachable_from(goal, radj)

def is_dag(adj):
    # DFS cycle detection
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {node: WHITE for node in adj}
    sys.setrecursionlimit(10000)
    def dfs(u):
        color[u] = GRAY
        for v in adj.get(u, ()):
            if v not in color:
                color[v] = WHITE
            if color[v] == GRAY:
                return False
            if color[v] == WHITE:
                if not dfs(v):
                    return False
        color[u] = BLACK
        return True
    for node in list(adj):
        if color.get(node, WHITE) == WHITE:
            if not dfs(node):
                return False
    return True

def count_paths_dag(adj, start, goal):
    memo = {}
    sys.setrecursionlimit(10000)
    def dfs(u):
        if u == goal:
            return 1
        if u in memo:
            return memo[u]
        total = 0
        for v in adj.get(u, ()):
            total += dfs(v)
        memo[u] = total
        return total
    return dfs(start)

def enum_simple_paths_with_required(adj, start, goal, required):
    # DFS enumerating simple paths; returns list of qualifying paths
    # Note: can be exponential in worst case.
    paths = []
    N = len(adj)
    # heuristic: sort adjacency lists by outdegree ascending to try short paths first
    order = {u: sorted(adj.get(u, []), key=lambda x: len(adj.get(x, []))) for u in adj}

    sys.setrecursionlimit(10000)
    def dfs(u, visited, path):
        if u == goal:
            if required.issubset(set(path)):
                paths.append(list(path))
            return
        # stop if path length already equals number of nodes (cannot be longer)
        if len(path) >= N:
            return
        for v in order.get(u, ()):
            if v in visited:
                continue
            visited.add(v)
            path.append(v)
            dfs(v, visited, path)
            path.pop()
            visited.remove(v)
    if start in adj:
        dfs(start, {start}, [start])
    return paths

def main():
    with open("Day11_input.txt") as f:
        lines = f.readlines()

    adj = parse_lines(lines)

    # include declared but sink nodes
    all_ref = set(adj.keys())
    for neighs in list(adj.values()):
        for v in neighs:
            all_ref.add(v)
    for v in all_ref:
        adj.setdefault(v, [])

    start = "svr"
    goal = "out"
    required = {"dac", "fft"}

    # quick existence check
    if start not in adj or goal not in adj:
        print(0)
        return

    # prune nodes not reachable from start or not able to reach goal
    from_start = reachable_from(start, adj)
    to_goal = nodes_that_reach(goal, adj)
    keep = from_start & to_goal
    # build pruned adjacency
    padj = {}
    for u in keep:
        padj[u] = [v for v in adj.get(u, []) if v in keep]

    # if pruned graph empty -> 0
    if start not in padj or goal not in padj:
        print(0)
        return

    # If pruned graph is DAG, we can count paths quickly.
    if is_dag(padj):
        # number of all paths start->out
        total_all = count_paths_dag(padj, start, goal)
        # we need only those that include BOTH required nodes.
        # We can compute as: sum over split point:
        # number of paths start->u * number of paths u->goal,
        # and combine with inclusion logic. Simpler: compute counts from start to every node
        # and from every node to goal, then sum over nodes that are required combinations.
        # compute count_start[u] = #paths start->u
        count_start = {}
        sys.setrecursionlimit(10000)
        def dfs_start(u):
            if u == start:
                return 1
            if u in count_start:
                return count_start[u]
            total = 0
            # incoming neighbors: build reverse of padj
            # we compute reverse once outside loop
            return 0
        # build reverse adjacency
        rpadj = {u: [] for u in padj}
        for u, neighs in padj.items():
            for v in neighs:
                rpadj[v].append(u)
        # memoized DP for count_start
        from functools import lru_cache
        @lru_cache(maxsize=None)
        def count_start_dp(u):
            if u == start:
                return 1
            s = 0
            for p in rpadj.get(u, ()):
                s += count_start_dp(p)
            return s
        # memoized DP for count_to_goal
        @lru_cache(maxsize=None)
        def count_to_goal_dp(u):
            if u == goal:
                return 1
            s = 0
            for v in padj.get(u, ()):
                s += count_to_goal_dp(v)
            return s

        # Now to get number of paths that include BOTH dac and fft in any order:
        # For DAG, any path that includes both will pass through one of them first.
        # Sum over ordered pairs (a,b) where a!=b and a,b in required:
        req = list(required)
        total_req = 0
        # For a before b on the path: sum over all nodes x==a and y==b where path start->...->a->...->b->...->goal
        # number of paths that go start->a * number of paths a->b * number of paths b->goal
        # compute count_a_to_b for a,b using DP on DAG by temporarily treating a as source
        # simpler: for each ordered pair (a,b):
        for a in req:
            for b in req:
                if a == b:
                    continue
                if a not in padj or b not in padj:
                    continue
                # count paths start->a
                s_to_a = count_start_dp(a)
                # count paths a->b (in subgraph reachable from a)
                # we can compute count from a to all nodes using DP similar to count_to_goal but reversed start
                @lru_cache(maxsize=None)
                def count_from_a(u):
                    if u == b:
                        return 1
                    total = 0
                    for v in padj.get(u, ()):
                        total += count_from_a(v)
                    return total
                a_to_b = count_from_a(a)  # number of paths a->b
                b_to_goal = count_to_goal_dp(b)
                total_req += s_to_a * a_to_b * b_to_goal
        # paths that include both in either order counted exactly once because orders disjoint
        print(total_req)
        return

    # Otherwise graph is cyclic — fall back to DFS with pruning (may be expensive)
    qualifying_paths = enum_simple_paths_with_required(padj, start, goal, required)
    print(len(qualifying_paths))

if __name__ == "__main__":
    main()
