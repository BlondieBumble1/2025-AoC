with open("Day5_input.txt")as input_vals:
    sections = input_vals.read().strip().split("\n\n") 

ranges_lines = sections[0].splitlines()
available_lines = sections[1].splitlines() if len(sections) > 1 else []
ranges = []
for line in ranges_lines:
    a, b = line.split("-")
    ranges.append((int(a), int(b)))

available = [int(x) for x in available_lines if x.strip() != ""]
count = sum(1 for x in available if any(a <= x <= b for a, b in ranges))
print(count)