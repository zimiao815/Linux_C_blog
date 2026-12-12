#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <signal.h>
#include <sys/wait.h>
#include <errno.h>

int main(void)
{
    /* 在 fork 之前显式把 SIGCHLD 设为忽略。 */
    if (signal(SIGCHLD, SIG_IGN) == SIG_ERR) {
        perror("signal");
        return 1;
    }

    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        return 1;
    }

    if (pid == 0) {
        _exit(0); /* 子进程立即退出 */
    }

    sleep(2); /* 让子进程退出 */

    int status;
    pid_t r = waitpid(pid, &status, WNOHANG);
    if (r == -1) {
        if (errno == ECHILD) {
            printf("waitpid 返回 -1，errno = ECHILD：子进程已被自动回收，没有变成僵尸\n");
        } else {
            printf("waitpid 返回 -1，errno = %d\n", errno);
        }
    } else if (r == 0) {
        printf("waitpid 返回 0：子进程还是僵尸，尚未被回收\n");
    } else {
        printf("waitpid 返回 %d：回收到了子进程\n", (int)r);
    }
    return 0;
}
