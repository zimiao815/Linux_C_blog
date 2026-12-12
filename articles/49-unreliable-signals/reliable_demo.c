#include <signal.h>
#include <stdio.h>
#include <unistd.h>

/* 实验 B（对照）：默认 sigaction（不加 SA_RESETHAND/SA_NODEFER），
   handler 保持安装，每次信号都执行 handler，进程不被终止。 */

static void handler(int signo)
{
    (void)signo;
    write(STDOUT_FILENO, "handler called\n", 15);
}

int main(void)
{
    struct sigaction sa;

    printf("pid = %d (default sigaction)\n", (int)getpid());

    sa.sa_handler = handler;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = 0;                            /* 可靠语义 */

    if (sigaction(SIGINT, &sa, NULL) < 0) {
        perror("sigaction");
        return 1;
    }

    for (;;)
        pause();

    return 0;
}
