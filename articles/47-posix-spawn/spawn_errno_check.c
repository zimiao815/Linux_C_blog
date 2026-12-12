#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <spawn.h>
extern char **environ;
int main(void) {
    pid_t pid;
    char *argv[] = { "nonexistent_prog_xyz", NULL };
    int ret = posix_spawn(&pid, "/nonexistent_prog_xyz", NULL, NULL, argv, environ);
    printf("ret = %d, strerror = %s\n", ret, strerror(ret));
    return 0;
}
