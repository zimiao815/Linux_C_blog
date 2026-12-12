# 资料存档（2026-11-13 抓取）

抓取方式：`bash ~/.codex/skills/read/scripts/fetch.sh <URL> > <文件>`（read skill，本地 curl + 本地提取器，未使用第三方代理）。

| 文件 | 来源 | 用途 |
|---|---|---|
| `posix_exit.md` | https://pubs.opengroup.org/onlinepubs/9799919799/functions/_exit.html | 子进程和僵尸由实现定义的系统进程收养 |
| `posix_getppid.md` | https://pubs.opengroup.org/onlinepubs/9799919799/functions/getppid.html | getppid 语义 |
| `_exit.2.md` | https://man7.org/linux/man-pages/man2/_exit.2.html | Linux：子进程由 init 或最近的 subreaper 收养 |
| `getppid.2.md` | https://man7.org/linux/man-pages/man2/getppid.2.html | 重新托管后 getppid 返回值；不同 PID 命名空间返回 0 |
| `PR_SET_CHILD_SUBREAPER.2const.md` | https://man7.org/linux/man-pages/man2/PR_SET_CHILD_SUBREAPER.2const.html | 子收割者定义、用途、Linux 3.4 |
| `PR_SET_PDEATHSIG.2const.md` | https://man7.org/linux/man-pages/man2/PR_SET_PDEATHSIG.2const.html | 父进程死亡信号及其注意事项 |
| `pid_namespaces.7.md` | https://man7.org/linux/man-pages/man7/pid_namespaces.7.html | 命名空间 init 收养孤儿；init 退出后 SIGKILL 全体 |

man-pages 版本 6.19（2026-02-08）。
