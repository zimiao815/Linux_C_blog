/* 实验 B：read 在管道有部分数据时请求更多字节，返回已读字节数（短读）。
 *
 * 这是理解「部分成功」的前提：read 可能返回比请求少的字节数。
 * 「部分成功 + 打断」的语义由 signal(7) 权威文本支撑：
 * "If an I/O call on a slow device has already transferred some data
 *  by the time it is interrupted by a signal handler, then the call
 *  will return a success status (normally, the number of bytes
 *  transferred)."
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(void)
{
    int fds[2];
    if (pipe(fds) == -1) {
        perror("pipe");
        exit(1);
    }

    /* 先往写端写 5 字节，读端请求 16 字节。 */
    const char *data = "hello";
    if (write(fds[1], data, 5) == -1) {
        perror("write");
        exit(1);
    }

    char buf[16];
    ssize_t n = read(fds[0], buf, sizeof(buf));
    if (n == -1) {
        perror("read");
        exit(1);
    }
    printf("[main] 请求 16 字节，read 实际返回 %zd 字节（部分数据，短读）\n", n);

    close(fds[0]);
    close(fds[1]);
    return 0;
}
