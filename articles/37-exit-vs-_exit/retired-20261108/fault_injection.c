/* 测试专用替身：通过编译期宏替换 API；不用于正文工程示例。 */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

pid_t test_fork(void)
{
    if (getenv("TEST_FORK_FAIL")) {
        errno = EAGAIN;
        return -1;
    }
    return fork();
}

pid_t test_waitpid(pid_t pid, int *status, int options)
{
    static int interrupted;
    if (getenv("TEST_WAIT_EINTR") && !interrupted++) {
        errno = EINTR;
        return -1;
    }
    return waitpid(pid, status, options);
}

ssize_t test_write(int fd, const void *data, size_t size)
{
    static int interrupted;
    const char *mode = getenv("TEST_WRITE");
    if (mode && strcmp(mode, "eintr") == 0 && !interrupted++) {
        errno = EINTR;
        return -1;
    }
    if (mode && strcmp(mode, "short") == 0 && size > 2)
        size = 2;
    if (mode && strcmp(mode, "error") == 0) {
        errno = EIO;
        return -1;
    }
    return write(fd, data, size);
}
