with open("Day9_input.txt") as input_vals:
    coords = [(int(x), int(y)) 
              for line in input_vals.readlines() 
              for x, y in [line.strip().split(",")]]

max_area = 0

for x1, y1 in coords:
    for x2, y2 in coords:
        if x1 == x2 or y1 == y2:
            continue
        area = (abs(x1 - x2) + 1) * (abs(y1 - y2) + 1)
        if area > max_area:
            max_area = area

print(max_area)
