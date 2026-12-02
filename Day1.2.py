spinner = 50
count = 0
with open("Day1.1_input.txt") as input_vals:
    for turn in input_vals:
        if turn[0] == "R":
            num = turn.strip("R").strip()
            if spinner + int(num) > 99:
                temp = spinner + int(num)
                count += (temp // 100)
            spinner = (spinner + int(num)) % 100
            print(spinner)
        if turn[0] == "L":
            num = turn.strip("L").strip()
            if spinner - int(num) < 0:
                temp = spinner - int(num)
                count -= (temp // 100)
            spinner -= (int(num) % 100)
            if spinner < 0:
                spinner += 100
            print(spinner)
print(count)