print("请心里想一个数")
flas=True
while flas:
    k=input("是否想好(回答是or否)")
    if k=="是":
        flas=False
print("a列表为，",end="" )
for x  in range(1,51,2):
    print(x,end=" ")
x=input("你想的数字是否在列表a中（回答true or false）")
if x=="true":
    m=1
else:
    m=0
dic2=[2,3,6,7,10,11,14,15,18,19,22,23,26,27,30,31,34,35,38,39,42,43,46,47]
print("b列表为",dic2,end="" )

x=input("你想的数字是否在列表b中（回答true or false）")
if x=="true":
    n=1
else:
    n=0
dic1=[4,5,6,7,12,13,14,15,20,21,22,23,28,29,30,31,36,37,38,39,44,45,46,47]
print("c列表为，",dic1,end="" )  
x=input("你想的数字是否在列表c中（回答true or false）")
if x=="true":
    o=1
else:
    o=0
dic3=[8,9,10,11,12,13,14,15,24,25,26,27,28,29,30,31,40,41,42,43,44,45,46,47]
print("d列表为，",dic3,sep="" )
x=input("你想的数字是否在列表d中（回答true or false）")
if x=="true":
    p=1
else:
    p=0
print("e列表为，",end="" )
for x  in range(16,50):
    if x<48and x>=32:
        continue
    print(x,end=" ")

x=input("你想的数字是否在列表e中（回答true or false）")
if x=="true":
    q=1
else:
    q=0
print("f列表为，",end="" )
for x  in range(32,50):
    print(x,end=" ")
x=input("你想的数字是否在列表f中（回答true or false）")
if x=="true":
    r=1
else:
    r=0
l=1*m+2*n+4*o+8*p+16*q+32*r
if l>=50 or l<=0:
    print("不存在这个数字")
else:
    print("你心里想的数为",l,sep="")

