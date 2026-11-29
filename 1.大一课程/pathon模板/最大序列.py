x=input('请输入数字列表')
m=int(input("请输入最大和"))
k=[0]*(len(x)+1)
for j in range(len(x)):
    k[0]=0
    k[j+1]=k[j]+int(x[j])
print(k)
