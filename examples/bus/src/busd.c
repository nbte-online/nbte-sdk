// busd.c - Run busd beside Bus on QNX. Host tests supply a listening descriptor and NBTE_CAPS.
#include "bus_example.h"

#ifdef QNX_TARGET
int bind(int, const struct sockaddr *, socklen_t);
int listen(int, int);
int accept(int, struct sockaddr *, socklen_t *);
struct timespec { long tv_sec, tv_nsec; };
int clock_gettime(int, struct timespec *);
#define CLOCK_MONOTONIC 2
#define SIGPIPE 13
#define SIG_IGN ((qm_sighandler)1)
#endif

// Both SDK clients emit compact JSON. Match the envelope before reading the inner "a".
static int take(const char **cursor, const char *literal) {
    size_t n = strlen(literal);
    if (strncmp(*cursor, literal, n)) return 0;
    *cursor += n;
    return 1;
}

static int operand(const char **cursor, long *value) {
    const char *p = *cursor;
    int negative = take(&p, "-");
    if (*p < '0' || *p > '9' || (*p == '0' && p[1] >= '0' && p[1] <= '9')) return 0;
    unsigned magnitude = 0;
    while (*p >= '0' && *p <= '9') {
        magnitude = magnitude * 10 + (*p++ - '0');
        if (magnitude > 1000000000U) return 0;  // Two operands must fit in a QNX long.
    }
    *value = negative ? -(long)magnitude : (long)magnitude;
    *cursor = p;
    return 1;
}

static int reply(const char *request, char *out, size_t cap) {
    if (!strcmp(request, "{\"m\":\"ping\",\"a\":{}}"))
        return snprintf(out, cap, "{\"ok\":true,\"r\":\"pong\"}");
    if (!take(&request, "{\"m\":\"add\",\"a\":{"))
        return snprintf(out, cap, "{\"ok\":false,\"e\":\"Unknown request\"}");

    long first, second;
    int a_first = take(&request, "\"a\":");
    if ((a_first || take(&request, "\"b\":")) && operand(&request, &first) &&
        take(&request, a_first ? ",\"b\":" : ",\"a\":") && operand(&request, &second) &&
        !strcmp(request, "}}"))
        return snprintf(out, cap, "{\"ok\":true,\"r\":%ld}", first + second);
    return snprintf(out, cap, "{\"ok\":false,\"e\":\"Expected two small integers\"}");
}

static void serve_one(int fd) {
    unsigned char header[4];
    char body[256], frame[128];
    if (nbus__recv_all(fd, (char *)header, 4, 50)) return;
    // The sample caps requests at 255 bytes, so only the low length byte can be nonzero.
    if (header[0] || header[1] || header[2] || !header[3]) return;
    if (nbus__recv_all(fd, body, header[3], 50)) return;
    body[header[3]] = 0;
    if (strlen(body) != header[3]) return;
    int n = reply(body, frame + 4, sizeof frame - 4);
    if (n <= 0 || n >= (int)sizeof frame - 4) return;
    frame[0] = frame[1] = frame[2] = 0;
    frame[3] = (char)n;
    for (int sent = 0; sent < n + 4;) {
        int count = send(fd, frame + sent, n + 4 - sent, 0);
        if (count <= 0) break;
        sent += count;
    }
}

static int listener(int argc, char **argv) {
#ifndef QNX_TARGET
    if (argc == 2) return atoi(argv[1]);
#else
    (void)argc;
    (void)argv;
#endif
    struct sockaddr_in addr = {0};
#if defined(QNX_TARGET) || defined(__APPLE__)
    addr.sin_len = sizeof addr;
#endif
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = BUS_LOOPBACK;
    addr.sin_port = (uint16_t)((BUS_PORT >> 8) | (BUS_PORT << 8));
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0 || bind(fd, (struct sockaddr *)&addr, sizeof addr) || listen(fd, 8)) return -1;
    return fd;
}

int main(int argc, char **argv) {
    signal(SIGPIPE, SIG_IGN);
    int fd = listener(argc, argv);
    if (fd < 0) return 1;
    struct timespec start, now;
    if (clock_gettime(CLOCK_MONOTONIC, &start)) return 1;
    long published = -1;
    while (!clock_gettime(CLOCK_MONOTONIC, &now)) {
        long elapsed = now.tv_sec - start.tv_sec;
        long ms = (now.tv_nsec - start.tv_nsec) / 1000000;
        if (ms < 0) { --elapsed; ms += 1000; }
        if (elapsed != published) {
            char args[64];
            snprintf(args, sizeof args, "{\"counter\":%ld}", elapsed);
            if (nbus_provide(BUS_CAP, args) > 0) published = elapsed;
        }
        struct pollfd ready = {fd, NBUS_POLLIN, 0};
        if (poll(&ready, 1, 1000 - ms) <= 0) continue;
        int client = accept(fd, 0, 0);
        if (client < 0) continue;
        serve_one(client);
        close(client);
    }
    return 1;
}
