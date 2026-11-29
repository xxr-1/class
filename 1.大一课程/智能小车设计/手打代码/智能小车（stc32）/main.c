#include <STC32G.H>
#include "PWM.h"
#include "IRT.h"
int main()
{
	WTST = 0;		//设置程序指令延时参数，赋值为0可将CPU执行指令的速度设置为最快
	EAXSFR();		//扩展SFR(XFR)访问使能 
	CKCON = 0; 
	PWM_Init();
	IRT_Init();
	Timer_config();
	PWM_config();
//	AIN1=0;
//	AIN2=1;
//	BIN1=1;
//	BIN2=0;
//	PWM_5=1;
//	PWM_6=1;
	EA=1;
	PWM_Run(100,100);
	while(1)
	{
		if(Status==FOLLOW_LINE)
		{
			IRT_Process_Line();
			P41=1;
			P42=0;
			P44=0;
		}
		else if(Status==ENTER_BRANCH)
		{
			IRT_Process_Branch();
			P41=0;
			P42=1;
			P44=0;
		}
		else if(Status==DEAD_END)
		{
			IRT_Process_End();
			P41=0;
			P42=0;
			P44=1;
		}
		else if(Status==CROSS)
		{
			IRT_Process_Cross();
		}
//		delay_ms(1);
	}
}