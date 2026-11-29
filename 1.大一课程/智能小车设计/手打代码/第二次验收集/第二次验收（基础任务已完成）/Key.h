#ifndef __KEY_H
#define __KEY_H
unsigned char Key_Check_One(unsigned char x);
void Key_Process(void);
void Key_Check(void);
void Ikey_Process(void);
void Ikey_Check(void);
unsigned char Ikey_Check_One(unsigned char x);
extern unsigned char xdata PC_list[40];
//独立按键从左到右是1,2,3,4
//矩阵按键分别为 1 2 3 +
//               4 5 6 -
//               7 8 9 *
//               d ( ) /
void PC_Clear(void);
extern char UART_sign;

#endif