// firmware_host.cpp - host driver for nbte/c/nbte_firmware.hpp (tests/test_firmware.py): the mismatch search over a
// fake memory of three words at 0x1000, 0x1004, 0x1008; any other address is unreadable.
#include <cstdio>
#include <cstdlib>
#include "nbte_firmware.hpp"

struct FakeMemory {
    bool operator()(unsigned address, unsigned* word) const {
        static const unsigned kWords[] = {0xe92d4830u, 0x00395580u, 0xe28fc636u};
        if (address < 0x1000 || address > 0x1008) return false;
        *word = kWords[(address - 0x1000) / 4];
        return true;
    }
};

// Arguments: pairs "address value" in hex; prints the index of the first mismatch (or the count when all match).
int main(int argc, char** argv) {
    nbte::FirmwareWord words[8];
    unsigned count = 0;
    for (int i = 1; i + 1 < argc && count < 8; i += 2, count++)
        words[count] = {(unsigned)strtoul(argv[i], 0, 16), (unsigned)strtoul(argv[i + 1], 0, 16)};
    printf("%u\n", nbte::firmwareMismatch(words, count, FakeMemory()));
    return 0;
}
