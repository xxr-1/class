#include <STC32G.H>
#include "PWM.h"
#include  "STC32G_Timer.h"
#include "IRT.h"
#include	"STC32G_NVIC.h"
u16 PWM_Period = 2000;
PWMx_Duty PWMB_Duty;
#define MAIN_Fosc		24000000L
void PWM_Init(void)
{
	P2M1=0x00;
	P2M0=0xFF;
	P4M1&=~(0x01<<5);
	P4M0|=(0x01<<5);
	P4M1&=~(0x16);
	P4M0|=(0x16);
}
void	Timer_config(void)
{
	TIM_InitTypeDef		TIM_InitStructure;
	TIM_InitStructure.TIM_Mode      = TIM_16BitAutoReload;	
	TIM_InitStructure.TIM_ClkSource = TIM_CLOCK_1T;		
	TIM_InitStructure.TIM_ClkOut    = DISABLE;			
	TIM_InitStructure.TIM_Value     = (u16)(65536UL - (MAIN_Fosc / 1000UL));		
	TIM_InitStructure.TIM_PS        = 0;				
	TIM_InitStructure.TIM_Run       = ENABLE;				
	Timer_Inilize(Timer0,&TIM_InitStructure);				
	NVIC_Timer0_Init(ENABLE,Priority_0);		
}
void	PWM_config(void)
{
	PWMx_InitDefine		PWMx_InitStructure;

	PWMx_InitStructure.PWM_Mode    =	CCMRn_PWM_MODE1;	
	PWMx_InitStructure.PWM_Duty    = PWMB_Duty.PWM5_Duty;	
	PWMx_InitStructure.PWM_EnoSelect   = ENO5P;				
	PWM_Configuration(PWM5, &PWMx_InitStructure);				

	PWMx_InitStructure.PWM_Mode    =	CCMRn_PWM_MODE1;	
	PWMx_InitStructure.PWM_Duty    = PWMB_Duty.PWM6_Duty;	
	PWMx_InitStructure.PWM_EnoSelect   = ENO6P;					
	PWM_Configuration(PWM6, &PWMx_InitStructure);		
	
	PWMx_InitStructure.PWM_Period   = PWM_Period; 
	PWMx_InitStructure.PWM_DeadTime = 0;								
	PWMx_InitStructure.PWM_MainOutEnable= ENABLE;				
	PWMx_InitStructure.PWM_CEN_Enable   = ENABLE;				
	PWM_Configuration(PWMB, &PWMx_InitStructure);				

	PWM6_USE_P21();
	PWM5_USE_P20();
	NVIC_PWM_Init(PWMB,DISABLE,Priority_0);
}
void PWM_SetL(int Speed)
{
	if(Speed<0)
	{
		AIN1=1;
		AIN2=0;
		Speed=-Speed;
	}
	else
	{
		AIN1=0;
		AIN2=1;
	}
/*设置占空比   */
	PWMB_Duty.PWM6_Duty = Speed*(PWM_Period/100); 
//	UpdatePwm(PWMB, &PWMB_Duty);	
/*             */
	
}
void PWM_SetR(int Speed)
{
	if(Speed<0)
	{
		BIN1=0;
		BIN2=1;
		Speed=-Speed;
	}
	else
	{
		BIN1=1;
		BIN2=0;
	}
/*设置占空比   */
	PWMB_Duty.PWM5_Duty = Speed*(PWM_Period/100); 
//	UpdatePwm(PWMB, &PWMB_Duty);
/*             */	
}
void PWM_Run(int a,int b)
{
	PWM_SetL(a*P_Speed*0.90/100);
	PWM_SetR(b*P_Speed*0.90/100);
	UpdatePwm(PWMB, &PWMB_Duty);	
}