/* 对照实验：SIGCHLD 设为 SIG_IGN 后，退出的子进程不留僵尸，waitpid 也拿不到状态。 */
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void)
{
    if (signal(SIGCHLD, SIG_IGN) == SIG_ERR) {
        perror("signal");
        return 1;
    }
    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        return 1;
    }
    if (pid == 0)
        _exit(7);
    printf("child %d exited\n", (int)pid);
    fflush(stdout);
    sleep(3);                           /* 这 3 秒里用 ps 观察 */
    int status;
    pid_t r = waitpid(pid, &status, 0);
    printf("waitpid returned %d, errno=%s\n", (int)r, r == -1 ? strerror(errno) : "-");
    return 0;
}
