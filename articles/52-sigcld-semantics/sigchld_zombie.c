/* 实验 C（对照）：不忽略 SIGCHLD，验证子进程退出后变成僵尸。
 *
 * 与实验 B 唯一区别：不设置 SIGCHLD 处置（保持默认）。
 * 预期：子进程退出后，父进程 waitpid(WNOHANG) 返回子进程 pid（它是僵尸），
 * 或返回 0 表示还没退出。为了确保子进程已退出，父进程先 sleep 2 秒，
 * 再用 waitpid(WNOHANG) 回收，此时应返回子进程 pid。
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>

int main(void)
{
    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        return 1;
    }

    if (pid == 0) {
        _exit(0); /* 子进程立即退出 */
    }

    /* 父进程：等 2 秒，子进程应已退出、变成僵尸。 */
    sleep(2);

    int status;
    pid_t r = waitpid(pid, &status, WNOHANG);
    if (r == -1) {
        perror("waitpid");
    } else if (r == 0) {
        printf("waitpid 返回 0：子进程还没退出\n");
    } else {
        printf("waitpid 返回 %d：回收到了子进程（它曾是僵尸，需要 wait 才能回收）\n", (int)r);
    }
    return 0;
}
