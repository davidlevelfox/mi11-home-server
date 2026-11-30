#include <stdio.h>
#include <string.h>
#include <sys/mount.h>

int main(int argc, char **argv)
{
    int result;
    if (argc == 2 && strcmp(argv[1], "private-root") == 0) {
        result = mount(NULL, "/", NULL, MS_PRIVATE | MS_REC, NULL);
    } else if (argc == 4 && strcmp(argv[1], "bind") == 0) {
        result = mount(argv[2], argv[3], NULL, MS_BIND, NULL);
    } else if (argc == 4 && strcmp(argv[1], "rbind") == 0) {
        result = mount(argv[2], argv[3], NULL, MS_BIND | MS_REC, NULL);
    } else {
        fputs("usage: mount-helper private-root | bind SOURCE TARGET | rbind SOURCE TARGET\n", stderr);
        return 2;
    }
    if (result != 0) {
        perror("mount");
        return 1;
    }
    return 0;
}
