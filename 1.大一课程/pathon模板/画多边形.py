import turtle as t
k=int(input("请输入多边形边数"))
t.speed(0)
for m in range(k):
    t.forward(1)
    t.left(360/k)
