#include <REGX52.H>
#include "OLED.h"
#include "PC.h"
#include "Menu.h"
#include "Key.h"
#include "Graph.h"
#include "UART.h"
#define Mode_Graph   0
#define Mode_PC      0
int Time_Count=0;
int key_num=0;
unsigned char Mode;
char UART_sign=-1;
idata unsigned char s[5][5];
xdata unsigned char key_sign[5][5];  //执行操作标志位
idata unsigned char is[5];
xdata unsigned char ikey_sign[5];
unsigned char xdata PC_list[40]="";
unsigned char PC_Long=0;
unsigned char Ikey_Check_One(unsigned char x)
{
	switch(x)
	{
		case 1:
			if(P3_1==0)    return 1;
			break;
		case 2:
			if(P3_0==0)    return 1;
			break;
		case 3:
			if(P3_2==0)    return 1;
			break;
		case 4:
			if(P3_3==0)    return 1;
			break;

	}
	return 0;
}
unsigned char Key_Check_One(unsigned char x)
{
	switch(x)
	{
		case 1:
			if(P1_7==0)   return 1;
			break;
		case 2:
			if(P1_6==0)    return 1;
			break;
		case 3:
			if(P1_5==0)    return 1;
			break;
		case 4:
			if(P1_4==0)    return 1;
			break;
	}
	return 0;	
}
void Ikey_Process(void)
{
	unsigned char i;
	for(i=1;i<=4;i++)
	{
		if(ikey_sign[i]==1)
		{
			ikey_sign[i]=0;
			switch(i)
			{
				case 1:
					if(!Calc_sign)
					{
						Menu_Before();
					}
					break;
				case 2:
					if(!Calc_sign)
					{
						Menu_Next();
					}
					break;
				case 3:
					if(Calc_sign==1)
					{
//						PC_Calc();
					}
					else 
					{
						Menu_Low();
					}
					break;
				case 4:
					if(Calc_sign)
					{
						PC_Clear();
					}
					Menu_High();
					break;				
			}
		}
	}
}
void Key_Process(void)
{
	unsigned char i,j;
	for(i=1;i<=4;i++)
	{
		for(j=1;j<=4;j++)
		{
			if(key_sign[i][j]==1)
			{
				key_sign[i][j]=0;
//				UART_SendByte_V((j-1)*4+i-1+'0');
				UART_sign=(j-1)*4+i-1;
//数字键
				if((i<=3&&j<=3)||(i==2&&j==4))
				{
					if(i==2&&j==4)
					{
						if(Calc_sign)
						{
							PC_list[PC_Long++]='0';
						}
						else if(write_sign)
						{
							Menu_setvalue(0);
							return;
						}
					}
					else 
					{
						if(Calc_sign)
						{
							PC_list[PC_Long]=(j-1)*3+i+'0';    //i为列
							PC_Long++;
						}
						else if(write_sign)
						{
							Menu_setvalue((j-1)*3+i);
						}
					}
					//0->1  1时有一个数字     21有21个  22超了
				}
//后退键
				else if (i==1&&j==4&&PC_Long>=1)
				{
					PC_list[PC_Long-1]='\0';
					OLED_ShowChar((PC_Long-1)/21+2,(PC_Long-1)%21+1,' ');
					PC_Long--;
				}
//符号键
				else 
				{
					if(i==4&&j==1)
					{
						PC_list[PC_Long]='+';
						PC_Long++;
					}
					else if(i==4&&j==2)
					{
						PC_list[PC_Long]='-';
						PC_Long++;
					}
					else if(i==4&&j==3)
					{
						PC_list[PC_Long]='*';
						PC_Long++;
					}
					else if(i==4&&j==4)
					{
						PC_list[PC_Long]='/';
						PC_Long++;
					}
					else if(i==3&&j==4)
					{
						PC_list[PC_Long]='(';
						PC_Long++;
					}
//					else if(i==2&&j==4)
//					{
//						PC_list[PC_Long]='(';
//						PC_Long++;
//					}			
				}
				OLED_ShowLongString(2,1,PC_list);
			}
			else if(key_sign[i][j]==2)
			{
				key_sign[i][j]=0;
				if(i==3&&j==4)
				{
					PC_list[PC_Long++]=')';
				}
				OLED_ShowLongString(2,1,PC_list);				
			}
		}
	}
}
void Ikey_Check(void)
{
	unsigned char i;
	for(i=1;i<5;i++)
	{
		if(is[i]==0)
		{
			if(Ikey_Check_One(i)==1)
			{
				is[i]=1;
			}
		}
		else if(is[i]==1)
		{
			if(Ikey_Check_One(i)==0)
			{
				is[i]=0;
				ikey_sign[i]=1;
			}
		}
		
	}
}
unsigned char Key_Double_Check(unsigned char i,unsigned char j)
{
	if(i==3&&j==4)
	{
		return 1;
	}
	else {return 0;}
}
unsigned char Key_Time=0; 
//状态机   0 未启动    1  按键按下     2 长按     3 双击   4 状态残留 
void Key_Check_In(unsigned char i)
{
	unsigned char j;
	for(j=1;j<=4;j++)    //i为列
		{
			if(s[i][j]==0)
			{
				if(Key_Check_One(j))
				{
					s[i][j]=1;
					Key_Time=500;
				}
			}
			
			else if(s[i][j]==1)
			{
				if(!Key_Check_One(j))
				{
					if(Key_Double_Check(i,j))
					{
						s[i][j]=4;
						Key_Time=200;		
					}
					else
					{
						key_sign[i][j]=1;
						s[i][j]=0;
					}
				}
				else if(Key_Time==0)
				{
					s[i][j]=2;
					Key_Time=100;
				}
			}
			
			else if(s[i][j]==2)
			{
				if(Key_Time==0)
				{
					Key_Time=100;
					key_sign[i][j]=1;
				}
				else if(!Key_Check_One(j))
				{
					s[i][j]=0;
				}
			}
			else if(s[i][j]==3)
			{
				if(!Key_Check_One(j))
				{
					s[i][j]=0;
					key_sign[i][j]=2;
				}
				
			}
			else if(s[i][j]==4)
			{
				if(Key_Time==0)
				{
					s[i][j]=0;
					key_sign[i][j]=1;						
				}
				else if(Key_Check_One(j))
				{
					s[i][j]=3;
				}
				
			}
		}
}
void Key_Check(void)
{
	unsigned char i;
	for(i=1;i<=4;i++)
	{
		switch (i)
		{
			case 1:
				P1=0xFF;
				P1_3=0;
				Key_Check_In(1);
				break;
			case 2:
				P1=0xFF;
				P1_2=0;
				Key_Check_In(2);
				break;
			case 3:
				P1=0xFF;
				P1_1=0;
				Key_Check_In(3);
				break;
			case 4:
				P1=0xFF;
				P1_0=0;
				Key_Check_In(4);
				break;
		}
	}
}
void Timer0_Rountine(void) interrupt 1
{

	TH0=0xFC;
	TL0=0x18;
	Time_Count++;
	if(Key_Time>0)
	{
		Key_Time--;
	}
	if(Time_Count>=20)
	{
		Time_Count=0;
		Ikey_Check();
		if(Calc_sign||write_sign)
		{
			Key_Check();	
		}
	}
}
void PC_Clear(void)
{
	while(--PC_Long)
	{
		PC_list[PC_Long]=' ';
	}
}