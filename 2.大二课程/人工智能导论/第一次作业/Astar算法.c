#include <stdio.h>
#include <stdlib.h>

#define ROW 10
#define COL 10
#define INF 9999

typedef struct
{
    int r, c;
    int g, f;
    int pr, pc;
    int open, close;
} Node;
//地图
int map[ROW][COL] =
{
    {1,1,1,1,1,1,1,1,1,1},
    {1,0,0,0,1,1,1,1,1,1},
    {1,1,1,0,1,1,1,0,0,1},
    {1,1,1,0,1,1,1,1,0,1},
    {1,1,1,1,1,0,0,1,0,1},
    {1,0,0,0,1,1,1,1,0,1},
    {1,1,1,1,1,1,0,1,1,1},
    {1,0,0,1,0,1,0,1,0,1},
    {1,1,1,1,0,1,1,1,0,1},
    {1,1,1,1,1,1,1,1,1,1}
};

Node node[ROW][COL];

//计算曼哈顿距离
int h(int r, int c, int er, int ec)
{
    return abs(r - er) + abs(c - ec);
}
//绘制地图函数
void showMap()              
{
    int i, j;

    printf("地图如下：\n\n");
//绘制列坐标轴
    printf("   ");
    for(j = 0; j < COL; j++)
        printf("%d ", j);

    printf("\n");
    for(i = 0; i < ROW; i++)
    {
        printf("%2d ", i);       //绘制行坐标轴

        for(j = 0; j < COL; j++)
        {
            if(map[i][j] == 0)
                printf("# ");
            else
                printf(". ");       //绘制整个地图
        }

        printf("\n");
    }

    printf("\n");
}

int main()
{
    int sr, sc, er, ec;
    int i, j, k;
//上下左右移动数组
    int dir[4][2] =
    {
        {-1, 0},
        { 1, 0},
        { 0,-1},
        { 0, 1}
    };

    showMap();
//获取起点终点   sr sc起点     er,ec 终点
    printf("请输入起点 行 列：");
    scanf("%d%d", &sr, &sc);

    printf("请输入终点 行 列：");
    scanf("%d%d", &er, &ec);
//判断坐标是否越界
    if(sr < 0 || sr >= ROW || sc < 0 || sc >= COL ||er < 0 || er >= ROW || ec < 0 || ec >= COL)
    {
        printf("输入坐标越界！\n");
        return 0;
    }
//判断坐标是否正常可行
    if(map[sr][sc] == 0 || map[er][ec] == 0)
    {
        printf("起点或终点不能设置在障碍物上！\n");
        return 0;
    }
//初始化
    for(i = 0; i < ROW; i++)
    {
        for(j = 0; j < COL; j++)
        {
            node[i][j].g = INF;
            node[i][j].f = INF;
            node[i][j].pr = -1;
            node[i][j].pc = -1;
            node[i][j].open = 0;
            node[i][j].close = 0;
        }
    }
//初始化起点坐标（曼哈顿距离计算）
    node[sr][sc].g = 0;
    node[sr][sc].f = h(sr, sc, er, ec);        
    node[sr][sc].open = 1;
//主循环
    while(1)
    {
        int cr = -1, cc = -1;
        int minf = INF;
//选择当前预期最小的点
        for(i = 0; i < ROW; i++)
        {
            for(j = 0; j < COL; j++)
            {
                if(node[i][j].open &&
                   !node[i][j].close &&
                   node[i][j].f < minf)
                {
                    minf = node[i][j].f;
                    cr = i;
                    cc = j;
                }
            }
        }

        if(cr == -1)
        {
            printf("没有找到路径！\n");
            return 0;
        }

        if(cr == er && cc == ec)
            break;

        node[cr][cc].close = 1;        //找到过的最近的点close=1,标记为已经寻找，防止重复寻找

        for(k = 0; k < 4; k++)    //四种移动选择
        {
            int nr = cr + dir[k][0];
            int nc = cc + dir[k][1];

            if(nr < 0 || nr >= ROW || nc < 0 || nc >= COL)    //边界检测
                continue;

            if(map[nr][nc] == 0)                       //障碍物
                continue;

            if(node[nr][nc].close)                    //被探索过
                continue;

            if(node[cr][cc].g + 1 < node[nr][nc].g)            //g是已经走的距离   nr,nc是下一个点的坐标
            {
                node[nr][nc].g = node[cr][cc].g + 1;        //更新走的距离
                node[nr][nc].f =node[nr][nc].g + h(nr, nc, er, ec);       //更新期望值
//留下每个坐标的前一个坐标，用于后面回溯路线
                node[nr][nc].pr = cr;
                node[nr][nc].pc = cc;
//标记为这个值刚被修改，值得在一开始被检测
                node[nr][nc].open = 1;
            }
        }
    }

    printf("\n最短路径长度：%d\n", node[er][ec].g);

    int path[ROW * COL][2];
    int count = 0;

    i = er;
    j = ec;

    while(!(i == sr && j == sc))
    {
        path[count][0] = i;
        path[count][1] = j;
        count++;

        int tr = node[i][j].pr;
        int tc = node[i][j].pc;

        i = tr;
        j = tc;
    }

    path[count][0] = sr;
    path[count][1] = sc;
    count++;
    
//输出路径
    printf("\n最短路径：\n");
    for(i = count - 1; i >= 0; i--)
    {
        printf("(%d,%d)", path[i][0], path[i][1]);

        if(i != 0)
            printf(" -> ");
    }
//最后输出一遍地图
    printf("\n\n路径地图：\n\n");

    printf("   ");
    for(j = 0; j < COL; j++)
        printf("%d ", j);

    printf("\n");
    for(i = 0; i < ROW; i++)
    {
        printf("%2d ", i);

        for(j = 0; j < COL; j++)
        {
            int isPath = 0;

            for(k = 0; k < count; k++)
            {
                if(path[k][0] == i && path[k][1] == j)
                {
                    isPath = 1;
                    break;
                }
            }

            if(i == sr && j == sc)
                printf("S ");
            else if(i == er && j == ec)
                printf("E ");
            else if(map[i][j] == 0)
                printf("# ");
            else if(isPath)
                printf("* ");
            else
                printf(". ");
        }

        printf("\n");
    }

    return 0;
}
