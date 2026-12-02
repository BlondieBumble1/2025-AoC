from math import prod

def solve_part2_text(text: str) -> int:
    lines = [line.rstrip("\n") for line in text.splitlines()]
    if not lines:
        return 0
    height = len(lines)
    width = max(len(line) for line in lines)
    grid = [line.ljust(width) for line in lines]

    # Build columns (each is a string top-to-bottom)
    columns = [''.join(row[i] for row in grid) for i in range(width)]

    # Split into problems on columns that are all spaces
    problems = []
    current = []
    for col in columns:
        if set(col) == {' '}:
            if current:
                problems.append(current)
                current = []
        else:
            current.append(col)
    if current:
        problems.append(current)

    grand_total = 0
    for prob in problems:
        # operator is the bottom char in whichever column contains one
        operator = None
        for col in prob:
            if col[-1] in '+*':
                operator = col[-1]
                break
        if operator is None:
            raise ValueError("No operator found for a problem")

        # Read columns right-to-left; each column's digits are top..(height-2) (exclude bottom row)
        nums = []
        for col in reversed(prob):
            s = ''.join(ch for ch in col[:-1] if ch.isdigit())  # exclude bottom (operator) row
            if s:
                nums.append(int(s))

        total = sum(nums) if operator == '+' else prod(nums)
        grand_total += total

    return grand_total

with open("Day6_input.txt", "r", newline="") as f:
    text = f.read()
print(solve_part2_text(text))
