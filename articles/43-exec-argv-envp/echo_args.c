#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

/* 一个简单的参数回显程序：打印 argv[0] 和全部参数，
   以及指定名字的环境变量。用来观察 exec 传进来的参数。 */
int main(int argc, char *argv[])
{
    printf("argc = %d\n", argc);
    for (int i = 0; i < argc; i++) {
        printf("argv[%d] = %s\n", i, argv[i]);
    }

    const char *v = getenv("GREETING");
    if (v != NULL)
        printf("GREETING = %s\n", v);
    else
        printf("GREETING = (not set)\n");

    return 0;
}
