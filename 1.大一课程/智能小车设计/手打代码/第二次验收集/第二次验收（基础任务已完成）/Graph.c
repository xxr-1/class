#include "Menu.h"
#include "OLED.h"
#include "Graph.h"
#include "math.h"
#include "UART.h"
#define PF_Draw  1
#define GA_Draw  2
#define TF_Draw  3
//可用行   5-32，32-59
void Graph_Draw(unsigned char func)
{
	long graph_max,graph_min,graph_now;
	int	x;
	int i;
	char y;
	if(func==PF_Draw)
	{
		OLED_ShowString(1,1," *x4+ *x3+ *x2+ *x+ ");
		OLED_ShowUnsignedNum(1,1,Menu_value_all[0]);
		OLED_ShowUnsignedNum(1,6,Menu_value_all[1]);
		OLED_ShowUnsignedNum(1,11,Menu_value_all[2]);
		OLED_ShowUnsignedNum(1,16,Menu_value_all[3]);	
		OLED_ShowUnsignedNum(1,20,Menu_value_all[4]);
		graph_max=graph_min=Menu_value_all[3]  ;  //取D
		for(i=-63;i<=63;i++)
		{
			x=i*32/63;
			graph_now=(long)Menu_value_all[0]*x*x*x*x+(long)Menu_value_all[1]*x*x*x+(long)Menu_value_all[2]*x*x+(long)Menu_value_all[3]*x+(long)Menu_value_all[4];
			if(graph_now>graph_max)     graph_max=graph_now;
			else if(graph_now<graph_min)     graph_min=graph_now;
		}
//		UART_SendNum(graph_max);
//		UART_SendNum(graph_min);
		graph_max=labs(graph_max)>labs(graph_min)?labs(graph_max):labs(graph_min);
//		UART_SendNum(graph_max);
		for(i=-63;i<=63;i++)
		{
			x=i*32/63;
			graph_now=(long)Menu_value_all[0]*x*x*x*x+(long)Menu_value_all[1]*x*x*x+(long)Menu_value_all[2]*x*x+(long)Menu_value_all[3]*x+(long)Menu_value_all[4];
//			UART_SendNum(graph_now);
			y=(graph_now*27)/graph_max;
//			UART_SendNum(y);
			//-->30
			OLED_ShowDot(36-y,i+64);  //y  9->36->63    x  1->127;
		}
	}
	else if(func==GA_Draw)
	{
		OLED_ShowString(1,2,"y=e(- *0.01*x2)");
		OLED_ShowUnsignedNum(1,7,Menu_value_all[5]);
		for(i=-63;i<63;i++)
		{
			x=i*32/63;
			y=exp(-x*x*Menu_value_all[5]*0.01)*25;
			OLED_ShowDot(36-y,i+64);
		}
	
	}
	else if(func==TF_Draw)
	{
		OLED_ShowString(1,2,"y= sinx+ cosx");
		OLED_ShowUnsignedNum(1,4,Menu_value_all[6]);
		OLED_ShowUnsignedNum(1,10,Menu_value_all[7]);	

		graph_max=(Menu_value_all[6]+Menu_value_all[7])*600;
//		UART_SendNum(graph_max);
		for(i=-63;i<=63;i++)
		{
			x=i*32*10/63;
			graph_now=Menu_value_all[6]*sin(x/10.0)*100+Menu_value_all[7]*cos(x/10.0)*100;
//			UART_SendNum(graph_now);
			y=graph_now*27/graph_max;
			OLED_ShowDot(36-y,i+64);
		}
	}
		OLED_ShowNum(8,1,-32);
		OLED_ShowNum(8,19,32);
		OLED_ShowNum(8,11,0);
}