#include <REGX52.H>
#include "OLED_font.h"
#include "SPI.h"
#define OLED_DATA   1
#define OLED_CMD    0
void delay_ms(int x)		//@11.0592MHz
{
	unsigned char i, j;
	while(x--)
	{
		i = 11;
		j = 190;
		
		do
		{
			while (--j);
		} while (--i);
	}
}
//修改只需要修改OLED_SendByte
void OLED_SendByte(unsigned char Byte,unsigned char cmd)
{
	SPI_SendByte(Byte,cmd);
}
void OLED_SetCursor(unsigned char Line,unsigned char Column)
{
	OLED_SendByte(0xB0|(Line&0x07),OLED_CMD);
	OLED_SendByte(0x10|((Column>>4)&0x0F),OLED_CMD);
	OLED_SendByte(Column&0x0F,OLED_CMD);
}
void OLED_ShowDot(unsigned char y,unsigned char x)
{
	unsigned char y_1,y_2;
	y_1=(y-1)/8;
	y_2=(y-1)%8;    //8->7
	OLED_SetCursor(y_1,x-1);
	OLED_SendByte(0x01<<y_2,OLED_DATA);
}
//大小变换修改OLED_ShowChar
void OLED_ShowChar(unsigned char Line,unsigned char Column,unsigned char Char)
{
	unsigned char i;
	OLED_SetCursor(Line-1,(Column-1)*6);
	for(i=0;i<6;i++)
	{
		OLED_SendByte(asc2_0806[Char-' '][i],OLED_DATA);
	}
}
void OLED_ShowString(unsigned char Line,unsigned char Column,char *String)
{
	unsigned char i;
	for(i=0;String[i]!='\0'&&i<=20-Column+1;i++)
	{
		OLED_ShowChar(Line,Column+i,String[i]);

	}
}
void OLED_ShowLongString(unsigned char Line,unsigned char Column,char *String)
{
	unsigned char i;
	for(i=0;String[i]!='\0';i++)
	{
		if(i==0)
		{
			OLED_ShowString(Line,Column,String);			
		}
		else if(i==21)
		{
			OLED_ShowString(Line+1,1,String+21);
		}
		else if(i==42)
		{
			OLED_ShowString(Line+2,1,String+42);
		}
	}
}
long OLED_Pow(unsigned char x,unsigned char y)
{
	unsigned char i;
	long Num=1;
	for(i=0;i<y;i++)
	{
		Num*=x;
	}
	return Num;
}
void OLED_ShowUnsignedNum(unsigned char Line,unsigned char Column,int Num)
{
	unsigned char Long=0;
	unsigned char i;
	if(Num==0)  Long=1;
	else 
	{
		while(OLED_Pow(10,Long)<=Num)
		{
			Long++;
		}
	}
	for(i=0;i<Long;i++)
	{
		OLED_ShowChar(Line,Column+i,Num/OLED_Pow(10,Long-i-1)%10+'0');
	}
	
}
void OLED_ShowNum(unsigned char Line,unsigned char Column,int Num)
{
	unsigned char Long=0;
	unsigned char i;
	unsigned char Num_sign=1;
	if(Num<0)   
	{
		Num=-Num;
		Num_sign=0;
	}
	if(Num==0)  Long=1;
	else 
	{
		while(OLED_Pow(10,Long)<=Num)
		{
			Long++;
		}
	}
	if(Num_sign==0)    OLED_ShowChar(Line,Column,'-');
	else   OLED_ShowChar(Line,Column,'+');
	for(i=0;i<Long;i++)
	{
		OLED_ShowChar(Line,Column+i+1,Num/OLED_Pow(10,Long-i-1)%10+'0');
	}
}
//void OLED_ShowFloat(unsigned char Line,unsigned char Column,float Float,unsigned char Length1,unsigned char Length2)
//{
//	unsigned char Float_Sign=1;
//	idata int Float_f;
//	idata int Float_i;
//	if(Float<0)    
//	{
//		Float=-Float;
//		Float_Sign=0;
//	}
//	Float_i=(int)Float;
//	Float_f=(Float-Float_i)*OLED_Pow(10,Length2)+0.5;
//	if(Float_f>=OLED_Pow(10,Length2))
//	{
//		Float_i+=1;
//		Float_f-=OLED_Pow(10,Length2);
//	}
//	if(Float_Sign==0)    OLED_ShowChar(Line,Column,'-');
//	else    OLED_ShowChar(Line,Column,'+');

//	OLED_ShowUnsignedNum(Line,Column+1,Float_i);
//  OLED_ShowChar(Line,Column+1+Length1,'.');
//	OLED_ShowUnsignedNum(Line,Column+2+Length1,Float_f);
//	
//	
//	
//}

	
void OLED_Clear(void)
{
	unsigned char i,j;
	for(i=0;i<8;i++)
	{
		OLED_SetCursor(i,0);
		for(j=0;j<128;j++)
		{
			SPI_SendByte(0x00,OLED_DATA);
		}
	}
}
void OLED_Init(void)
{
	  SPI_RES(0);
    delay_ms(10);
    SPI_RES(1);
    SPI_SendByte(0xAE, OLED_CMD); // display off
    SPI_SendByte(0x00, OLED_CMD); // set low col
    SPI_SendByte(0x10, OLED_CMD); // set high col
    SPI_SendByte(0x40, OLED_CMD); // set start line
    SPI_SendByte(0x81, OLED_CMD); // set contrast
    SPI_SendByte(0xCF, OLED_CMD); // contrast val
    SPI_SendByte(0xA1, OLED_CMD); // seg remap
    SPI_SendByte(0xC8, OLED_CMD); // com scan dec
    SPI_SendByte(0xA6, OLED_CMD); // normal display
    SPI_SendByte(0xA8, OLED_CMD); // multiplex
    SPI_SendByte(0x3F, OLED_CMD); // duty = 1/64
    SPI_SendByte(0xD3, OLED_CMD); // display offset
    SPI_SendByte(0x00, OLED_CMD); // no offset
    SPI_SendByte(0xD5, OLED_CMD); // osc divide
    SPI_SendByte(0x80, OLED_CMD); //
    SPI_SendByte(0xD9, OLED_CMD); // pre-charge
    SPI_SendByte(0xF1, OLED_CMD); //
    SPI_SendByte(0xDA, OLED_CMD); // com pins
    SPI_SendByte(0x12, OLED_CMD); //
    SPI_SendByte(0xDB, OLED_CMD); // vcomh
    SPI_SendByte(0x40, OLED_CMD); //
    SPI_SendByte(0x20, OLED_CMD); // addressing mode
    SPI_SendByte(0x02, OLED_CMD); //
    SPI_SendByte(0x8D, OLED_CMD); // charge pump
    SPI_SendByte(0x14, OLED_CMD); //
    SPI_SendByte(0xA4, OLED_CMD); // display all on resume
    SPI_SendByte(0xA6, OLED_CMD); // normal display
    OLED_Clear();
    SPI_SendByte(0xAF, OLED_CMD); /* display ON */
	
	
}