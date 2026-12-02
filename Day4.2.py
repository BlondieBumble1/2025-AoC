# Task 2: remove accessible rolls repeatedly until none remain (wave-by-wave).
# Keeps the structure and logic similar to your Task 1 code but:
#  - makes the grid mutable (list of lists),
#  - computes accessible rolls for the current state,
#  - removes them all at once, repeats until no more can be removed,
#  - counts total removed.

with open("Day4_input.txt") as input_vals:
    # read lines and turn each into a list of characters so we can modify cells
    grid = [list(line.rstrip("\n")) for line in input_vals if line.strip() != ""]

rows = len(grid)
columns = len(grid[0])

total_removed = 0

# neighbor offsets for the 8 surrounding cells
neighbors = [(-1, -1), (-1, 0), (-1, 1),
             ( 0, -1),           ( 0, 1),
             ( 1, -1), ( 1, 0), ( 1, 1)]

while True:
    to_remove = []

    for row in range(rows):
        for column in range(columns):
            if grid[row][column] != '@':
                continue

            count = 0
            # count adjacent '@' with early exit once count reaches 4
            for dr, dc in neighbors:
                rr, cc = row + dr, column + dc
                if 0 <= rr < rows and 0 <= cc < columns and grid[rr][cc] == '@':
                    count += 1
                    if count >= 4:
                        break

            if count < 4:
                to_remove.append((row, column))

    # no more accessible rolls -> stop
    if not to_remove:
        break

    # remove all found rolls for this wave
    for r, c in to_remove:
        grid[r][c] = '.'

    total_removed += len(to_remove)

print(total_removed)
