/* kilist_host.c - host driver for nbte_kilist.h, called by test_kilist.py.
 *   kilist_host VIEW LEVEL LINE CURSOR TITLE SUBTITLE [ROW...]     prints the three hudsend arguments */
#include "nbte_kilist.h"

int main(int argc, char **argv)
{
    struct nbte_kilist list = { 0 };
    char args[NBTE_KILIST_ARGS][NBTE_KILIST_ARG_BYTES];
    int i;
    if (argc < 7)
        return 2;
    list.view = (int)strtol(argv[1], 0, 10);
    list.level = (int)strtol(argv[2], 0, 10);
    list.line = (int)strtol(argv[3], 0, 10);
    list.cursor = (int)strtol(argv[4], 0, 10);
    list.title = argv[5];
    list.subtitle = argv[6];
    for (i = 7; i < argc && i < 7 + NBTE_KILIST_ROWS; i++)
        list.rows[i - 7] = argv[i];
    nbte_kilist_args(&list, args);
    for (i = 0; i < NBTE_KILIST_ARGS; i++)
        printf("%s\n", args[i]);
    return 0;
}
