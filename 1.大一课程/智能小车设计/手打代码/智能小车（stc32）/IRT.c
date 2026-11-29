#include <STC32G.H>
#include "PWM.h"
#include "IRT.h"
//3 4 2 1 0
#define IRT1  P03
#define IRT2  P04
#define IRT3  P02
#define IRT4  P01
#define IRT5  P00
char pro_irt;
char IRT_Sum;
int Line_loss;
int  P_Speed=100;
int Turn_Pending;
long branch_time;
char re_irt;  //进入岔路的标志位
char Turn_flag  ;  //遇到死路尽头后完全转过弯的标志
int branch_count;
char deep_irt;
int Status=FOLLOW_LINE;
void IRT_Init(void)
{
  P0M0&=~(0x1F);     //   ttt0 0000
	P0M1|=0x1f; 	
}
unsigned char IRT_Sum_Get()
{
	IRT_Sum=0;
	if(IRT1)   IRT_Sum+=16;
  if(IRT2)   IRT_Sum+=8;
  if(IRT3)   IRT_Sum+=4;
  if(IRT4)   IRT_Sum+=2;
  if(IRT5)   IRT_Sum+=1;	
	return IRT_Sum;
}
void Process_Line(unsigned char IRT_Sum)
{
	if(Line_loss>0)
	{
		Line_loss--;
	}
	if(Line_loss==0&&deep_irt!=0)
	{
		deep_irt=0;
	}
	if(IRT_Sum==4)
	{
		if(pro_irt==2)
		{
			pro_irt=0;
			PWM_Run(100,-60);
			delay_ms(20);
			return;
		}
		else if(pro_irt==-2)
		{
			pro_irt=0;
			PWM_Run(-60,100);
			delay_ms(20);
			return ;
		}
		PWM_Run(95,95);
	}
	else if(IRT_Sum==8||IRT_Sum==12)
	{
		PWM_Run(75,100);
	}
	else if(IRT_Sum==2||IRT_Sum==6)
	{
		PWM_Run(100,75);
	}
	else if(IRT_Sum==16||IRT_Sum==24||IRT_Sum==20||IRT_Sum==28)
	{
		PWM_Run(-90,90);
		pro_irt=2;     //右偏
		deep_irt=2;
		Line_loss=10000;
	}
	else if(IRT_Sum==1||IRT_Sum==3||IRT_Sum==5||IRT_Sum==7)
	{
		PWM_Run(90,-90);
		pro_irt=-2;
		deep_irt=-2;
		Line_loss=10000;
	}
	else if(IRT_Sum==0)
	{
		if(deep_irt!=0)
		{
			if(deep_irt==-2)
			{
				PWM_Run(90,-90);
			}
			else if(deep_irt==2)
			{
				PWM_Run(-90,90);
			}
		}
		else
		{
			if(pro_irt==-2)
			{	
				PWM_Run(90,-90);
			}
			else if(pro_irt==2)
			{
				PWM_Run(-90,90);
			}
		}
	}
}
int Cross_Pending(int IRT_Sum)
{
	if(IRT_Sum==31||IRT_Sum==30||IRT_Sum==14||IRT_Sum==15)   return 1;
	else   return 0;
}
void IRT_Process_Line(void)
{
	IRT_Sum=IRT_Sum_Get();
//	IRT_Sum=16*IRT1+8*IRT2+4*IRT3+2*IRT4+1*IRT5;  //    1 black   0 write
	Process_Line(IRT_Sum);
	if(re_irt!=0&&Cross_Pending(IRT_Sum))
	{
		Status=CROSS;
		PWM_Run(100,100);
		return;
	}
	if((IRT_Sum==5||IRT_Sum==7)&&re_irt!=2)
	{
		P_Speed=90;
		branch_count++;
		re_irt=-2;   // 右转
	}
	else if((IRT_Sum==20||IRT_Sum==28)&&re_irt!=-2)
	{
		P_Speed=90;
		branch_count++;
		re_irt=2;
	}
	else
	{
		P_Speed=100;
		branch_count=0;
		re_irt=0;
	}
	if(branch_count>400)
	{
		branch_count=0;
		Status=ENTER_BRANCH;
		Turn_Pending=0;
		branch_time=20000;
//		P41=0;
//		P42=1;
//		P44=0;
		if(re_irt==-2)
		{
			PWM_Run(90,-90);
			delay_ms(200);
		}
		else if(re_irt==2)
		{
			PWM_Run(-90,90);
			delay_ms(200);
		}	
	}
}
void IRT_Process_Branch(void)
{
	P_Speed=100;
	if(branch_time>0)
	{
		branch_time--;
	}
	IRT_Sum=IRT_Sum_Get();
	Process_Line(IRT_Sum);
//	IRT_Sum=16*IRT1+8*IRT2+4*IRT3+2*IRT4+1*IRT5;  //    1 black   0 write
	if((IRT_Sum==31)&&branch_time<=19900)
	{
//		Turn_Pending=0;
		Status=DEAD_END;
		Turn_flag=0;
		P_Speed=100;
		P41=0;
		P42=0;
		P44=1;
		if(deep_irt==-2)
		{
			PWM_Run(100,-100);
		}
		else if(deep_irt==-2)
		{
			PWM_Run(-100,100);
		}
		delay_ms(250);		
	}	
	if(branch_time>19900&&Cross_Pending(IRT_Sum))
	{
		Status=CROSS;
		return;
	}
	if(branch_time==0)
	{
		P_Speed=100;
		Status=FOLLOW_LINE;
	}
}
void IRT_Process_End(void)
{
	IRT_Sum=IRT_Sum_Get();
	if(IRT_Sum==4)
	{
		Turn_flag=1;
	}
	if((IRT_Sum==14||IRT_Sum==15||IRT_Sum==30||IRT_Sum==31)&&Turn_flag==1)
	{
		if(re_irt==-2)
		{
			pro_irt=-2;
			PWM_Run(100,-70);
			delay_ms(300);
			Status=FOLLOW_LINE;
		}
		else if(re_irt==2)
		{
			PWM_Run(-70,100);
			pro_irt=2;
			delay_ms(300);
			Status=FOLLOW_LINE;
		}
	}
	else
	{
		Process_Line(IRT_Sum);
	}
}
void IRT_Process_Cross(void)
{
	PWM_Run(100,100);
	delay_ms(50);
	Status=FOLLOW_LINE;
}