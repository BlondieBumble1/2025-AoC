with open("Day5_input.txt")as input_vals:
    sections = input_vals.read().strip().split("\n\n") 

ranges_lines = sections[0].splitlines()
available_lines = sections[1].splitlines() if len(sections) > 1 else []
ranges = []
for line in ranges_lines:
    a, b = line.split("-")
    ranges.append((int(a), int(b)))

ranges.sort(key=lambda x: x[0])

merged = []
start, end = ranges[0]

for a, b in ranges[1:]:
    if a <= end + 1:
        end = max(end, b)
    else:
        merged.append((start, end))
        start, end = a, b

merged.append((start, end))

total = sum(b - a + 1 for a, b in merged)

print(total)