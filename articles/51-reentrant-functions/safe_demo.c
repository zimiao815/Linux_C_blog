/* 实验 B（对照）：handler 和主循环都只用 write（异步信号安全）。
 *
 * write 是 POSIX 规定的异步信号安全函数。同样的高频 SIGALRM。
 *
 * 预期：程序稳定运行，不崩溃、不死锁（由外部信号结束）。
 */
#include <signal.h>
#include <string.h>
#include <sys/time.h>
#include <unistd.h>

static void on_alarm(int signo)
{
    (void)signo;
    const char msg[] = "[handler] 收到信号\n";
    write(STDOUT_FILENO, msg, sizeof(msg) - 1);
}

int main(void)
{
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = on_alarm;
    if (sigaction(SIGALRM, &sa, NULL) == -1) {
        const char *m = "sigaction 失败\n";
        write(STDERR_FILENO, m, strlen(m));
        return 1;
    }

    struct itimerval it;
    it.it_interval.tv_sec = 0;
    it.it_interval.tv_usec = 10;
    it.it_value = it.it_interval;
    if (setitimer(ITIMER_REAL, &it, NULL) == -1) {
        const char *m = "setitimer 失败\n";
        write(STDERR_FILENO, m, strlen(m));
        return 1;
    }

    const char msg[] = "主循环继续运行\n";
    for (;;) {
        write(STDOUT_FILENO, msg, sizeof(msg) - 1);
    }
    return 0;
}
