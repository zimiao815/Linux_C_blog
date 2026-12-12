#include <errno.h>
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

/* 回收所有已经结束的子进程，不阻塞。返回回收的个数，出错返回 -1。 */
static int reap_finished_children(void)
{
    int n = 0, status;
    pid_t pid;
    while ((pid = waitpid(-1, &status, WNOHANG)) > 0) {
        if (WIFEXITED(status))
            printf("  reaped %d: exit code %d\n", (int)pid, WEXITSTATUS(status));
        n++;
    }
    /* 循环结束时：pid 为 0 表示还有子进程在运行；-1 且 ECHILD 表示已经没有子进程 */
    if (pid == -1 && errno != ECHILD) {
        perror("waitpid");
        return -1;
    }
    return n;
}

int main(void)
{
    for (int i = 1; i <= 3; i++) {
        pid_t pid = fork();
        if (pid == -1) {
            perror("fork");
            return 1;
        }
        if (pid == 0) {
            sleep((unsigned)(2 * i - 1));   /* 三个子进程分别运行 1、3、5 秒 */
            _exit(10 + i);                  /* 退出码分别是 11、12、13 */
        }
    }

    /* 父进程每 2 秒干完一轮自己的活（用 sleep 代表），顺手回收一次 */
    for (int t = 0; t <= 4; t += 2) {
        if (t > 0)
            sleep(2);
        printf("t=%ds\n", t);
        if (reap_finished_children() == -1)
            return 1;
    }

    /* 活干完了，阻塞等待剩下的子进程，直到 ECHILD */
    printf("work done, waiting for the rest\n");
    int status;
    pid_t pid;
    while ((pid = waitpid(-1, &status, 0)) > 0 || errno == EINTR) {
        if (pid > 0 && WIFEXITED(status))
            printf("  reaped %d: exit code %d\n", (int)pid, WEXITSTATUS(status));
    }
    return errno == ECHILD ? 0 : 1;
}
