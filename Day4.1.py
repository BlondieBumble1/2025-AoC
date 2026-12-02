with open("Day4_input.txt") as input_vals:
    my_list = input_vals.read().split("\n")
    rows = len(my_list)
    columns = len(my_list[0])
    accessible = 0
    for row in range(rows):
        for column in range(columns):
            if my_list[row][column] == '.':
                continue
            count = 0
            #left
            if column-1 < 0:
                pass
            else:
                if my_list[row][column-1] == '@':
                    count += 1
            #right
            if column+1 >= columns:
                pass
            else:
                if my_list[row][column+1] == '@':
                    count += 1
            #up
            if row-1 < 0:
                pass
            else:
                if my_list[row-1][column] == '@':
                    count += 1
            #down
            if row+1 >= rows:
                pass
            else:
                if my_list[row+1][column] == '@':
                    count += 1
            #up-left
            if column-1 < 0 or row-1 < 0:
                pass
            else:
                if my_list[row-1][column-1] == '@':
                    count += 1
            #up-right
            if column+1 >= columns or row-1 < 0:
                pass
            else:
                if my_list[row-1][column+1] == '@':
                    count += 1
            #down-left
            if column-1 < 0 or row+1 >= rows:
                pass
            else:
                if my_list[row+1][column-1] == '@':
                    count += 1
            if column+1 >= columns or row+1 >= rows:
                pass
            else:
                if my_list[row+1][column+1] == '@':
                    count += 1
            if count < 4:
                accessible += 1
print(accessible)

