#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>

/* 演示：不带 e 的 exec 接口会继承当前进程的环境变量（environ）。 */
int main(void)
{
    /* 父进程设置一个环境变量 */
    if (setenv("GREETING", "inherited-from-parent", 1) != 0) {
        perror("setenv");
        return 1;
    }

    pid_t pid = fork();
    if (pid == 0) {
        /* execl 不带 e，环境来自当前进程的 environ，能看到 GREETING */
        execl("./echo_args", "./echo_args", "inherit", (char *)NULL);
        perror("execl");
        _exit(1);
    }
    waitpid(pid, NULL, 0);

    return 0;
}
