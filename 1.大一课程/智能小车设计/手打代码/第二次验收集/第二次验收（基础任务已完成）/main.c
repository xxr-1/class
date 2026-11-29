#include <REGX52.H>
#include <INTRINS.h>
#include "Key.h"
#include "OLED.h"
#include "Timer.h"
#include "PC.h"
#include "Menu.h"
#include "UART.h"
void main()
{
	Time0_Init();
	OLED_Init();
	Menu_Show(); 
	UART_Init();
//  测试点亮点函数
//	OLED_ShowDot(1,1);
//	OLED_ShowDot(1,128);
//	OLED_ShowDot(64,1);
//	OLED_ShowDot(64,128);
	while(1)
	{
//		UART_SendByte_V('1');
		if(UART_sign!=-1)
		{
			UART_SendByte_V(UART_sign+'0');
			UART_sign=-1;
		}
		Ikey_Process();
		if(Calc_sign||write_sign)
		{
			Key_Process();
		}

		
		
	}
}