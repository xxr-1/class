# -*- coding: utf-8 -*-
"""聚类入门实验：六座虚构城市，一个特征，亲手观察 KMeans 的两步循环。

运行 py learn_kmeans.py 后按回车逐步学习。
运行 py learn_kmeans.py --auto 可以一次打印完整过程。
本文件只用标准库，不会读取或改动工程真实数据和 outputs。
它演示一次指定初始中心的 Lloyd 迭代，不复刻 sklearn 的全部功能。
"""

import sys  # 标准库，用来读取命令行参数 --auto。

# 每个数字是一座虚构城市的排放规模，单位仅作为教学示例。
# 这里一个城市只有一个特征；原工程则有九个特征。
CITY_NAMES = ["A", "B", "C", "D", "E", "F"]
VALUES = [1.0, 2.0, 3.0, 8.0, 9.0, 10.0]


def pause(message, automatic):
    """交互运行时等你思考并按回车；自动运行时只显示提示。"""
    print("\n" + message)
    if not automatic:
        input("想好后按回车继续……")


def squared_distance(value, center):
    """一维距离的平方；数值相同为0，差异越大结果越大。"""
    return (value - center) ** 2


def assign(values, centers):
    """逐城比较到各中心的距离，返回与城市一一对应的簇编号。"""
    labels = []
    for value in values:
        distances = []
        for center in centers:
            distances.append(squared_distance(value, center))
        # min 找到最小平方距离；index 返回它第一次出现的位置。
        # 因为平方不改变非负距离的大小顺序，不开根号也能找最近中心。
        nearest = distances.index(min(distances))
        labels.append(nearest)
    return labels


def move_centers(values, labels, centers):
    """按当前分组，逐簇计算成员均值，作为新的中心。"""
    new_centers = []
    for cluster_id in range(len(centers)):
        members = []
        for i in range(len(values)):
            if labels[i] == cluster_id:
                members.append(values[i])
        if members:
            new_centers.append(sum(members) / len(members))
        else:
            # 这个例子不会出现空簇；为避免除以0，教学版暂保留旧中心。
            # sklearn 有自己的空簇处理细节，不能以此分支代替其实现。
            new_centers.append(centers[cluster_id])
    return new_centers


def inertia(values, labels, centers):
    """各城市到自己中心的平方距离相加，即教学例子的簇内平方和。"""
    total = 0.0
    for i in range(len(values)):
        own_center = centers[labels[i]]
        total += squared_distance(values[i], own_center)
    return total


def show(labels, centers):
    """同时展示城市成员、中心、目标值，避免只看到一串标签。"""
    for cluster_id in range(len(centers)):
        members = []
        for i in range(len(VALUES)):
            if labels[i] == cluster_id:
                members.append(f"{CITY_NAMES[i]}={VALUES[i]:g}")
        print(f"  簇{cluster_id} 中心={centers[cluster_id]:.2f} 成员={', '.join(members)}")
    print(f"  labels = {labels}")
    print(f"  距离平方和 = {inertia(VALUES, labels, centers):.2f}")


def main():
    automatic = "--auto" in sys.argv
    centers = [1.0, 2.0]  # 故意把两个初始中心放得很近，以便看出它们后续怎样移动。
    previous_labels = None
    print("虚构城市 A=1、B=2、C=3、D=8、E=9、F=10；预先决定 K=2。")
    print("初始中心分别为1和2。注意：中心并不一定一直对应某座真实城市。")
    for iteration in range(1, 21):  # 上限避免意外无限循环；本例很快稳定。
        pause(f"第{iteration}轮：先猜一猜，各城市会选择哪个最近中心？", automatic)
        labels = assign(VALUES, centers)
        show(labels, centers)
        if labels == previous_labels:
            print("分组没有再变，且这些中心来自上一轮的成员均值；本例已稳定。")
            break
        pause("保持分组不变，把每个中心移到本组成员数值的平均位置。你算出的新中心是多少？", automatic)
        centers = move_centers(VALUES, labels, centers)
        show(labels, centers)
        previous_labels = labels
    print("\n你刚完成了一次初始化下的KMeans核心循环。最终中心2、9，分组ABC与DEF，平方和4。")
    print("原工程由sklearn完成九维计算，并用n_init=10尝试多次初始化。")


if __name__ == "__main__":
    main()
