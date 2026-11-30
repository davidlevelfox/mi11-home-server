#include <stdio.h>
#include <sys/mount.h>
#include <sys/syscall.h>
#include <unistd.h>

int main(int argc, char **argv) {
    if (argc < 3) {
        fputs("usage: mi11-pivot-root ROOT COMMAND [ARG ...]\n", stderr);
        return 2;
    }

    /* The launcher has made the mounts private and bind-mounted ROOT. */
    if (chdir(argv[1]) || syscall(SYS_pivot_root, ".", ".") ||
        umount2(".", MNT_DETACH) || chdir("/")) {
        perror("pivot root");
        return 1;
    }

    execv(argv[2], &argv[2]);
    perror("exec");
    return 1;
}
