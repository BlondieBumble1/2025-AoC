with open("Day3_input.txt") as input_vals:
    total = 0
    for line in input_vals:
        line = line.strip("\n")
        num1 = max(line)
        index1 = line.find(num1)
        if index1 == len(line)-1:
            print("EOL")
            temp = line[:-1]
            num1 = max(temp)
            index1 = temp.find(num1)
        line2 = line[index1+1:]
        num2 = max(line2)
        index2 = line2.find(num2)
        print(index1, index2)
        jolt = num1+num2
        print(num1, num2, jolt)
        total += int(num1+num2)
print(total)