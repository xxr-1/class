#ifndef __PWM_H
#define __PWM_H

#include "STC32G_PWM.h"
#include "STC32G_Delay.h"
#define PWM_5  P20
#define PWM_6  P21
#define AIN1  P45
#define AIN2  P27
#define BIN1  P25
#define BIN2  P26
void PWM_Init(void);
void PWM_SetL(int Speed);
void PWM_SetR(int Speed);
void	Timer_config(void);
void PWM_config(void);
void PWM_Run(int a,int b);
#endif