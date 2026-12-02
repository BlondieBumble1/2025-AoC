# solve_day10_part2.py
# Usage: python solve_day10_part2.py Day10_input.txt
# Requires: pip install pulp

import re
import sys
from pathlib import Path

def parse_line(line):
    lights = None
    m = re.search(r'\[([.#]+)\]', line)
    if m:
        lights = m.group(1)
    buttons_raw = re.findall(r'\(([^)]*)\)', line)
    buttons = []
    for b in buttons_raw:
        s = b.strip()
        if s == "":
            buttons.append(tuple())
        else:
            buttons.append(tuple(int(x) for x in s.split(',') if x!=''))
    jolts_m = re.search(r'\{([0-9, ]+)\}', line)
    targets = []
    if jolts_m:
        targets = [int(x.strip()) for x in jolts_m.group(1).split(',')]
    return lights, buttons, targets

def solve_machine_ilp(buttons, targets, solver=None):
    # minimize sum x_j s.t. A x = targets, x_j >= 0 integer
    import pulp
    m = len(buttons)
    n = len(targets)
    A = [[0]*m for _ in range(n)]
    for j,btn in enumerate(buttons):
        for i in btn:
            if 0 <= i < n:
                A[i][j] += 1

    prob = pulp.LpProblem("machine", pulp.LpMinimize)
    x = [pulp.LpVariable(f"x_{j}", lowBound=0, cat=pulp.LpInteger) for j in range(m)]
    prob += pulp.lpSum(x)
    for i in range(n):
        prob += pulp.lpSum(A[i][j] * x[j] for j in range(m)) == targets[i]
    if solver is None:
        solver = pulp.PULP_CBC_CMD(msg=False)
    res = prob.solve(solver)
    status = pulp.LpStatus[prob.status]
    if status != 'Optimal':
        raise RuntimeError(f"ILP not optimal (status {status})")
    vals = [int(pulp.value(var)) for var in x]
    return sum(vals), vals

def main(path):
    p = Path(path)
    if not p.exists():
        print("File not found:", path); return
    total = 0
    with p.open() as f:
        for line_no, line in enumerate(f, start=1):
            line=line.strip()
            if not line: continue
            lights, buttons, targets = parse_line(line)
            presses, counts = solve_machine_ilp(buttons, targets)
            print(f"Line {line_no}: targets={targets}  -> min presses = {presses}")
            total += presses
    print("TOTAL =", total)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python solve_day10_part2.py Day10_input.txt")
    else:
        main(sys.argv[1])
