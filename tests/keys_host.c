/* Host side of test_keys.py: feeds boot reports (hex, one per argument) and prints what the keys give. */
#include "nbte_keys.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void on_key(void *context, const struct nbte_key *key)
{
    (void)context;
    printf("%s%s%s%s ", key->ctrl ? "ctrl+" : "", key->alt ? "alt+" : "", key->name ? "@" : "",
           key->name ? key->name : key->text);
}

int main(int argc, char **argv)
{
    struct nbte_keys keys = {{0}, 0, 0, 0, 0};
    int i, j;
    for (i = 1; i < argc; i++) {
        uint8_t report[NBTE_KEYS_REPORT] = {0};
        if (!strcmp(argv[i], "repeat")) {
            nbte_keys_repeat(&keys, on_key, 0);
            continue;
        }
        for (j = 0; j < NBTE_KEYS_REPORT && argv[i][2 * j]; j++) {
            char byte[3] = {argv[i][2 * j], argv[i][2 * j + 1], 0};
            report[j] = (uint8_t)strtol(byte, 0, 16);
        }
        nbte_keys_report(&keys, report, on_key, 0);
    }
    return 0;
}
