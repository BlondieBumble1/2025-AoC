spinner = 50
count = 0
with open("Day1.1_input.txt") as input_vals:
    for turn in input_vals:
        if turn[0] == "R":
            num = turn.strip("R").strip()
            spinner = (spinner + int(num)) % 100
            print(spinner)
        if turn[0] == "L":
            num = turn.strip("L").strip()
            spinner -= (int(num) % 100)
            if spinner < 0:
                spinner += 100
            print(spinner)
        if spinner == 0:
            count += 1
print(count)