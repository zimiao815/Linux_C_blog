#ifndef FD_EXAMPLE_H
#define FD_EXAMPLE_H
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

/* 本例失败后即结束进程，不重复 close 可能已被释放的编号。 */
static int close_owned(int *fd)
{
    int owned = *fd;
    *fd = -1;
    if (owned >= 0 && close(owned) == -1) {
        perror("close");
        return -1;
    }
    return 0;
}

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

static ssize_t read_retry(int fd, void *buffer, size_t count)
{
    ssize_t n;
    do {
        n = read(fd, buffer, count);
    } while (n == -1 && errno == EINTR);
    return n;
}

static int show_position(const char *label, int fd)
{
    off_t position = lseek(fd, 0, SEEK_CUR);
    if (position == (off_t)-1) {
        perror("lseek");
        return -1;
    }
    if (printf("%s: fd=%d offset=%jd\n",
               label, fd, (intmax_t)position) < 0) {
        perror("printf");
        return -1;
    }
    return 0;
}
#endif
