#include <signal.h>
#include <stdio.h>
#include <unistd.h>

static void handler(int signo)
{
    (void)signo;
    write(STDOUT_FILENO, "handler called\n", 15);
}

int main(void)
{
    struct sigaction sa;

    printf("pid = %d (SA_RESETHAND | SA_NODEFER)\n", (int)getpid());

    sa.sa_handler = handler;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = SA_RESETHAND | SA_NODEFER;   /* 复现不可靠语义 */

    if (sigaction(SIGINT, &sa, NULL) < 0) {
        perror("sigaction");
        return 1;
    }

    for (;;)
        pause();

    return 0;
}
