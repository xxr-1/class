#include "stdio.h"
int main()
{
	int a[10];
	int t;
	for(int i=0;i<8;i++)
	{
		scanf("%d",&a[i]);	
	}
	for(int i=0;i<7;i++)  //n-1趟
	{
		for(int j=0;j<7-i;j++)
		{
			if(a[j]<a[j+1])
			{
				t=a[j];
				a[j]=a[j+1];
				a[j+1]=t;		
			}
			
		}
	}
	for(int i=0;i<8;i++)
	{
		printf("%d",a[i]);
		
	}
	return 0;
}