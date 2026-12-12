#define _POSIX_C_SOURCE 200809L
#include <string.h>
#include "exit_common.h"

static char output_buffer[4096];

static void goodbye(void)
{
    static const char msg[] = "atexit callback\n";
    if (write_all(STDERR_FILENO, msg, sizeof msg - 1) == -1)
        _exit(EXIT_FAILURE);
}

int main(int argc, char **argv)
{
    if (argc != 2 || (strcmp(argv[1], "exit") != 0 &&
        strcmp(argv[1], "_exit") != 0 && strcmp(argv[1], "flush") != 0 &&
        strcmp(argv[1], "return") != 0)) {
        static const char usage[] = "usage: exit_paths exit|_exit|flush|return\n";
        if (write_all(STDERR_FILENO, usage, sizeof usage - 1) == -1)
            return EXIT_FAILURE;
        return EXIT_FAILURE;
    }
    if (setvbuf(stdout, output_buffer, _IOFBF, sizeof output_buffer) != 0) {
        static const char msg[] = "setvbuf failed\n";
        if (write_all(STDERR_FILENO, msg, sizeof msg - 1) == -1)
            return EXIT_FAILURE;
        return EXIT_FAILURE;
    }
    if (atexit(goodbye) != 0) {
        static const char msg[] = "atexit failed\n";
        if (write_all(STDERR_FILENO, msg, sizeof msg - 1) == -1)
            return EXIT_FAILURE;
        return EXIT_FAILURE;
    }
    /* fork 前没有待输出内容，父进程不使用 stdout。 */
    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        _exit(EXIT_FAILURE);
    }
    if (pid == 0) {
        if (fputs("child output\n", stdout) == EOF)
            _exit(EXIT_FAILURE);
        if (strcmp(argv[1], "exit") == 0)
            exit(EXIT_SUCCESS);
        if (strcmp(argv[1], "return") == 0)
            return EXIT_SUCCESS;  /* 从 main 返回，触发正常终止处理。 */
        if (strcmp(argv[1], "flush") == 0) {
            if (fflush(stdout) == EOF)
                _exit(EXIT_FAILURE);
        }
        _exit(EXIT_SUCCESS);
    }
    /* 避免父进程也执行回调，实验只观察子进程。 */
    _exit(wait_code(pid));
}
