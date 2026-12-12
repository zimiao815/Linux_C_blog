/* 主程序：演示 fork 后 dup2 重定向子进程标准输出 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/wait.h>

static void run_child(int redirect)
{
    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        exit(1);
    }

    if (pid == 0) {
        /* 子进程 */
        if (redirect) {
            int fd = open("/tmp/child_out.txt",
                          O_WRONLY | O_CREAT | O_TRUNC, 0644);
            if (fd == -1) {
                perror("open /tmp/child_out.txt");
                _exit(1);
            }
            if (dup2(fd, STDOUT_FILENO) == -1) {
                perror("dup2");
                _exit(1);
            }
            close(fd); /* fd 1 已经指向文件，多余的 fd 可以关掉 */
        }

        execl("./say_hello", "say_hello", (char *)NULL);
        perror("execl ./say_hello");
        _exit(127);
    }

    int status;
    if (waitpid(pid, &status, 0) == -1) {
        perror("waitpid");
        exit(1);
    }
}

int main(void)
{
    printf("[no redirect] running say_hello:\n");
    run_child(0);

    printf("\n[redirect] running say_hello, stdout -> /tmp/child_out.txt:\n");
    run_child(1);

    printf("\n[redirect] content of /tmp/child_out.txt:\n");
    FILE *f = fopen("/tmp/child_out.txt", "r");
    if (f == NULL) {
        perror("fopen /tmp/child_out.txt");
        return 1;
    }
    char buf[256];
    while (fgets(buf, sizeof(buf), f) != NULL)
        fputs(buf, stdout);
    fclose(f);

    unlink("/tmp/child_out.txt");
    return 0;
}
