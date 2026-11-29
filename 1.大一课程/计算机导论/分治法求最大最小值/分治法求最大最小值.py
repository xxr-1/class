import random
arr=[]
def max_min_divide(arr, left, right):
    if left == right:
        return arr[left], arr[left]
    if right - left == 1:
        if arr[left] < arr[right]:
            return arr[left], arr[right]
        else:
            return arr[right], arr[left]
    mid = (left + right) // 2 #1,3->2   1,4->2   结尾不是2个数就是一个数
    min1, max1 = max_min_divide(arr, left, mid)
    min2, max2 = max_min_divide(arr, mid + 1, right)
    return min(min1, min2), max(max1, max2)
def main():
    n = int(input("请输入要生成的随机数个数 n: "))
    while(n>0):
        for i in range(n):
            arr.append(random.randint(0, 100))
        print("随机数序列:", arr)
        mn, mx = max_min_divide(arr, 0, n - 1)
        print("最小数:", mn)
        print("最大数:", mx)
        arr.clear()
        n = int(input("请输入要生成的随机数个数 n: "))

if __name__ == "__main__":
    main()
