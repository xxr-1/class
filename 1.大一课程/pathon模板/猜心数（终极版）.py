p=int(input("请输入要猜的最大数字"))
h=p//2
d=0
while h!=0:
    h=h//2
    d+=1
print("请心里想一个数")
g=0
flas=True
while flas:
    k=input("是否想好(回答是or否)")
    if k=="是":
        flas=False
for k in range(1,d+2):
    print("列表",k,"为",end="")
    for x in range(2**(k-1),p):
        x=str(x)
        y=bin(int(x,10))
        y=str(y)
        if y[-k]!="1":
            continue
        print(x,end=",")
    x=input("你想的数字是否在列表中（回答true or false）")
    if x=="true":
        n=1
    else:
        n=0
    g=g+2**(k-1)*n
if g<0 or g>p:
    print("数字有误")
else:
    print("你想的数字为",g,sep="")
