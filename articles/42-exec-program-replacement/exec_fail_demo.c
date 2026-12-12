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
        /* 失败路径：exec 一个不存在的程序 */
        printf("child: before exec, pid = %d\n", (int)getpid());
        fflush(stdout);

        execl("/nonexistent/program", "program", (char *)NULL);

        /* exec 失败才走到这里，返回 -1，errno 是 ENOENT */
        printf("child: exec failed, still pid = %d\n", (int)getpid());
        fflush(stdout);
        perror("execl /nonexistent/program");
        _exit(7);
    }

    int status;
    if (waitpid(pid, &status, 0) == -1) {
        perror("waitpid");
        return 1;
    }
    if (WIFEXITED(status)) {
        printf("parent: child exited with %d\n", WEXITSTATUS(status));
    }

    return 0;
}
