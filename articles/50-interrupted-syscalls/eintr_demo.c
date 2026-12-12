#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <errno.h>

static void on_alarm(int signo)
{
    (void)signo;
    const char msg[] = "[handler] 收到 SIGALRM\n";
    write(STDOUT_FILENO, msg, sizeof(msg) - 1);
}

int main(void)
{
    struct sigaction sa;
    sa.sa_handler = on_alarm;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = 0; /* 不设 SA_RESTART，允许被打断 */
    if (sigaction(SIGALRM, &sa, NULL) == -1) {
        perror("sigaction");
        exit(1);
    }

    int fds[2];
    if (pipe(fds) == -1) {
        perror("pipe");
        exit(1);
    }

    alarm(1); /* 1 秒后发 SIGALRM */

    char buf[16];
    ssize_t n = read(fds[0], buf, sizeof(buf));
    if (n == -1) {
        if (errno == EINTR) {
            printf("[main] read 被信号打断，返回 -1，errno == EINTR\n");
        } else {
            printf("[main] read 失败，errno = %d\n", errno);
        }
    } else {
        printf("[main] read 返回 %zd 字节（未被 EINTR 打断）\n", n);
    }

    close(fds[0]);
    close(fds[1]);
    return 0;
}
