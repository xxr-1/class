#ifndef __SPI_H
#define __SPI_H
#include <REGX52.H>

#define SPI_SCL(x)    P2_0=x
#define SPI_SDA(x)    P2_1=x
#define SPI_RES(x)    P2_2=x
#define SPI_DC(x)     P2_3=x
#define SPI_CS(x)     P2_4=x
void SPI_SendByte(unsigned char Byte,unsigned char cmd);






#endif