x=input("请输入一个数")
for m in range(len(x)//2+len(x)%2):
    if int(x[m])!=int(x[-m-1]):
        print(x+"不是回文数")
        break
else:
    print(x+"是回文数")
