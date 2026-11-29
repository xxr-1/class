//#include "Key.h"
//#include "PC.h"
//#include "OLED.h"
////PC_list[];
//// + - 优先级为1 
//// * / 优先级为2
//// ( 优先级为0
//idata int PC_list_num[10];
//idata unsigned char PC_list_sym[10];
//unsigned char PC_num_long=0;
//unsigned char PC_sym_long=0;
//unsigned char PC_Priority(unsigned char x)
//{
//	switch(x)
//	{
//		case '+':
//			return 1;
//		case '-':
//			return 1;
//		case '*':
//			return 2;
//		case '/':
//			return 2;
//		case '(':
//			return 0;
//	}
//	return 0;
//}
//int PC_Calc_One(int a,int b,unsigned char op)
//{
//	switch(op)
//	{
//		case '+':
//			return a+b;
//		case '-':
//			return a-b;
//		case '*':
//			return a*b;
//		case '/':
//			return a/b;
//	}
//	return 0;
//}
//void PC_Calc(void)
//{
//	unsigned char i;
//	idata int PC_num_temp=0;
//	PC_num_long=0;
//	PC_sym_long=0;
//	PC_list_num[0]=0;
//	for(i=0;i<PC_Long;i++)
//	{
//		if(PC_list[i]>='0'&&PC_list[i]<='9')
//		{
//			while(PC_list[i]>='0'&&PC_list[i]<='9')
//			{
//				PC_num_temp=PC_num_temp*10+(PC_list[i]-'0');
//				i++;
//			}
//			i--;
//			PC_list_num[PC_num_long++]=PC_num_temp;
//			PC_num_temp=0;		
//		}
//		else
//		{
//			if(PC_list[i]=='(')
//			{
//				PC_list_sym[PC_sym_long++]='(';
//			}
//			else if(PC_list[i]==')')
//			{
//				while(PC_list_sym[PC_sym_long-1]!='(')
//				{
//					PC_sym_long--;
//					PC_list_num[PC_num_long-2]=PC_Calc_One(PC_list_num[PC_num_long-2],PC_list_num[PC_num_long-1],PC_list_sym[PC_sym_long]);
//					PC_num_long--;
//				}
//				PC_sym_long--;
//			}
//			else
//			{
//				PC_list_sym[PC_sym_long]=PC_list[i];
//				PC_sym_long++;
//				while(PC_Priority(PC_list_sym[PC_sym_long-2])>=PC_Priority(PC_list[i])&&PC_sym_long>=2)
//				{
//          PC_sym_long--;
//					PC_num_long--;
//					PC_list_num[PC_num_long-1]=PC_Calc_One(PC_list_num[PC_num_long-1],PC_list_num[PC_num_long],PC_list_sym[PC_sym_long-1]);
//					PC_list_sym[PC_sym_long-1]=PC_list[i];
//				}
//				
//			}		
//		}
//	}
//	while(PC_sym_long>=1)
//	{
//		PC_num_long--;
//		PC_list_num[PC_num_long-1]=PC_Calc_One(PC_list_num[PC_num_long-1],PC_list_num[PC_num_long],PC_list_sym[PC_sym_long-1]);
//		PC_sym_long--;
//	}
//	OLED_ShowString(8,1,"        ");
//	OLED_ShowNum(8,1,PC_list_num[0]);
//}
