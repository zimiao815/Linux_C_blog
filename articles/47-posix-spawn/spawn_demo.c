#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <spawn.h>
#include <sys/wait.h>

extern char **environ;

/* 用 posix_spawnp 启动程序，可配置 stdout 重定向到文件 */
static void spawn_with_redirect(const char *outfile)
{
    pid_t pid;
    int fd;
    posix_spawn_file_actions_t actions;

    /* 1. 打开目标文件 */
    fd = open(outfile, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) { perror("open"); return; }

    /* 2. 初始化 file_actions，添加动作：把 fd dup2 到 1，然后关闭原 fd */
    posix_spawn_file_actions_init(&actions);
    posix_spawn_file_actions_adddup2(&actions, fd, STDOUT_FILENO);
    posix_spawn_file_actions_addclose(&actions, fd);

    char *argv[] = { "echo", "hello from posix_spawn", NULL };

    int ret = posix_spawnp(&pid, "echo", &actions, NULL, argv, environ);
    if (ret != 0) {
        printf("posix_spawnp failed: %s\n", strerror(ret));
    } else {
        int status;
        waitpid(pid, &status, 0);
        if (WIFEXITED(status)) {
            printf("child pid=%d exited with %d\n", (int)pid, WEXITSTATUS(status));
        }
    }

    posix_spawn_file_actions_destroy(&actions);
    close(fd);
}

/* 用 posix_spawn 启动一个不存在的程序，观察返回值 vs 子进程退出码 */
static void spawn_nonexistent(void)
{
    pid_t pid;
    char *argv[] = { "nonexistent_prog_xyz", NULL };

    int ret = posix_spawn(&pid, "/nonexistent_prog_xyz", NULL, NULL, argv, environ);
    printf("[nonexistent] posix_spawn returned %d\n", ret);

    if (ret == 0) {
        /* 返回 0 说明子进程创建成功，但 exec 可能失败，看 waitpid 结果 */
        int status;
        waitpid(pid, &status, 0);
        if (WIFEXITED(status)) {
            printf("[nonexistent] child exited with %d\n", WEXITSTATUS(status));
        }
    }
}

int main(void)
{
    spawn_with_redirect("/tmp/spawn_out.txt");
    spawn_nonexistent();
    return 0;
}
