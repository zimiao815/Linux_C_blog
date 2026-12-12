#include <signal.h>
#include <stdio.h>
#include <unistd.h>

/* 对照实验：不登记任何处理器，SIGINT 保持默认动作（终止进程）。 */
int main(void)
{
    printf("pid = %d, no handler registered\n", (int)getpid());

    for (;;)
        pause();

    return 0;
}
