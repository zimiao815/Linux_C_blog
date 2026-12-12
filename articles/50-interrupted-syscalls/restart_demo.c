/* 实验 C（对照）：登记 handler 时设 SA_RESTART，read 被打断后自动重启。
 *
 * 与实验 A 唯一区别：sa_flags 加了 SA_RESTART。
 * 预期：SIGALRM 打断 read 后，read 不返回 EINTR，而是继续阻塞等待数据，
 * 直到进程被外部信号终止（本程序不会自行退出，由运行脚本用 SIGKILL 结束）。
 */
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
    sa.sa_flags = SA_RESTART; /* 关键差异：自动重启被中断的系统调用 */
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
    /* 如果 read 被自动重启，程序会一直阻塞在这里，走不到下面这行；
     * 由运行脚本在外部结束进程。 */
    if (n == -1 && errno == EINTR) {
        printf("[main] read 返回 EINTR（SA_RESTART 未生效）\n");
    } else {
        printf("[main] read 返回 %zd 字节\n", n);
    }

    close(fds[0]);
    close(fds[1]);
    return 0;
}
