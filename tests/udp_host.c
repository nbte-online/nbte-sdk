/* Host test of nbte/c/nbte_udp.h: a socket that dies is closed, opened again later and receives again. */
#include <arpa/inet.h>
#include <errno.h>
#include <netinet/in.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static void address_of(struct sockaddr_in *address, uint32_t host, unsigned port) {
    memset(address, 0, sizeof *address);
    address->sin_family = AF_INET;
    address->sin_addr.s_addr = host;
    address->sin_port = htons((uint16_t)port);
}

static void print_line(const char *format, ...) {
    va_list args;
    va_start(args, format);
    vprintf(format, args);
    va_end(args);
    printf("\n");
}

#define NBTE_UDP_LOG print_line
#define NBTE_UDP_ADDR address_of
#define NBTE_UDP_ERRNO errno
#include "nbte_udp.h"

static int receives(int fd, unsigned port) {
    char data[8];
    struct sockaddr_in to;
    int sender = socket(AF_INET, SOCK_DGRAM, 0);
    address_of(&to, htonl(INADDR_LOOPBACK), port);
    sendto(sender, "ping", 4, 0, (struct sockaddr *)&to, sizeof to);
    close(sender);
    return recvfrom(fd, data, sizeof data, 0, 0, 0) == 4;
}

int main(int argc, char **argv) {
    static NbteUdp udp;
    unsigned port = argc > 1 ? (unsigned)atoi(argv[1]) : 50999;
    char byte;
    printf("opened %d\n", nbte_udp_open(&udp, port));
    printf("receives %d\n", receives(udp.slot[0].fd, port));
    recvfrom(udp.slot[0].fd, &byte, 1, MSG_DONTWAIT, 0, 0);               /* nothing there: a passing error */
    nbte_udp_failed(&udp, 0, 100);
    printf("kept %d\n", udp.slot[0].fd >= 0);
    close(udp.slot[0].fd);                                               /* the stack behind the socket went away */
    recvfrom(udp.slot[0].fd, &byte, 1, 0, 0, 0);
    nbte_udp_failed(&udp, 0, 100);
    printf("lost %d\n", udp.slot[0].fd < 0);
    nbte_udp_retry(&udp, 104);
    printf("too early %d\n", udp.slot[0].fd < 0);
    nbte_udp_retry(&udp, 105);
    printf("back %d\n", receives(udp.slot[0].fd, port));
    return 0;
}
