/* tileinfo_host.c - host driver for nbte_tileinfo.h, called by test_tileinfo.py (NBTE_TILE_INFO_DIR set at build).
 *   tileinfo_host write APP TEXT TTL     publish, print 1/0
 *   tileinfo_host read APP               the line now, "" when none
 *   tileinfo_host clear APP              remove it
 *   tileinfo_host parse DATA NOW         nbte_tile_info_parse */
#include "nbte_tileinfo.h"

int main(int argc, char **argv)
{
    char out[NBTE_TILE_INFO_TEXT];
    if (argc == 5 && !strcmp(argv[1], "write")) {
        printf("%d\n", nbte_tile_info_write(argv[2], argv[3], strtol(argv[4], 0, 10)));
        return 0;
    }
    if (argc == 3 && !strcmp(argv[1], "read")) {
        nbte_tile_info_read(argv[2], out, sizeof out);
        printf("[%s]\n", out);
        return 0;
    }
    if (argc == 3 && !strcmp(argv[1], "clear")) {
        nbte_tile_info_clear(argv[2]);
        return 0;
    }
    if (argc == 4 && !strcmp(argv[1], "parse")) {
        nbte_tile_info_parse(argv[2], strtol(argv[3], 0, 10), out, sizeof out);
        printf("[%s]\n", out);
        return 0;
    }
    return 64;
}
