with open("Day2.1_input.txt") as input_text:
    total = 0
    ranges = input_text.read().split(",")
    for num_range in ranges:
        start, end = num_range.split("-")
        start, end = int(start), int(end)
        for i in range(start, end+1):
            length = len(str(i))
            mid = length//2
            if str(i)[:mid] == str(i)[mid:]:
                total += i
print(total)
