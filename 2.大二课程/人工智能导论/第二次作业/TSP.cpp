#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define N 5
#define P 30
#define G 500

int d[N][N]={{0,2,9,10,7},{2,0,6,4,3},{9,6,0,8,5},
             {10,4,8,0,6},{7,3,5,6,0}}, a[P][N], b[P][N];

int len(int *x){
    int s=0;
    for(int i=0;i<N;i++) s+=d[x[i]][x[(i+1)%N]];
    return s;
}
void init(int *x){
    for(int i=0;i<N;i++) x[i]=i;
    for(int i=N-1;i;i--){int j=rand()%(i+1),t=x[i];x[i]=x[j];x[j]=t;}
}
int select(){
    int x=rand()%P,y=rand()%P;
    return len(a[x])<len(a[y])?x:y;
}
void cross(int *x,int *y,int *z){
    int l=rand()%N,r=rand()%N,k;
    if(l>r){k=l;l=r;r=k;}
    for(int i=0;i<N;i++) z[i]=-1;
    for(int i=l;i<=r;i++) z[i]=x[i];
    k=(r+1)%N;
    for(int i=0;i<N;i++){
        int v=y[(r+1+i)%N],used=0;
        for(int j=l;j<=r;j++) if(z[j]==v) used=1;
        if(!used){z[k]=v;k=(k+1)%N;}
    }
}
int main(){
    srand((unsigned)time(NULL));
    for(int i=0;i<P;i++) init(a[i]);
    for(int g=0;g<G;g++){
        for(int i=0;i<P;i++){
            int x=select(),y=select(); cross(a[x],a[y],b[i]);
            if(rand()%100<10){int u=rand()%N,v=rand()%N,t=b[i][u];
                              b[i][u]=b[i][v];b[i][v]=t;}
        }
        for(int i=0;i<P;i++)for(int j=0;j<N;j++)a[i][j]=b[i][j];
    }
    int best=0;
    for(int i=1;i<P;i++)if(len(a[i])<len(a[best]))best=i;
    printf("最短距离：%d\n路线：",len(a[best]));
    for(int i=0;i<N;i++)printf("%d -> ",a[best][i]+1);
    printf("%d\n",a[best][0]+1);
}