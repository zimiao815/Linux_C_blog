#define _POSIX_C_SOURCE 200809L
#include "example_common.h"

int main(void)
{
    if (prepare_output() == -1)
        return EXIT_FAILURE;

    int *value = malloc(sizeof *value);
    if (value == NULL) {
        perror("malloc");
        return EXIT_FAILURE;
    }
    *value = 10;
    if (show_value("before", value) == -1) {
        free(value);
        return EXIT_FAILURE;
    }

    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        free(value);
        return EXIT_FAILURE;
    }
    if (pid == 0) {
        *value = 99;
        int rc = show_value("child", value);
        free(value);  /* 释放子进程自己的那份分配。 */
        _exit(rc == 0 ? EXIT_SUCCESS : EXIT_FAILURE);
    }

    int waited = wait_success(pid);
    if (waited == -1) {
        free(value);
        return EXIT_FAILURE;
    }
    int shown = show_value("parent after child free", value);
    int unchanged = (*value == 10);
    free(value);      /* 父进程仍需释放自己的那份。 */
    return shown == 0 && unchanged ? EXIT_SUCCESS : EXIT_FAILURE;
}
