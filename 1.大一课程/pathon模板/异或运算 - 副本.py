m=input("请输入密码")
key=int(input("请输入密钥"))
miyao=''
k=''
li1=['A','B','C','D','E','F']
def two(x):
    o=0
    for q in range(8):
       o+=(2**q)*int(x[-q-1])
    return o
def change(i,key):
    m=''
    p=''
    while i!=0:
        m=str(i%2)+m
        i//=2
    while len(m)<8:
        m=str(0)+m
    for j in range(8):
        if m[j]==miyao[j]:
            p=p+str(0)
        else:
            p=p+str(1)
    print('加密为',p)
    return p

while key!=0:
    miyao=str(key%2)+miyao
    key//=2
while len(miyao)<8:
    miyao=str(0)+miyao
print('密钥为',miyao)
for i in range(len(m)):
    k=k+str(chr(two(change(int(m[i]),miyao))+48))
print('加密密码',k)

