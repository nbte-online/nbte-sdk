// speller_host.cpp - host driver for nbte/c/nbte_speller.hpp (tests/test_speller.py): the text queue.
#include <cstdio>
#include "nbte_speller.hpp"

// Each argument is put into one queue, "-" empties it; prints "put 1|0" and the units taken, in hex.
int main(int argc, char** argv) {
    static nbte::SpellerQueue queue;
    for (int i = 1; i < argc; i++) {
        if (argv[i][0] == '-') {
            while (unsigned unit = nbte::spellerTake(queue)) printf("%x ", unit);
            printf("\n");
        } else {
            printf("put %d\n", nbte::spellerPut(queue, argv[i]));
        }
    }
    return 0;
}
