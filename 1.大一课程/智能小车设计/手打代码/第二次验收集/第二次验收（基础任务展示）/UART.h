#ifndef __UART_H
#define __UART_H


void UART_Init(void);
void UART_SendByte(unsigned char x);
void UART_SendFinish(void);
void UART_SendByte_V(unsigned char x);
void UART_SendNum(long x);



#endif