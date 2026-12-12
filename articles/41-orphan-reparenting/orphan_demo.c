#include <stdio.h>
#include <unistd.h>

int main(void)
{
    pid_t parent = getpid();
    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        return 1;
    }
    if (pid == 0) {
        printf("child %d: parent is %d\n", (int)getpid(), (int)getppid());
        fflush(stdout);
        sleep(2);                       /* 这 2 秒里，父进程已经退出 */
        pid_t now = getppid();
        printf("child %d: parent is %d (%s)\n", (int)getpid(), (int)now,
               now == parent ? "original parent" : "original parent is gone");
        return 0;
    }

    sleep(1);                           /* 让子进程先打印一行 */
    printf("parent %d: exiting without waiting\n", (int)parent);
    return 0;
}
