#ifndef EXAMPLE_COMMON_H
#define EXAMPLE_COMMON_H
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

static int prepare_output(void)
{
    if (setvbuf(stdout, NULL, _IONBF, 0) != 0) {
        fputs("setvbuf failed\n", stderr);
        return -1;
    }
    return 0;
}

static int show_value(const char *label, const int *value)
{
    if (printf("%s: address=%p value=%d\n",
               label, (void *)value, *value) < 0) {
        perror("printf");
        return -1;
    }
    return 0;
}

/* 单线程、默认回收方式，没有其他代码抢先等待同一子进程。 */
static int wait_success(pid_t child)
{
    int status;
    pid_t result;
    do {
        result = waitpid(child, &status, 0);
    } while (result == -1 && errno == EINTR);
    if (result == -1) {
        perror("waitpid");
        return -1;
    }
    if (!WIFEXITED(status) || WEXITSTATUS(status) != 0) {
        fputs("child did not exit successfully\n", stderr);
        return -1;
    }
    return 0;
}
#endif
