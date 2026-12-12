#define _POSIX_C_SOURCE 200809L
#include "example_common.h"

int main(void)
{
    if (prepare_output() == -1)
        return EXIT_FAILURE;

    int number = 10;
    if (show_value("before", &number) == -1)
        return EXIT_FAILURE;

    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        return EXIT_FAILURE;
    }
    if (pid == 0) {
        number = 99;
        int rc = show_value("child", &number);
        _exit(rc == 0 ? EXIT_SUCCESS : EXIT_FAILURE);
    }

    /* 等待子进程完成修改、输出并退出，再看父进程的值。 */
    if (wait_success(pid) == -1)
        return EXIT_FAILURE;
    if (show_value("parent after wait", &number) == -1)
        return EXIT_FAILURE;
    return number == 10 ? EXIT_SUCCESS : EXIT_FAILURE;
}
