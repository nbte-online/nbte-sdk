// apps_list_host.cpp - host driver for nbte::listApps (nbte_apps.hpp): lists the plugin folders under the roots
// given on the command line, one "plugin|title|first" line per row. Built and run by test_apps_list.py.
// "cards ROOT..." lists nbte::listCards instead: "plugin|card|pad|variant|title now" per card.
#include "nbte_apps.hpp"

int main(int argc, char** argv) {
    const char* roots[8] = {0};
    if (argc > 1 && strcmp(argv[1], "cards") == 0) {
        for (int i = 2; i < argc && i < 9; i++) roots[i - 2] = argv[i];
        nbte::CardDecl cards[16];
        unsigned n = nbte::listCards(cards, 16, roots);
        for (unsigned i = 0; i < n; i++) {
            char title[64];
            nbte::cardTitleNow(cards[i], title, sizeof title);
            printf("%s|%s|%u|%s|%s\n", cards[i].plugin, cards[i].card, cards[i].pad, cards[i].variant, title);
        }
        return 0;
    }
    for (int i = 1; i < argc && i < 8; i++) roots[i - 1] = argv[i];
    nbte::ListedApp rows[16];
    unsigned n = nbte::listApps(rows, 16, roots);
    for (unsigned i = 0; i < n; i++) printf("%s|%s|%d\n", rows[i].plugin, rows[i].title, rows[i].first ? 1 : 0);
    return 0;
}
