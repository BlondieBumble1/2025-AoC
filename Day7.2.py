from typing import List

with open("Day7_input.txt") as f:
    lines = f.read().splitlines()

# build immutable map
grid: List[List[str]] = [list(line) for line in lines]
rows = len(grid)
cols = max(len(row) for row in grid)
# pad rows to same width with spaces
for row in grid:
    if len(row) < cols:
        row.extend(" " * (cols - len(row)))

# find S anywhere (usually top row)
start_row = next((r for r in range(rows) for c in range(cols) if grid[r][c] == "S"), None)
if start_row is None:
    raise ValueError("No 'S' in input")
start_col = grid[start_row].index("S")

# counts[r][c] = number of timelines that have the particle at (r,c)
# we'll keep only two rows at a time to save memory: current row counts and next row counts
current = [0] * cols
# initial particle is considered to occupy the cell immediately below S (if within bounds)
if start_row + 1 < rows:
    current[start_col] = 1

splits = 0

# process row by row: beams in 'current' are at row r and will check row r+1
for r in range(start_row + 1, rows - 0):
    if all(x == 0 for x in current):
        break
    if r + 1 >= rows:  # nothing below; those timelines end
        break
    next_row = [0] * cols
    for c, count in enumerate(current):
        if count == 0:
            continue
        below = grid[r + 1][c] if 0 <= c < cols else " "
        if below == "^":
            # each timeline hitting this splitter spawns two timelines
            splits += count
            for nc in (c - 1, c + 1):
                if 0 <= nc < cols:
                    next_row[nc] += count
        else:
            # continues straight down
            next_row[c] += count
    current = next_row

# after loop, 'splits' is the total number of splitter encounters (quantum branching count increments by count)
# but the question asks: how many timelines would a single particle end up on?
# final number of timelines equals the total number of active timelines that reach the bottom or cannot move further.
# we can compute total remaining timelines as sum(current) plus any earlier timelines that exited the grid.
# To include timelines that exited (fell off bottom), sum any counts that reached last processed row and then fell out.
final_timelines = sum(current)
print("splits (Part 1):", splits)
print("timelines (Part 2):", final_timelines)
