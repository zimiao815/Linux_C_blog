#define _POSIX_C_SOURCE 200809L
#include "exit_common.h"
extern char **environ;

static void parent_cleanup(void)
{
    static const char msg[] = "parent cleanup\n";
    if (write_all(STDERR_FILENO, msg, sizeof msg - 1) == -1)
        _exit(EXIT_FAILURE);
}

static _Noreturn void run_child(char *const child_argv[], char *const envp[])
{
    execve(child_argv[0], child_argv, envp);
    /* 只有 execve 失败才到这里；不用 stdio 或继承的退出回调。 */
    static const char msg[] = "execve failed\n";
    if (write_all(STDERR_FILENO, msg, sizeof msg - 1) == -1)
        _exit(127);  /* 连诊断也写不出，仍以失败状态结束。 */
    _exit(127);
}

int main(int argc, char **argv)
{
    if (argc < 2) {
        static const char usage[] = "usage: exec_child /path/to/program [args...]\n";
        if (write_all(STDERR_FILENO, usage, sizeof usage - 1) == -1)
            return EXIT_FAILURE;
        return EXIT_FAILURE;
    }
    if (atexit(parent_cleanup) != 0)
        return EXIT_FAILURE;
    if (fflush(NULL) == EOF) {
        perror("fflush");
        return EXIT_FAILURE;
    }
    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        return EXIT_FAILURE;
    }
    if (pid == 0)
        run_child(&argv[1], environ);
    return wait_code(pid);
}
