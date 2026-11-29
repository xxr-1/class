#include <reg51.h>
#include <string.h>

#define MAX_LEN 32

// 表达式缓存（仅32字节，非常省RAM）
unsigned char expr[MAX_LEN];
unsigned char len = 0;

// 双栈（开小一点，C51够用）
int    num_stack[16];
unsigned char op_stack[16];
int    num_top = -1;
int    op_top  = -1;

// 按键模拟（你换成实际键盘扫描即可）
// 示例：key = '0'~'9','+','-','*','/','(',')','=','B'(退格)
void input_key(unsigned char key)
{
    if(key >= '0' && key <= '9'){
        if(len < MAX_LEN-1){
            expr[len++] = key;
            expr[len] = 0;
        }
    }
    else if(key == '+'||key == '-'||key == '*'||key == '/'||
            key == '('||key == ')'){
        if(len < MAX_LEN-1){
            expr[len++] = key;
            expr[len] = 0;
        }
    }
    else if(key == 'B'){  // 退格
        if(len > 0){
            len--;
            expr[len] = 0;
        }
    }
    else if(key == '='){  // 计算
        expr[len] = 0;
        calc_expression();
    }
}

// 运算符优先级
int priority(unsigned char op)
{
    switch(op){
        case '+': case '-': return 1;
        case '*': case '/': return 2;
        case '(':           return 0;
        default:            return 0;
    }
}

// 计算一次二元运算
int calc(int a, int b, unsigned char op)
{
    switch(op){
        case '+': return a + b;
        case '-': return a - b;
        case '*': return a * b;
        case '/': return b != 0 ? a / b : 0;
        default:  return 0;
    }
}

// 清空栈
void clear_stack(void)
{
    num_top = -1;
    op_top  = -1;
}

// 双栈法核心计算
void calc_expression(void)
{
    int i, num;
    unsigned char c, op;

    clear_stack();

    for(i = 0; expr[i] != 0; i++){
        c = expr[i];

        // 数字
        if(c >= '0' && c <= '9'){
            num = 0;
            while(expr[i] >= '0' && expr[i] <= '9'){
                num = num *10 + (expr[i] - '0');
                i++;
            }
            i--;
            num_stack[++num_top] = num;
        }
        // 左括号
        else if(c == '('){
            op_stack[++op_top] = c;
        }
        // 右括号
        else if(c == ')'){
            while(op_stack[op_top] != '('){
                op = op_stack[op_top--];
                num_stack[num_top-1] = calc(num_stack[num_top-1], num_stack[num_top], op);
                num_top--;
            }
            op_top--; // 弹出 (
        }
        // 运算符
        else {
            while(op_top >=0 && priority(op_stack[op_top]) >= priority(c)){
                op = op_stack[op_top--];
                num_stack[num_top-1] = calc(num_stack[num_top-1], num_stack[num_top], op);
                num_top--;
            }
            op_stack[++op_top] = c;
        }
    }

    // 处理剩余符号
    while(op_top >=0){
        op = op_stack[op_top--];
        num_stack[num_top-1] = calc(num_stack[num_top-1], num_stack[num_top], op);
        num_top--;
    }

    // 结果在 num_stack[num_top]
    // 你可以在这里显示到 LCD
}

// 示例主函数
void main(void)
{
    // 测试输入：3*(4-2)+6/2
    input_key('3');
    input_key('*');
    input_key('(');
    input_key('4');
    input_key('-');
    input_key('2');
    input_key(')');
    input_key('+');
    input_key('6');
    input_key('/');
    input_key('2');
    input_key('=');

    while(1);
}