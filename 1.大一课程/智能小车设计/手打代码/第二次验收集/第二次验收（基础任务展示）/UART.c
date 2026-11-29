#include <REGX52.H>
#include "OLED.h"
void UART_Init(void)
{
	SCON=0x50;
	PCON|=0x80;
	
	TMOD=(TMOD&0x0F)|0x20;
	TH1=TH2=0xF4;
	ET1=0;
	TR1=1;
	EA=1;
	ES=0;
	
}
void UART_SendByte(unsigned char x)
{
	SBUF=x;
	while(TI==0);
	TI=0;
}
void UART_SendFinish(void)
{
//	UART_SendByte('\r');
	UART_SendByte('\n');	
}
void UART_SendByte_V(unsigned char x)
{
	UART_SendByte(x);
	UART_SendFinish();
}
void UART_SendNum(long x)
{
	unsigned char i;
	unsigned char Length=1;
	unsigned char sign;
	if(x<0)   
	{
		sign=0;
		x=-x;
	}
	else    {sign=1;}
	while(OLED_Pow(10,Length)<=x)
	{
			Length++;
	}
	if(sign==0)   {UART_SendByte('-');}
	else    UART_SendByte('+');
	for(i=0;i<Length;i++)
	{
		UART_SendByte((x/OLED_Pow(10,Length-i-1)%10)+'0');
	}
	UART_SendFinish();
}