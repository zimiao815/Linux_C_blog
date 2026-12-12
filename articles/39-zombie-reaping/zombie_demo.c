#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void)
{
    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        return 1;
    }
    if (pid == 0)
        _exit(7);                       /* 子进程立刻退出 */

    printf("child %d exited, parent has not waited yet\n", (int)pid);
    fflush(stdout);
    sleep(10);                          /* 这 10 秒里，子进程是僵尸 */

    int status;
    if (waitpid(pid, &status, 0) == -1) {
        perror("waitpid");
        return 1;
    }
    if (WIFEXITED(status))
        printf("reaped child %d, exit code %d\n", (int)pid, WEXITSTATUS(status));
    fflush(stdout);
    sleep(10);                          /* 回收之后再观察 10 秒 */
    return 0;
}
