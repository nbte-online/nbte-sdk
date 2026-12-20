/* deckrows_host.c - host driver for nbte_deck_rows.h's text conversions, called by test_deck_rows.py.
 *   deckrows_host utf16 TEXT CAP     nbte_utf16: the count, then each UTF-16 unit in hex
 *   deckrows_host latin1 TEXT        nbte_latin1: the bytes in hex */
#include "nbte_deck_rows.h"

int main(int argc, char **argv)
{
    if (argc == 4 && !strcmp(argv[1], "utf16")) {
        unsigned short out[256];
        int cap = atoi(argv[3]);
        if (cap > 256) cap = 256;
        int n = nbte_utf16(argv[2], out, cap);
        printf("%d", n);
        for (int i = 0; i < n; i++) printf(" %04x", out[i]);
        printf("\n");
        return out[n] != 0;
    }
    if (argc == 3 && !strcmp(argv[1], "latin1")) {
        nbte_latin1(argv[2]);
        for (const unsigned char *p = (const unsigned char *)argv[2]; *p; p++) printf("%02x", *p);
        printf("\n");
        return 0;
    }
    return 2;
}
