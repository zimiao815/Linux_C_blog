#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>

/* 打印一个 system 返回值并解码 */
static void report(const char *label, int ret)
{
    printf("[%s]\n", label);
    printf("  raw return = %d\n", ret);

    if (ret == -1) {
        printf("  => fork/waitpid failed (command never ran)\n");
        return;
    }
    if (WIFEXITED(ret)) {
        int code = WEXITSTATUS(ret);
        printf("  => exited normally, exit code = %d\n", code);
        if (code == 127) {
            printf("     (127: shell not run OR command itself exited 127, ambiguous)\n");
        }
    } else if (WIFSIGNALED(ret)) {
        printf("  => killed by signal %d\n", WTERMSIG(ret));
    } else {
        printf("  => other status\n");
    }
}

int main(void)
{
    report("echo hello", system("echo hello"));
    report("exit 7",      system("exit 7"));
    report("kill -TERM self", system("kill -TERM $$"));
    report("nonexistent cmd", system("nonexistent_cmd_xyz_123"));

    /* system(NULL) 探测 shell 是否可用 */
    printf("[system(NULL)] returns %d (shell available? %s)\n",
           system(NULL), system(NULL) ? "yes" : "no");

    return 0;
}
