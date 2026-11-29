#include <REGX52.H>

void Time0_Init(void)
{
	TMOD&=0xF0;
	TMOD|=0x01;
	TH0=0xFC;
	TL0=0x18;
	TR0=1;
	IT0=1;
	PT0=0;
	ET0=1;
	EA=1;
	
	
}