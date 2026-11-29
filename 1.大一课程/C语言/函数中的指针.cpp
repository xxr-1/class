#include "stdio.h"
void Mystr(char *m,char *n)
{
	for(;*m!='\0';m++);
	for(;*n!='\0';m++,n++)
	{
		*m=*n;
	}
	*m='\0';
}
int main()
{
	char a[80],b[40];
	gets(a);
	gets(b);
	Mystr(a,b);
	printf("%s",a);
}