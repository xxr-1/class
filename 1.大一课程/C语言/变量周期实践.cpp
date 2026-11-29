#include "stdio.h"
int pow(int a,int b)
{
	static int m;
	m+=a*b;
	return m;
}
int main()
{
	int c=2,d=3;
	printf("%d",pow(c,d));
	printf("%d",pow(c,d));
//	printf("%d",m);
}