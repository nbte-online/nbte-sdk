// hmithread_host.cpp - host driver for nbte/c/nbte_hmithread.hpp (tests/test_hmithread.py): what happens to the
// vtable entry of CFocusEvent::perform for a given word in it.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "nbte_hmithread.hpp"

// Arguments: install|remove NOW STOCK MINE MAPPED(0/1), numbers in hex; prints write, keep or refuse.
int main(int argc, char** argv) {
    if (argc != 6) return 2;
    nbte::HmiSlotAction action = nbte::hmiSlotAction(
        (unsigned)strtoul(argv[2], 0, 16), (unsigned)strtoul(argv[3], 0, 16), (unsigned)strtoul(argv[4], 0, 16),
        strcmp(argv[1], "install") == 0, argv[5][0] == '1');
    static const char* const kNames[] = {"write", "keep", "refuse"};
    printf("%s %zu\n", kNames[action], sizeof nbte::kHmiThreadWords / sizeof nbte::kHmiThreadWords[0]);
    return 0;
}
