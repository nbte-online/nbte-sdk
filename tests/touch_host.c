/* touch_host.c - host test of nbte_touch.c's parsing: a BPF buffer with a touch report, a foreign frame and a
 * truncated record. Built and run by test_touch.py; prints "touch ok" or FAIL lines. */
#include <stdio.h>
#include <string.h>
#include "nbte_touch.h"

static int put_be32(uint8_t *p, uint32_t v) { p[0] = v >> 24; p[1] = v >> 16; p[2] = v >> 8; p[3] = v; return 4; }

/* one bpf record: an Ethernet/IPv4/UDP frame to port, carrying a touch report; returns its aligned size */
static int record(uint8_t *b, int port, int x, int y, int state) {
    uint8_t *f = b + 18;
    int udp_len = 8 + 16 + 96, cap = 14 + 20 + udp_len;
    memset(b, 0, 18 + cap + 4);
    b[8] = cap & 255; b[9] = cap >> 8;   /* caplen, little-endian */
    b[16] = 18;                           /* hdrlen */
    f[12] = 8; f[13] = 0; f[14] = 0x45; f[14 + 9] = 17;
    f[34 + 2] = port >> 8; f[34 + 3] = port & 255;
    uint8_t *r = f + 42;
    put_be32(r, 0xB0048002u);
    put_be32(r + 16 + 36, 1u << 16 | (uint32_t)x);
    put_be32(r + 16 + 44, (uint32_t)y << 16 | 64 << 8 | 1 << 6 | (uint32_t)state << 4);
    return (18 + cap + 3) & ~3;
}

int main(void) {
    static uint8_t buf[2048];
    int n = 0, fail = 0;
    n += record(buf + n, 30567, 445, 420, NBTE_TOUCH_DOWN);
    n += record(buf + n, 9999, 1, 2, NBTE_TOUCH_DOWN);
    n += record(buf + n, 30567, 446, 421, NBTE_TOUCH_UP);
    NbteTouchEvent ev[4];
    int k = nbte_touch_parse_bpf(buf, n, ev, 4);
    if (k != 2) { printf("FAIL count %d\n", k); fail = 1; }
    else if (ev[0].x != 445 || ev[0].y != 420 || ev[0].state != NBTE_TOUCH_DOWN || ev[0].fingers != 1 ||
             ev[1].x != 446 || ev[1].state != NBTE_TOUCH_UP) { printf("FAIL fields\n"); fail = 1; }
    if (nbte_touch_parse_bpf(buf, n - 40, ev, 4) != 1) { printf("FAIL truncated\n"); fail = 1; }
    NbteTouch t;
    if (nbte_touch_open(&t) != -1) { printf("FAIL host open\n"); fail = 1; }
    if (!fail) printf("touch ok\n");
    return fail;
}
