for x in range(32,400):
    x=str(x)
    y=bin(int(x,10))
    y=str(y)
    if y[-6]!="1":
        continue
    print(x,end=",")
