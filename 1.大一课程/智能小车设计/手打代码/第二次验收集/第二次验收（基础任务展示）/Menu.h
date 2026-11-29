#ifndef __MENU_H
#define __MENU_H
#define  uc unsigned char  
/*菜单结构
Menu

Calc
Func

Calc_in

PF  幂函数      ->ax**3,bx**2,cx,d,draw

draw_in




*/
typedef struct Menu_id
{
	uc id;
	uc parent_id;
	uc kid_id;
	uc name[7];
	uc kid_num;
	uc value_id;
	 
}Menu_id;
typedef enum 
{
	Menu=0,
//第一级菜单	
	Calc,
	Func,
	
//第二级菜单
	Calc_in,
	
	PF,   //幂函数

//第三级菜单
	Ax3,
	Bx2,
	Cx,
	D,
	Draw,
//第四级菜单
	
}menu_id;

enum
{
	Ax3_value =0,
	Bx2_value,
	Cx_value,
	D_value,
};
#define term_num   4
void Menu_Show(void);
void Menu_Next(void);
void Menu_Before(void);
void Menu_High(void);
void Menu_Low(void);
extern uc Calc_sign;
extern uc menu_current;
extern uc volatile key_try;
extern uc write_sign;
void Menu_setvalue(unsigned char x);
extern xdata uc Menu_value_all[];










#endif



