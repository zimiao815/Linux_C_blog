#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>

int main(void)
{
    pid_t pid = fork();
    if (pid == -1) {
        perror("fork");
        return 1;
    }

    if (pid == 0) {
        /* 子进程打印 PID，再 exec 成 sh，让 sh 打印自己的 $$ 对比 */
        printf("child: pid before exec = %d\n", (int)getpid());
        fflush(stdout);
        execl("/bin/sh", "sh", "-c", "echo \"inside sh: pid = $$\"; echo \"inside sh: PPID = $PPID\"", (char *)NULL);
        perror("execl /bin/sh");
        _exit(1);
    }

    int status;
    waitpid(pid, &status, 0);
    return 0;
}
