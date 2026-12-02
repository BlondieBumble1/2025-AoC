with open("Day2.1_input.txt") as input_text:
    total = 0
    ranges = input_text.read().split(",")
    for num_range in ranges:
        start, end = num_range.split("-")
        start, end = int(start), int(end)
        for x in range(start, end+1):
            sx = str(x)
            lx = len(sx)
            for length in range(1, lx // 2 + 1):
                if lx % length == 0:
                    if sx[:length]*int(lx/length) == sx:
                        total += x
                        break
print(total)
