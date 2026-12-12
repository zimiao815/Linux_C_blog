/* 被 exec 的程序：往标准输出写一行，用来观察 fd 1 指向哪里 */
#include <stdio.h>

int main(void)
{
    printf("hello from exec'd program\n");
    return 0;
}
