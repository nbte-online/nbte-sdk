/* drive_host.c - host driver for nbte_drive.h, called by test_drive.py.
 *   drive_host cds JSON             parse a CDS value, print the line the publisher would store
 *   drive_host merge W=MODE...      values of driving.mode (W=0) and driving.mode35up (W=1) in turn: the mode in force
 *   drive_host 35up VALUE...        values of driving.mode35up as names
 *   drive_host write PATH MODE      publish MODE to PATH
 *   drive_host read PATH MAX_AGE    print the mode read back and whether it counts as sport */
#include "nbte_drive.h"

int main(int argc, char **argv)
{
    struct nbte_drive d = {NBTE_DRIVE_NONE, 0, 0};
    char line[128];
    if (argc == 3 && !strcmp(argv[1], "cds")) {
        printf("%d ", nbte_drive_from_cds(argv[2], &d));
        if (nbte_drive_format(&d, line, sizeof line) < 0)
            return 1;
        puts(line);
        return 0;
    }
    if (argc > 2 && !strcmp(argv[1], "merge")) {
        int seen[2] = {NBTE_DRIVE_NONE, NBTE_DRIVE_NONE}, mode = NBTE_DRIVE_NONE;
        for (int i = 2; i < argc; i++)
            printf("%d ", mode = nbte_drive_merge(seen, argv[i][0] - '0', (int)strtol(argv[i] + 2, 0, 10), mode));
        puts("");
        return 0;
    }
    if (argc > 2 && !strcmp(argv[1], "35up")) {
        for (int i = 2; i < argc; i++)
            printf("%s ", nbte_drive_name(nbte_drive_from_35up((int)strtol(argv[i], 0, 10))));
        puts("");
        return 0;
    }
    if (argc == 4 && !strcmp(argv[1], "write")) {
        d.mode = (int)strtol(argv[3], 0, 10);
        return nbte_drive_write_to(argv[2], &d) ? 1 : 0;
    }
    if (argc == 4 && !strcmp(argv[1], "read")) {
        int mode = nbte_drive_read_from(argv[2], strtol(argv[3], 0, 10));
        printf("%d %s sport=%d calm=%d\n", mode, nbte_drive_name(mode), nbte_drive_is_sport(mode),
               nbte_drive_is_calm(mode));
        return 0;
    }
    return 64;
}
