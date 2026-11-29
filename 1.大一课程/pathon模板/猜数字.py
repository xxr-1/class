import random
x=random.randint(0,100)
m=0
while m<=14:
    n=int(input("请输入一个数字"))
    if n==x:
        if m<=6:
            m+=1
            print("你真是个小天才,你只猜了",m,"次",sep="")
            break
        elif m<=11:
            m+=1
            print("还不错,你猜了",m,"次",sep="")
            break
        else:
            m+=1
            print("勉勉强强，继续努力，你都猜了",m,"次",sep="")
    elif n<x:
        print("太小了，笨蛋")
        m+=1
    else:
        print("太大了，蠢货")
        m+=1
else:
    print("次数用尽了，你怎么这么蠢啊")
    
