#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>

/* check_fd：被 exec 出来的程序。
 * 用法：./check_fd <fd>
 * 用 fcntl(fd, F_GETFD) 检查这个 fd 号是否仍然有效，
 * 从而判断"父进程打开的那个 fd 有没有跟着 exec 过来"。 */
int main(int argc, char *argv[])
{
    if (argc != 2) {
        fprintf(stderr, "usage: %s <fd>\n", argv[0]);
        return 2;
    }

    int fd = atoi(argv[1]);

    /* F_GETFD 成功说明 fd 有效；返回 -1 且 errno==EBADF 说明 fd 已被关闭 */
    if (fcntl(fd, F_GETFD) == -1) {
        if (errno == EBADF) {
            printf("fd %d: CLOSED (not inherited)\n", fd);
        } else {
            printf("fd %d: F_GETFD error, errno = %d\n", fd, errno);
        }
    } else {
        printf("fd %d: OPEN (inherited across exec)\n", fd);
    }

    return 0;
}
