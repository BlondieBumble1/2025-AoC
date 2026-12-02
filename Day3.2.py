with open("Day3_input.txt") as input_vals:
    total = 0
    for line in input_vals:
        jolt = ""
        index = 0
        line = line.strip("\n")
        length = len(line)
        for i in range(12):
            s = line[index : length - (12 - i) + 1]
            num = max(s)
            index = index + s.find(num) + 1
            jolt += num
        total += int(jolt)
print(total)