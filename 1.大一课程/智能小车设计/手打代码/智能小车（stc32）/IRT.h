#ifndef __IRT_H
#define __IRT_H
void IRT_Init(void);
void IRT_Process(void);
void IRT_Process_Line(void);
void IRT_Process_Branch(void);
void IRT_Process_End(void);
void IRT_Process_Cross(void);
enum 
{
	FOLLOW_LINE=0,
	ENTER_BRANCH,
	DEAD_END,
	CROSS,
};
extern int Status;
extern int P_Speed;

#endif