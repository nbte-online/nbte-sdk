/* test_nbus.c - host-side exerciser for the C/C++ nbus contract (apps/sdk/nbte_bus.hpp).
 * Driven by tests/test_nbus_interop.py, which compiles this, starts a Python nbus server, and checks the output.
 *
 *   test_nbus call  PORT                 -> nbus_call ping + echo against a Python bus.Server, print bodies
 *   test_nbus write PATH                 -> nbus_state_write a known value for Python to read back
 *   test_nbus read  PATH                 -> nbus_state_read a file Python published, print the body
 *   test_nbus provide CAP JSON           -> nbus_provide into $NBTE_CAPS/CAP
 *   test_nbus use   CAP                  -> nbus_use, print the body or the error code
 *   test_nbus inet  -                    -> nbus_internet_stack, print "stack=<prefix>" or "none"
 *
 * Built without QNX_TARGET, so nbte_bus.hpp uses system socket headers (see its host branch). */
#include "../nbte/c/nbte_bus.hpp"

int main(int argc, char **argv) {
    if (argc < 3) { printf("usage: %s call|write|read ARG\n", argv[0]); return 2; }
    const char *cmd = argv[1];
    char out[4096];

    if (cmd[0] == 'c') {                                   /* call */
        unsigned port = (unsigned)atoi(argv[2]);
        uint32_t lo = 0x0100007f;                          /* 127.0.0.1 in network byte order */
        int n = nbus_call(lo, port, "ping", 0, out, sizeof out, 2000);
        if (n < 0) { printf("ping error %d\n", n); return 1; }
        printf("ping ok=%d body=%.*s\n", nbus_reply_ok(out, n), n, out);
        n = nbus_call(lo, port, "echo", "{\"from\":\"c\",\"n\":7}", out, sizeof out, 2000);
        if (n < 0) { printf("echo error %d\n", n); return 1; }
        printf("echo ok=%d body=%.*s\n", nbus_reply_ok(out, n), n, out);
        return 0;
    }
    if (cmd[0] == 'w') {                                   /* write */
        int n = nbus_state_write(argv[2], "netlink", "{\"online\":true,\"iface\":\"en5\"}");
        if (n < 0) { printf("write error %d\n", n); return 1; }
        printf("wrote %d\n", n);
        return 0;
    }
    if (cmd[0] == 'r') {                                   /* read */
        int n = nbus_state_read(argv[2], out, sizeof out);
        if (n < 0) { printf("read error %d\n", n); return 1; }
        printf("read %.*s\n", n, out);
        return 0;
    }
    if (cmd[0] == 'p' && argc >= 4) {                      /* provide */
        int n = nbus_provide(argv[2], argv[3]);
        printf(n < 0 ? "provide error %d\n" : "provided %d\n", n);
        return n < 0;
    }
    if (cmd[0] == 'u') {                                   /* use */
        int n = nbus_use(argv[2], out, sizeof out, NBUS_DEFAULT_MAX_AGE);
        if (n < 0) { printf("use error %d\n", n); return 1; }
        printf("use %s\n", out);
        return 0;
    }
    if (cmd[0] == 'i') {                                   /* inet */
        char stack[32];
        if (nbus_internet_stack(stack, sizeof stack)) printf("stack=%s\n", stack);
        else printf("none\n");
        return 0;
    }
    printf("unknown cmd %s\n", cmd);
    return 2;
}
