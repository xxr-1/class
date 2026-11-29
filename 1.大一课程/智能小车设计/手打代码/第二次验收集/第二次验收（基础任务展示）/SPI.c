#include <REGX52.H>
#include "SPI.h"
void SPI_SendByte(unsigned char Byte,unsigned char cmd)
{
	unsigned char i;
	SPI_CS(0);
	if(cmd)      SPI_DC(1);
	else         SPI_DC(0);
	for(i=0;i<8;i++)
	{
		SPI_SCL(0);
		if(Byte&(0x80>>i))    SPI_SDA(1);
		else     SPI_SDA(0);
		SPI_SCL(1);
	}
	SPI_DC(0);
	SPI_CS(1);
}