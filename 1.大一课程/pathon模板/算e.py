import math
k=2
for m in range(1,100000):
    if (1+1/m)**m>=k:
        k=(1+1/m)**m
print(k)
