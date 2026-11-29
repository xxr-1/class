#ifndef __OLED_H
#define __OLED_H
void OLED_SetCursor(unsigned char Line,unsigned char Column);
void OLED_ShowChar(unsigned char Line,unsigned char Column,unsigned char Char);
void OLED_Init(void);
void OLED_ShowString(unsigned char Line,unsigned char Column,char *String);
void OLED_ShowNum(unsigned char Line,unsigned char Column,int Num);
void OLED_ShowFloat(unsigned char Line,unsigned char Column,float Float,unsigned char Length1,unsigned char Length2);
void OLED_ShowUnsignedNum(unsigned char Line,unsigned char Column,int Num);
void OLED_ShowLongString(unsigned char Line,unsigned char Column,char *String);
void OLED_Clear(void);
void OLED_ShowDot(unsigned char y,unsigned char x);
long OLED_Pow(unsigned char x,unsigned char y);

#endif