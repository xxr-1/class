#include "Menu.h"
#include "OLED.h"
#include "Graph.h"
/*
typedef struct Menu_id
{
	uc id;
	uc parent_id;
	uc kid_id;
	uc name[7];
	uc kid_num;
	uc value_id;
	 
}Menu_id;
*/
uc Calc_sign=0;
uc write_sign=0;
uc Draw_sign=0;
xdata uc Menu_value_all[]=
{
	1,   //Ax3
	2,   //Bx2
	3,   //Cx
	4,   //D
};
xdata Menu_id Menu_all[]=
{
	{Menu,Menu,Calc,"Menu",2,-1},
	{Calc,Menu,Calc_in,"Calc",1,-1},
	{Func,Menu,PF,"Func",1,-1},
	{Calc_in,Calc,Calc_in,"Calc.",0,-1},
	{PF,Func,Ax3,"PF",5,-1},
	{Ax3,PF,Ax3,"Ax**3",0,Ax3_value},
	{Bx2,PF,Bx2,"Bx**2",0,Bx2_value},
	{Cx,PF,Cx,"Cx",0,Cx_value},
	{D,PF,D,"D",0,D_value},
	{Draw,PF,Draw,"Draw",0,-1},
	
};

uc menu_current=Calc,menu_parent=Menu;
void Menu_next(void)
{
	if(Draw_sign)
	{
		return;
	}
	if(write_sign==0)
	{
		OLED_ShowChar(menu_current-Menu_all[menu_parent].kid_id+1,1,' ');
		if(menu_current==Menu_all[menu_parent].kid_id+Menu_all[menu_parent].kid_num-1)
		{
			menu_current=Menu_all[menu_parent].kid_id;
		}
		else
		{
			menu_current+=1;
		}
		Menu_Show();
	}
}
void Menu_setvalue(unsigned char x)
{
	Menu_value_all[Menu_all[menu_current].value_id]=x;
	OLED_ShowString(menu_current-Menu_all[menu_parent].kid_id+1,19,"  ");
	Menu_Show();
}

void Menu_Before(void)
{
	if(Draw_sign)
	{
		return;
	}
	if(write_sign==0)
	{
		OLED_ShowChar(menu_current-Menu_all[menu_parent].kid_id+1,1,' ');
		if(menu_current==Menu_all[menu_parent].kid_id)
		{
			menu_current=Menu_all[menu_parent].kid_id+Menu_all[menu_parent].kid_num-1;
		}
		else
		{
			menu_current--;
		}
		Menu_Show();
	}
}
volatile uc key_try=0;
void Menu_High(void)
{
	if(Draw_sign==1)
	{
		Draw_sign=0;
		OLED_Clear();
		Menu_Show();
		return;
	}
	if(write_sign==0)
	{
		if(menu_parent==Menu)
		{
			menu_current=Calc;
		}
		else
		{
			if(menu_current==Calc_in)
			{
				Calc_sign=0;
			}
			menu_current=menu_parent;
			menu_parent=Menu_all[menu_current].parent_id;
		}	
		OLED_Clear();
		Menu_Show();
	}
	else
	{
		write_sign=0;
		OLED_ShowChar(menu_current-Menu_all[menu_parent].kid_id+1,1,' ');
		Menu_Show();
	}
}
void Menu_Low(void)
{
	if(Draw_sign)
	{
		return;
	}
	if(!write_sign)
	{
		if(Menu_all[menu_current].value_id!=-1)
		{
			write_sign=1;
			OLED_ShowChar(menu_current-Menu_all[menu_parent].kid_id+1,1,' ');
			Menu_Show();
			return ;
		}
		else
		{
			if(menu_current==Draw)
			{
				OLED_Clear();
				Draw_sign=1;
//				Menu_Show();
				Graph_Draw(Power_func);
				return;
			}
			if(menu_current==Calc)
			{
				Calc_sign=1;
			}
			if(menu_current==Menu_all[menu_current].kid_id)
			{
				return ;
			}
			menu_current=Menu_all[menu_current].kid_id;
			menu_parent=Menu_all[menu_current].parent_id;
		}
		OLED_Clear();
		Menu_Show();
	}
	else
	{
		write_sign=0;
		OLED_ShowChar(menu_current-Menu_all[menu_parent].kid_id+1,1,' ');
		Menu_Show();
	}
}
void Menu_Show(void)
{
	uc i;
	uc menu_temp=Menu_all[menu_parent].kid_id;
	for(i=0;i<Menu_all[menu_parent].kid_num;i++)
	{
		if(menu_temp+i==menu_current)
		{
			OLED_ShowChar(i+1,1,'>');
			if(write_sign)
			{
				OLED_ShowChar(i+1,1,'<');
			}
		}
		if(Menu_all[menu_temp+i].value_id!=-1)
		{
			OLED_ShowNum(i+1,19,Menu_value_all[Menu_all[menu_temp+i].value_id]);
		}
		OLED_ShowString(i+1,2,Menu_all[menu_temp+i].name);
	}
}
