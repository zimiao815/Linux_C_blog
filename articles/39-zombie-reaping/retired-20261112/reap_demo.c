#include <errno.h>
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

static void report(pid_t pid, int status)
{
    if (WIFEXITED(status))
        printf("  reaped %d: exit code %d\n", (int)pid, WEXITSTATUS(status));
    else if (WIFSIGNALED(status))
        printf("  reaped %d: killed by signal %d\n", (int)pid, WTERMSIG(status));
}

/* 回收所有已经结束的子进程，不阻塞。返回本次回收的个数，出错返回 -1。 */
static int reap_finished_children(void)
{
    int reaped = 0;
    for (;;) {
        int status;
        pid_t pid = waitpid(-1, &status, WNOHANG);
        if (pid > 0) {                  /* 回收了一个，继续看还有没有 */
            report(pid, status);
            reaped++;
        } else if (pid == 0) {          /* 还有子进程，但都没结束 */
            return reaped;
        } else if (errno == ECHILD) {   /* 已经没有子进程了 */
            return reaped;
        } else {
            perror("waitpid");
            return -1;
        }
    }
}

/* 阻塞等待，直到所有子进程都被回收。成功返回 0，出错返回 -1。 */
static int wait_all_children(void)
{
    for (;;) {
        int status;
        pid_t pid = waitpid(-1, &status, 0);
        if (pid > 0)
            report(pid, status);
        else if (errno == ECHILD)       /* 全部回收完毕 */
            return 0;
        else if (errno != EINTR) {
            perror("waitpid");
            return -1;
        }
    }
}

int main(void)
{
    for (int i = 1; i <= 3; i++) {
        pid_t pid = fork();
        if (pid == -1) {
            perror("fork");
            return 1;                   /* 已创建的子进程由系统进程接管回收 */
        }
        if (pid == 0) {
            sleep((unsigned)(2 * i - 1)); /* 三个子进程分别运行 1、3、5 秒 */
            _exit(10 + i);
        }
        printf("started %d (runs %d s)\n", (int)pid, 2 * i - 1);
    }

    /* 父进程有自己的活要干：每 2 秒处理一轮，在第 0、2、4 秒各顺手回收一次 */
    for (int round = 0; round < 3; round++) {
        if (round > 0)
            sleep(2);                   /* 用 sleep 代表父进程在干自己的活 */
        printf("t=%ds\n", 2 * round);
        int n = reap_finished_children();
        if (n == -1)
            return 1;
        if (n == 0)
            printf("  nothing finished yet\n");
        fflush(stdout);
    }

    printf("work done, waiting for the rest\n");
    return wait_all_children() == -1 ? 1 : 0;
}
