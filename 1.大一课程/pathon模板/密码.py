def change(i,key):
    if 48<=ord(i)<=57:
        k=48+(ord(i)+key-48)%10
    elif 65<=ord(i)<=90:
        k=65+(ord(i)+key-65)%26
    elif 97<=ord(i)<=122:
        k=97+(ord(i)+key-97)%26
    return chr(k)
m=input("请输入密码")
key=int(input("请输入偏移位数"))
k=''
for i in range(len(m)):
    k+=str(change(m[i],key))    
print(k)
