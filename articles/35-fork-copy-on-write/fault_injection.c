/* 测试替身只验证应用分支，不代表真实资源耗尽。 */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

static unsigned int frees;
static unsigned int waits;

static int fault_is(const char *name)
{
    const char *fault = getenv("COW_DEMO_FAULT");
    return fault != NULL && strcmp(fault, name) == 0;
}

static void *test_malloc(size_t size)
{
    if (fault_is("malloc_enomem")) {
        errno = ENOMEM;
        return NULL;
    }
    return malloc(size);
}

static void test_free(void *pointer)
{
    if (pointer != NULL)
        ++frees;
    free(pointer);
}

static pid_t test_fork(void)
{
    if (fault_is("fork_eagain")) {
        errno = EAGAIN;
        return -1;
    }
    return fork();
}

static pid_t test_waitpid(pid_t pid, int *status, int options)
{
    ++waits;
    if (fault_is("wait_eintr") && waits == 1) {
        errno = EINTR;
        return -1;
    }
    if (fault_is("wait_echild")) {
        errno = ECHILD;
        return -1;
    }
    return waitpid(pid, status, options);
}

#define malloc test_malloc
#define free test_free
#define fork test_fork
#define waitpid test_waitpid
#define main article_main
#include "heap_ownership.c"
#undef malloc
#undef free
#undef fork
#undef waitpid
#undef main

int main(void)
{
    if (fault_is("wait_echild")) {
        /* 不创建真实子进程，避免故障替身留下无人回收的子进程。 */
        int result = wait_success((pid_t)123);
        return result == -1 && waits == 1 ? EXIT_SUCCESS : EXIT_FAILURE;
    }
    int result = article_main();
    int correct = 0;
    if (fault_is("malloc_enomem"))
        correct = result != 0 && frees == 0 && waits == 0;
    else if (fault_is("fork_eagain"))
        correct = result != 0 && frees == 1 && waits == 0;
    else if (fault_is("wait_eintr"))
        correct = result == 0 && frees == 1 && waits == 2;
    if (!correct)
        return EXIT_FAILURE;
    return puts("injected fault: handling verified") < 0
               ? EXIT_FAILURE : EXIT_SUCCESS;
}
