#include <REGX52.H>
#include <INTRINS.h>
unsigned char i;
void UART_Init(void)
{
	SCON=0x50 ;      //0101 0000
	PCON=0x80 ;        //00
	TMOD&=0x0F;    //八位自动重装
	TMOD|=0x20;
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
void UART_SendByte_V(unsigned char x)
{
	UART_SendByte(x);
	UART_SendByte('\n');
}
void delay_ms(int x)		//@11.0592MHz
{
	unsigned char i, j;
	while(x--)
	{
		i = 11;
		j = 190;
		
		do
		{
			while (--j);
		} while (--i);
	}
}
void main()
{
	UART_Init();
	while(1)
	{
		i++;
		UART_SendByte_V(i-'0');
		delay_ms(50);
		
		
	}
}