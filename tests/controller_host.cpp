// controller_host.cpp - host driver for the pure part of nbte_controller.hpp: the GOT slot search in a fake ELF
// image, the RTTI check of an event and the wrapper. Prints one line per case; test_controller.py compares them.
#include "nbte_controller.hpp"

static unsigned char image[0x2000];
static const unsigned kLoad = 0x100000;

static void put(unsigned addr, unsigned word) { memcpy(image + (addr - kLoad), &word, 4); }

static void phdr(unsigned i, unsigned type, unsigned vaddr, unsigned size, unsigned flags) {
    unsigned at = kLoad + 52 + i * 32;
    put(at, type), put(at + 8, vaddr), put(at + 16, size), put(at + 20, size), put(at + 24, flags);
}

/* An ET_EXEC at 0x100000: text (r-x) up to 0x1000, data (rw-) after it with the dynamic table, the PLT relocations,
 * the symbols, their names and the GOT. */
static void build(unsigned data_flags) {
    memset(image, 0, sizeof image);
    memcpy(image, "\x7f" "ELF\x01\x01\x01", 7);
    put(kLoad + 28, 52);
    unsigned short size = 32, count = 3;
    memcpy(image + 42, &size, 2), memcpy(image + 44, &count, 2);
    phdr(0, 1, kLoad, 0x1000, 5);
    phdr(1, 1, kLoad + 0x1000, 0x1000, data_flags);
    phdr(2, 2, kLoad + 0x1000, 0x40, 6);
    const unsigned dyn[][2] = {{20, 17}, {23, kLoad + 0x1100}, {2, 24}, {6, kLoad + 0x1200}, {5, kLoad + 0x1300}};
    for (unsigned i = 0; i < 5; i++) put(kLoad + 0x1000 + i * 8, dyn[i][0]), put(kLoad + 0x1004 + i * 8, dyn[i][1]);
    const char names[] = "\0_ZN14CHmiEventQueue3popEb\0_ZN14CHmiEventQueue3popEj\0other";
    memcpy(image + 0x1300, names, sizeof names);
    put(kLoad + 0x1210, 1), put(kLoad + 0x1220, 27), put(kLoad + 0x1230, 53);   // symbols 1..3: name offsets
    const unsigned rel[][2] = {{kLoad + 0x1800, 3 << 8 | 22}, {kLoad + 0x1804, 1 << 8 | 22},
                               {kLoad + 0x1808, 2 << 8 | 22}};
    for (unsigned i = 0; i < 3; i++) put(kLoad + 0x1100 + i * 8, rel[i][0]), put(kLoad + 0x1104 + i * 8, rel[i][1]);
}

static unsigned slot(const char* name) {
    nbte::ElfImage e = {image, kLoad};
    return nbte::elfJumpSlot(e, name);
}

static void elf_cases() {
    build(6);
    bool writable;
    nbte::ElfImage e = {image, kLoad};
    nbte::elfRoom(e, slot(nbte::kControllerPops[0]), &writable);
    printf("slots %x %x %x %d\n", slot(nbte::kControllerPops[0]), slot(nbte::kControllerPops[1]),
           slot("_ZN14CHmiEventQueue3popE"), writable);
    build(4);
    nbte::elfRoom(e, slot(nbte::kControllerPops[0]), &writable);
    printf("readonly %d\n", writable);
    image[1] = 'X';
    printf("no magic %x\n", slot(nbte::kControllerPops[0]));
    build(6);
    put(kLoad + 0x1108, kLoad + 0x3000);                                         // slot outside every segment
    printf("outside %x %x\n", slot(nbte::kControllerPops[0]), slot(nbte::kControllerPops[1]));
    build(6);
    put(kLoad + 0x1004, 7);                                                      // DT_PLTREL = DT_RELA
    printf("rela %x\n", slot(nbte::kControllerPops[1]));
}

static const char* names[2] = {0, "19CHmiControllerEvent"};
static const char* other[2] = {0, "14CHmiTimerEvent"};
static void* vt[2] = {names, 0};
static void* vt_other[2] = {other, 0};
static unsigned char event[0x20], timer[0x20];
static unsigned last_key, last_pressed, calls;

static void* fake_pop(void* queue, unsigned arg) { return arg ? queue : 0; }
static void on_key(unsigned key, unsigned pressed) { last_key = key, last_pressed = pressed, calls++; }

static unsigned idles, idles_at_pop;
static void* idle_queue;

static void on_idle(void* queue) { idles++, idle_queue = queue; }

/* Returns an event only when `idle` ran before it. */
static void* pop_after_idle(void* queue, unsigned) {
    idles_at_pop = idles;
    return idles_at_pop == 1 ? queue : 0;
}

static void event_cases() {
    void** vptr = vt + 1;
    void** vptr_other = vt_other + 1;
    memcpy(event, &vptr, sizeof vptr), memcpy(timer, &vptr_other, sizeof vptr_other);
    unsigned key = 10;
    memcpy(event + 0x18, &key, 4), event[0x1c] = 1;
    unsigned k = 0, p = 0;
    bool ok = nbte::controllerEvent(event, &k, &p);
    printf("event %d %u %u %d %d\n", ok, k, p, nbte::controllerEvent(timer, &k, &p), nbte::controllerEvent(0, &k, &p));
    nbte::ControllerState& s = nbte::controllerState();
    s.before[0] = s.before[1] = &fake_pop;
    s.handler = &on_key;
    void* a = nbte::controllerPop<0>(event, 1);
    void* b = nbte::controllerPop<1>(timer, 1);
    void* c = nbte::controllerPop<1>(event, 0);
    printf("wrapper %d %d %d %u %u %u %d\n", a == event, b == timer, c == 0, calls, last_key, last_pressed, s.busy);
    s.handler = 0, s.idle = &on_idle, s.before[1] = &pop_after_idle;
    nbte::controllerPop<1>(event, 1);
    bool each_once = s.queues[0] == event && s.queues[1] == timer && !s.queues[2];
    printf("idle %u %u %d %d %u\n", idles, idles_at_pop, idle_queue == event, each_once, calls);
}

/* Two plugins' stubs at 0x1000 and 0x1010, the firmware's function below them at 0x2000. */
static nbte::ControllerStub stubs[3];

static const nbte::ControllerStub* stub_at(unsigned address) {
    return address == 0x1000 ? &stubs[0] : address == 0x1010 ? &stubs[1] : &stubs[2];
}

static void stub_cases() {
    for (int i = 0; i < 2; i++) stubs[i].jump = nbte::kControllerJump, stubs[i].magic = nbte::kControllerMagic;
    stubs[0].before = 0x1010, stubs[1].before = 0x2000;
    printf("under %x %x %x %x\n", nbte::controllerUnder(0x1000, &stub_at), nbte::controllerUnder(0x1010, &stub_at),
           nbte::controllerUnder(0x2000, &stub_at), nbte::controllerUnder(0, &stub_at));
}

int main() {
    stub_cases();
    elf_cases();
    event_cases();
    return 0;
}
