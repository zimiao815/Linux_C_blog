/* 测试专用 API 替身，不以资源耗尽或真实信号时序制造故障。 */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

static unsigned int reads, preads, waits;
static int fault_is(const char *name)
{
    const char *fault = getenv("FD_DEMO_FAULT");
    return fault != NULL && strcmp(fault, name) == 0;
}
static pid_t test_fork(void)
{
    if (fault_is("fork_eagain")) {
        errno = EAGAIN;
        return -1;
    }
    return fork();
}
static ssize_t test_read(int fd, void *buffer, size_t count)
{
    ++reads;
    if (fault_is("read_eintr") && reads == 1) {
        errno = EINTR;
        return -1;
    }
    if (fault_is("read_eio")) {
        errno = EIO;
        return -1;
    }
    if (fault_is("short_read") && count > 1)
        count = 1;
    return read(fd, buffer, count);
}
static ssize_t test_pread(int fd, void *buffer, size_t count, off_t offset)
{
    ++preads;
    if (fault_is("pread_eintr") && preads == 1) {
        errno = EINTR;
        return -1;
    }
    return pread(fd, buffer, count, offset);
}
static pid_t test_waitpid(pid_t child, int *status, int options)
{
    ++waits;
    if (fault_is("wait_eintr") && waits == 1) {
        errno = EINTR;
        return -1;
    }
    return waitpid(child, status, options);
}
#define fork test_fork
#define read test_read
#define pread test_pread
#define waitpid test_waitpid
#define main article_main
#include "fork_fd.c"
#undef fork
#undef read
#undef pread
#undef waitpid
#undef main

int main(int argc, char **argv)
{
    return article_main(argc, argv);
}
