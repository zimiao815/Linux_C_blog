/* 实验 A：handler 里调用 printf（非异步信号安全），高频信号制造竞态。
 *
 * 主程序死循环调用 printf；SIGALRM handler 里也调用 printf。
 * 用 setitimer 以很短的周期（10 微秒）反复发 SIGALRM，
 * 让信号频繁打断正在执行的 printf，触发重入。
 *
 * 预期：程序可能崩溃（段错误/中止）或死锁。竞态是概率性的，
 * 不保证每次都复现——这正是异步信号不安全问题的本质。
 */
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/time.h>
#include <unistd.h>

static void on_alarm(int signo)
{
    (void)signo;
    /* printf 不在异步信号安全清单里：它内部维护 stdio 的全局缓冲区与锁。 */
    printf("[handler] 收到信号 %d\n", signo);
}

int main(void)
{
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = on_alarm;
    if (sigaction(SIGALRM, &sa, NULL) == -1) {
        perror("sigaction");
        return 1;
    }

    struct itimerval it;
    it.it_interval.tv_sec = 0;
    it.it_interval.tv_usec = 10; /* 每 10 微秒发一次 SIGALRM */
    it.it_value = it.it_interval;
    if (setitimer(ITIMER_REAL, &it, NULL) == -1) {
        perror("setitimer");
        return 1;
    }

    for (unsigned long i = 0; ; i++) {
        printf("主循环 %lu\n", i);
    }
    return 0;
}
