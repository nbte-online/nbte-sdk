// tilestate_host.cpp - host driver for the pure part of nbte_tilestate.hpp: tile names, the movw encoder and the site
// check. Prints one line per case; test_tilestate.py compares them. The remap itself runs only on the head unit.
#include "nbte_tilestate.hpp"

int main() {
    const char* names[] = {"connecteddrive", "navigation\n", "media", "myvehicle\r\n", "notifications", "nav", ""};
    for (unsigned i = 0; i < sizeof names / sizeof names[0]; i++) printf("state %u\n", nbte::homeTileState(names[i]));
    unsigned word = 0xe30028b6u;                                  // movw r2, #2230 (0x8b6), as at 0x10618a0
    printf("movw %08x\n", nbte::tileStateMovw(word, 2157));
    printf("ok %d %d %d %d\n", nbte::tileStateSiteOk(word), nbte::tileStateSiteOk(nbte::tileStateMovw(word, 2181)),
           nbte::tileStateSiteOk(nbte::tileStateMovw(word, 1234)), nbte::tileStateSiteOk(0xe1a00000u));
    return 0;
}
