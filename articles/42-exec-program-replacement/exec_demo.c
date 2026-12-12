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
        /* 子进程：先打印自己的 PID，然后 exec 替换成 /bin/echo */
        printf("child: before exec, pid = %d\n", (int)getpid());
        fflush(stdout);

        execl("/bin/echo", "echo", "replaced", (char *)NULL);

        /* exec 成功就不会走到这里；只有失败才返回 -1 */
        perror("execl /bin/echo");
        _exit(1);
    }

    /* 父进程：等待回收子进程，打印其结束状态 */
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
