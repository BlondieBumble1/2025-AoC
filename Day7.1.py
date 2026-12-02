from typing import List, Set

with open("Day7_input.txt") as input_vals:
    lines = input_vals.read().splitlines()

# build character grid (map stays read-only)
grid: List[List[str]] = [list(line) for line in lines]
rows = len(grid)
cols = max(len(row) for row in grid)
# normalize row lengths with spaces so indexing is safe
for row in grid:
    if len(row) < cols:
        row.extend(" " * (cols - len(row)))

# find S
start_row = next((r for r in range(rows) for c in range(cols) if grid[r][c] == "S"), None)
if start_row is None:
    raise ValueError("No 'S' in input")
start_col = grid[start_row].index("S")

# beam_rows[r] = set of columns that have a beam located at row r
beam_rows: List[Set[int]] = [set() for _ in range(rows)]
# initial beam starts immediately below S (if within bounds)
if start_row + 1 < rows:
    beam_rows[start_row + 1].add(start_col)

splits = 0

# process top->bottom; beams at row r will attempt to move into row r+1
for r in range(1, rows - 0):  # start at 1 because first beam is at start_row+1 normally
    if not beam_rows[r]:
        continue
    # ensure we don't index past bottom when checking r+1
    if r + 1 >= rows:
        break
    for c in list(beam_rows[r]):
        below = grid[r + 1][c] if 0 <= c < cols else " "
        if below == "^":
            # this beam hits a splitter at (r+1, c) -> increment split once
            splits += 1
            # spawn beams at immediate left/right of the splitter, at same row as splitter
            for nc in (c - 1, c + 1):
                if 0 <= nc < cols:
                    beam_rows[r + 1].add(nc)
            # beam stops at the splitter (do not propagate the original column further)
        else:
            # free space (or anything other than '^') -> beam continues straight down
            beam_rows[r + 1].add(c)

print("splits:", splits)
