def two(x):#二进制转十进制
    o=0
    for q in range(8):
       o+=(2**q)*int(x[-q-1])
    return o
def ten(x):#十进制转二进制
    u=''
    while x!=0:
        u=str(x%2)+u
        x//=2
    while len(u)<8:
        u=str(0)+u
    return u

