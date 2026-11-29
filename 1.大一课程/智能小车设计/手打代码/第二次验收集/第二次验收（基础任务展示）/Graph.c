#include "Menu.h"
#include "OLED.h"
#include "Graph.h"
#include "math.h"
#include "UART.h"
//可用行   5-32，32-59
void Graph_Draw(unsigned char func)
{
	long graph_max,graph_min,graph_now;
	int	x;
	int i;
	char y;
	if(func==Power_func)
	{
		OLED_ShowString(1,2,"y= *x3+ *x2+ *x+ ");
		OLED_ShowUnsignedNum(1,4,Menu_value_all[0]);
		OLED_ShowUnsignedNum(1,9,Menu_value_all[1]);
		OLED_ShowUnsignedNum(1,14,Menu_value_all[2]);
		OLED_ShowUnsignedNum(1,18,Menu_value_all[3]);	
//OLED_ShowUnsignedNum		
		graph_max=graph_min=Menu_value_all[3]  ;  //取D
		for(i=-63;i<=63;i++)
		{
			x=i*32*10/63;
			graph_now=(long)Menu_value_all[0]*x*x*x/1000+(long)Menu_value_all[1]*x*x/100+(long)Menu_value_all[2]*x/10+(long)Menu_value_all[3];
			if(graph_now>graph_max)     graph_max=graph_now;
			else if(graph_now<graph_min)     graph_min=graph_now;
		}
//		UART_SendNum(graph_max);
//		UART_SendNum(graph_min);
		graph_max=labs(graph_max)>labs(graph_min)?labs(graph_max):labs(graph_min);
		UART_SendNum(graph_max);
		for(i=-63;i<=63;i++)
		{
			x=i*32*10/63;
			graph_now=(long)Menu_value_all[0]*x*x*x/1000+(long)Menu_value_all[1]*x*x/100+(long)Menu_value_all[2]*x/10+(long)Menu_value_all[3];
//			UART_SendNum(graph_now);
			y=(graph_now*27)/graph_max;
//			UART_SendNum(y);
			//-->30
			OLED_ShowDot(36-y,i+64);  //y  9->36->63    x  1->127;
		}
	}
		OLED_ShowNum(8,1,-32);
		OLED_ShowNum(8,19,32);
		OLED_ShowNum(8,11,0);
}