#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/wait.h>

/* cloexec_demo：演示 exec 时 fd 的三种继承情况。
 * 父进程打开同一个文件三次，分别用三种方式处理 close-on-exec：
 *   情况 1：默认（不设 FD_CLOEXEC）
 *   情况 2：open 之后用 fcntl(F_SETFD, FD_CLOEXEC) 设置
 *   情况 3：open 时用 O_CLOEXEC 一次性设置
 * 每次 fork 一个子进程，子进程把 fd 号作为参数 exec 成 check_fd，
 * 由 check_fd 用 F_GETFD 判断这个 fd 是否跨 exec 存活。 */

static void run_check(int fd, const char *label)
{
    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        exit(1);
    }

    if (pid == 0) {
        /* 子进程：把 fd 号转成字符串，作为参数传给 check_fd */
        char fdstr[32];
        snprintf(fdstr, sizeof(fdstr), "%d", fd);
        execl("./check_fd", "check_fd", fdstr, (char *)NULL);
        /* exec 失败才走到这里 */
        perror("execl ./check_fd");
        _exit(1);
    }

    int status;
    if (waitpid(pid, &status, 0) == -1) {
        perror("waitpid");
        exit(1);
    }
    if (WIFEXITED(status) && WEXITSTATUS(status) == 0) {
        printf("[%s] ok\n", label);
    } else {
        printf("[%s] child failed, status = %d\n", label, status);
    }
}

int main(void)
{
    /* 情况 1：默认，不设 close-on-exec */
    int fd1 = open("/tmp/cloexec_demo.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd1 == -1) { perror("open fd1"); return 1; }

    /* 情况 2：open 后单独 fcntl 设置 */
    int fd2 = open("/tmp/cloexec_demo.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd2 == -1) { perror("open fd2"); return 1; }
    if (fcntl(fd2, F_SETFD, FD_CLOEXEC) == -1) { perror("fcntl fd2"); return 1; }

    /* 情况 3：open 时用 O_CLOEXEC 一次到位 */
    int fd3 = open("/tmp/cloexec_demo.txt", O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644);
    if (fd3 == -1) { perror("open fd3"); return 1; }

    printf("fd1 = %d (default), fd2 = %d (fcntl FD_CLOEXEC), fd3 = %d (O_CLOEXEC)\n",
           fd1, fd2, fd3);

    run_check(fd1, "default");
    run_check(fd2, "fcntl FD_CLOEXEC");
    run_check(fd3, "O_CLOEXEC");

    /* 收尾 */
    close(fd1);
    close(fd2);
    close(fd3);
    unlink("/tmp/cloexec_demo.txt");
    return 0;
}
