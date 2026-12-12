#define _DEFAULT_SOURCE
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static void on_alarm(int sig) { (void)sig; }

static pid_t spawn_exit(int code)
{
    pid_t pid = fork();
    if (pid == 0) _exit(code);
    return pid;
}

static void show(const char *tag, int status)
{
    printf("%-22s raw=0x%04x", tag, (unsigned)status);
    if (WIFEXITED(status)) printf(" exited code=%d", WEXITSTATUS(status));
    if (WIFSIGNALED(status)) printf(" signaled sig=%d core=%d", WTERMSIG(status), WCOREDUMP(status) ? 1 : 0);
    printf("\n");
}

int main(void)
{
    int st; pid_t p;

    p = spawn_exit(3);  waitpid(p, &st, 0); show("_exit(3)", st);
    p = spawn_exit(0);  waitpid(p, &st, 0); show("_exit(0)", st);
    p = spawn_exit(256); waitpid(p, &st, 0); show("_exit(256)", st);
    p = spawn_exit(257); waitpid(p, &st, 0); show("_exit(257)", st);
    p = spawn_exit(-1); waitpid(p, &st, 0); show("_exit(-1)", st);

    p = fork(); if (p == 0) { raise(SIGTERM); _exit(0); }
    waitpid(p, &st, 0); show("raise(SIGTERM)", st);

    p = fork(); if (p == 0) { raise(SIGKILL); _exit(0); }
    waitpid(p, &st, 0); show("raise(SIGKILL)", st);

    p = fork(); if (p == 0) { abort(); }
    waitpid(p, &st, 0); show("abort()", st);

    /* ECHILD: wait twice for same pid */
    p = spawn_exit(1);
    pid_t r1 = waitpid(p, &st, 0);
    errno = 0; pid_t r2 = waitpid(p, &st, 0);
    printf("first waitpid==pid: %d; second: ret=%d errno=%s\n", r1 == p, (int)r2, strerror(errno));

    /* pid specific: two children, wait for the second one */
    pid_t a = fork(); if (a == 0) { sleep(1); _exit(10); }
    pid_t b = spawn_exit(20);
    pid_t r = waitpid(b, &st, 0);
    printf("waited b: ret==b %d code=%d (a still running)\n", r == b, WEXITSTATUS(st));
    r = waitpid(a, &st, 0);
    printf("waited a: ret==a %d code=%d\n", r == a, WEXITSTATUS(st));

    /* EINTR without SA_RESTART */
    struct sigaction sa; memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_alarm; sigemptyset(&sa.sa_mask); sa.sa_flags = 0;
    sigaction(SIGALRM, &sa, NULL);
    p = fork(); if (p == 0) { sleep(2); _exit(7); }
    alarm(1);
    errno = 0; r = waitpid(p, &st, 0);
    printf("interrupted: ret=%d errno=%s\n", (int)r, strerror(errno));
    r = waitpid(p, &st, 0);
    printf("retry: ret==pid %d code=%d\n", r == p, WEXITSTATUS(st));

    /* SA_RESTART */
    sa.sa_flags = SA_RESTART; sigaction(SIGALRM, &sa, NULL);
    p = fork(); if (p == 0) { sleep(2); _exit(8); }
    alarm(1);
    r = waitpid(p, &st, 0);
    printf("SA_RESTART: ret==pid %d code=%d\n", r == p, WEXITSTATUS(st));
    /* SIGCHLD 设为 SIG_IGN：waitpid 等到子进程结束后以 ECHILD 失败 */
    signal(SIGCHLD, SIG_IGN);
    p = fork(); if (p == 0) { sleep(1); _exit(5); }
    r = waitpid(p, &st, 0);
    printf("SIG_IGN: ret=%d errno=%s\n", (int)r, strerror(errno));
    return 0;
}
