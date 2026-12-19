import random
x=random.randint(1,50)
y=-1
while x!=y:
    y=int(input())
    if y>x: 
        print("High")
    elif x>y:
        print("Low")
    else:
        print("Done")
        break