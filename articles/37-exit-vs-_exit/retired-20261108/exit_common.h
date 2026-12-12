#ifndef EXIT_COMMON_H
#define EXIT_COMMON_H
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

/* 借用 fd；处理短写和 EINTR，不关闭调用者的描述符。 */
static int write_all(int fd, const char *data, size_t size)
{
    while (size > 0) {
        ssize_t n = write(fd, data, size);
        if (n < 0) {
            if (errno == EINTR)
                continue;
            return -1;
        }
        if (n == 0) {
            errno = EIO;
            return -1;
        }
        data += (size_t)n;
        size -= (size_t)n;
    }
    return 0;
}

static int wait_code(pid_t pid)
{
    int status;
    pid_t result;
    do {
        result = waitpid(pid, &status, 0);
    } while (result == -1 && errno == EINTR);
    if (result == -1) {
        perror("waitpid");
        return EXIT_FAILURE;
    }
    if (!WIFEXITED(status)) {
        static const char msg[] = "child did not exit normally\n";
        if (write_all(STDERR_FILENO, msg, sizeof msg - 1) == -1)
            return EXIT_FAILURE;
        return EXIT_FAILURE;
    }
    return WEXITSTATUS(status);
}
#endif
