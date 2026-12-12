#include <signal.h>
#include <stdio.h>
#include <unistd.h>

static void handler(int signo)
{
    (void)signo;
    write(STDOUT_FILENO, "caught SIGINT\n", 15);
}

int main(void)
{
    printf("pid = %d\n", (int)getpid());

    signal(SIGINT, handler);   /* 登记处理函数 */

    for (;;)
        pause();               /* 挂起，等信号来 */

    return 0;
}
