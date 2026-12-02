from math import prod

lines = [line.rstrip('\n') for line in open('Day6_input.txt')]
height = len(lines)
width = max(len(line) for line in lines)
grid = [line.ljust(width) for line in lines]

# Transpose grid to get columns
columns = [''.join(row[i] for row in grid) for i in range(width)]

# Split by columns of spaces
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

for problem in problems:
    # Transpose back to read top-to-bottom numbers
    problem_lines = [''.join(row[i] for row in problem) for i in range(len(problem[0]))]
    operator = problem_lines[-1].strip()
    nums = [int(x.strip()) for x in problem_lines[:-1] if x.strip()]
    total = sum(nums) if operator == '+' else prod(nums)
    grand_total += total

print(grand_total)
