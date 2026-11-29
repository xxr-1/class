#include "stdio.h"
#include "string.h"
int main()
{
	char a[10][10]={"me","you"};
	char aa[10];
	int k=2;
	int i;
	scanf("%s",aa);
	while(strcmp(aa,"end"))
	{
		for(i=0;i<k;i++)
		{
			if(strcmp(aa,a[i])==0)
			{
				printf("has");
				break;
			}
		}
		if(i==k)
		{			
			strcpy(a[k],aa);
			k++;
			for(int j=0;j<k;j++)
			{
				printf("%s ",a[j]);	
			}
		}
		scanf("%s",aa);		
	}
}