for m in range(1,100):
    for i in range(1,int(m**0.5)):
        if m//i==0:
            break
    else:
        print(m,'是质数')
