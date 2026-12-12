#define _POSIX_C_SOURCE 200809L
#include "fd_example.h"

enum mode { SHARED, POSITIONED, REOPENED };

/* 借用 fd；不关闭它。返回字节数、0（EOF）或 -1（错误）。 */
static ssize_t pread_retry(int fd, void *buffer, size_t count, off_t offset)
{
    ssize_t n;
    do {
        n = pread(fd, buffer, count, offset);
    } while (n == -1 && errno == EINTR);
    return n;
}

static int read_and_show(const char *label, int fd, int positioned)
{
    char buffer[2] = {0};
    ssize_t n;
    if (positioned)
        n = pread_retry(fd, buffer, sizeof buffer, 0);
    else
        n = read_retry(fd, buffer, sizeof buffer);
    if (n == -1) {
        perror(positioned ? "pread" : "read");
        return -1;
    }
    off_t position = lseek(fd, 0, SEEK_CUR);
    if (position == (off_t)-1) {
        perror("lseek");
        return -1;
    }
    if (printf("%s: fd=%d n=%zd data=\"%.*s\" offset=%jd\n",
               label, fd, n, (int)n, buffer, (intmax_t)position) < 0) {
        perror("printf");
        return -1;
    }
    return 0;
}

int main(int argc, char **argv)
{
    enum mode mode = SHARED;
    if (argc < 2 || argc > 3) {
        fputs("usage: fork_fd FILE [--pread|--reopen]\n", stderr);
        return EXIT_FAILURE;
    }
    if (argc == 3) {
        if (strcmp(argv[2], "--pread") == 0)
            mode = POSITIONED;
        else if (strcmp(argv[2], "--reopen") == 0)
            mode = REOPENED;
        else {
            fputs("unknown mode\n", stderr);
            return EXIT_FAILURE;
        }
    }
    if (setvbuf(stdout, NULL, _IONBF, 0) != 0) {
        fputs("setvbuf failed\n", stderr);
        return EXIT_FAILURE;
    }

    int fd = open(argv[1], O_RDONLY);
    if (fd == -1) {
        perror("open");
        return EXIT_FAILURE;
    }
    if (show_position("parent before fork", fd) == -1) {
        (void)close_owned(&fd);
        return EXIT_FAILURE;
    }
    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        (void)close_owned(&fd);
        return EXIT_FAILURE;
    }
    if (pid == 0) {
        if (mode == REOPENED) {
            if (close_owned(&fd) == -1)
                _exit(EXIT_FAILURE);
            fd = open(argv[1], O_RDONLY);
            if (fd == -1) {
                perror("open in child");
                _exit(EXIT_FAILURE);
            }
        }
        int rc = read_and_show("child", fd, mode == POSITIONED);
        if (close_owned(&fd) == -1)
            rc = -1;
        else if (printf("child: close succeeded\n") < 0) {
            perror("printf close");
            rc = -1;
        }
        _exit(rc == 0 ? EXIT_SUCCESS : EXIT_FAILURE);
    }

    int rc = wait_success(pid);
    if (rc == 0)
        rc = show_position("parent after wait", fd);
    if (rc == 0)
        rc = read_and_show("parent", fd, 0);
    if (close_owned(&fd) == -1)
        rc = -1;
    return rc == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
