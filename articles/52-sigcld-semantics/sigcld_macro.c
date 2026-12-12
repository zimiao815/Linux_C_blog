#include <stdio.h>
#include <signal.h>

int main(void)
{
#ifdef SIGCHLD
    printf("SIGCHLD 已定义，编号 = %d\n", SIGCHLD);
#else
    printf("SIGCHLD 未定义\n");
#endif

#ifdef SIGCLD
    printf("SIGCLD 已定义，编号 = %d\n", SIGCLD);
#else
    printf("SIGCLD 未定义（本系统不提供这个 System V 历史宏）\n");
#endif
    return 0;
}
