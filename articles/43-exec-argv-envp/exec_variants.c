#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>

/* 演示：用不同的 exec 接口把参数传给 echo_args，
   以及 argv[0] 可以自定义、环境变量可以继承或指定。 */
int main(void)
{
    /* 情况 1：execl，argv[0] 用自定义名字 "hello" */
    pid_t pid = fork();
    if (pid == 0) {
        execl("./echo_args", "hello", "world", "42", (char *)NULL);
        perror("execl");
        _exit(1);
    }
    waitpid(pid, NULL, 0);

    /* 情况 2：execv，用数组传参，argv[0] 用真实路径 */
    pid = fork();
    if (pid == 0) {
        char *argv[] = { "./echo_args", "a", "b", "c", NULL };
        execv("./echo_args", argv);
        perror("execv");
        _exit(1);
    }
    waitpid(pid, NULL, 0);

    /* 情况 3：execle，显式指定环境变量 GREETING */
    pid = fork();
    if (pid == 0) {
        char *envp[] = { "GREETING=hello-from-env", NULL };
        execle("./echo_args", "./echo_args", "x", (char *)NULL, envp);
        perror("execle");
        _exit(1);
    }
    waitpid(pid, NULL, 0);

    /* 情况 4：execlp，用 PATH 搜索，不写路径 */
    pid = fork();
    if (pid == 0) {
        execlp("echo", "echo", "via", "PATH", (char *)NULL);
        perror("execlp");
        _exit(1);
    }
    waitpid(pid, NULL, 0);

    return 0;
}
