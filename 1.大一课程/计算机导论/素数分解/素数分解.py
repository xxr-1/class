num_list=[]
def rad(x,i):
    if(x==1) :
        return 
    while i*i<=x:
        if(x%i==0):
            num_list.append(i)
            rad(x//i,i)
            return
        i+=1
    num_list.append(x)
    return
def main():
    m=int(input("请输入一个整数"))
    while   m!=0:
        rad(m,2)
        for i in range(len(num_list)):
            if i==0:
                print(m,'=',num_list[0],end='')
            else:
                print('*',num_list[i],end='')
        num_list.clear()
        print()
        m=int(input("请输入一个整数"))
if __name__=="__main__":
    main()
