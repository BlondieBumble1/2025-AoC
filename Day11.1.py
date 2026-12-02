def parse_lines(lines):
    adj = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        name, rest = line.split(":", 1)
        name = name.strip()
        neighbors = rest.strip().split()
        adj[name] = neighbors
    return adj

def is_dag(adj):
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {node: WHITE for node in adj}

    def dfs(u):
        color[u] = GRAY
        for v in adj.get(u, []):
            if v not in color:
                color[v] = WHITE
            if color[v] == GRAY:
                return False
            if color[v] == WHITE:
                if not dfs(v):
                    return False
        color[u] = BLACK
        return True

    for node in adj:
        if color[node] == WHITE:
            if not dfs(node):
                return False
    return True

def count_paths_dag(adj, start, goal):
    memo = {}

    def dfs(u):
        if u == goal:
            return 1
        if u in memo:
            return memo[u]
        total = 0
        for v in adj.get(u, []):
            total += dfs(v)
        memo[u] = total
        return total

    return dfs(start)

def count_paths_general(adj, start, goal):
    count = 0

    def dfs(u, visited):
        nonlocal count
        if u == goal:
            count += 1
            return
        for v in adj.get(u, []):
            if v in visited:
                continue
            visited.add(v)
            dfs(v, visited)
            visited.remove(v)

    dfs(start, {start})
    return count

def main():
    with open("Day11_input.txt") as f:
        lines = f.readlines()

    adj = parse_lines(lines)

    referenced = set()
    for neighs in adj.values():
        for v in neighs:
            referenced.add(v)
    for v in referenced:
        if v not in adj:
            adj[v] = []

    start = "you"
    goal = "out"

    if start not in adj or goal not in adj:
        print(1 if start == goal and start in adj else 0)
        return

    if is_dag(adj):
        print(count_paths_dag(adj, start, goal))
    else:
        print(count_paths_general(adj, start, goal))

if __name__ == "__main__":
    main()
