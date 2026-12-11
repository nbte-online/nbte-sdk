/* gps_host.c - host driver for nbte_gps.h, called by test_gps.py.
 *   gps_host cds POSITION_JSON [EXTENDED_JSON [PLACE_JSON]]   parse CDS values, print the line the publisher stores
 *   gps_host write PATH LAT_E6 LON_E6            publish to PATH (tmp + rename)
 *   gps_host read PATH MAX_AGE                   "fresh fix" / "no" + the parsed fields (city in [])
 *   gps_host round E6 DECIMALS                   nbte_gps_round */
#include "nbte_gps.h"

int main(int argc, char **argv)
{
    struct nbte_gps g;
    char line[200];
    nbte_gps_clear(&g);
    if (argc >= 3 && !strcmp(argv[1], "cds")) {
        nbte_gps_from_cds_position(argv[2], &g);
        if (argc >= 4)
            nbte_gps_from_cds_extended(argv[3], &g);
        if (argc >= 5)
            nbte_gps_from_cds_place(argv[4], &g);
        if (nbte_gps_format(&g, line, sizeof line) < 0)
            return 1;
        puts(line);
        return 0;
    }
    if (argc == 5 && !strcmp(argv[1], "write")) {
        g.fix = 1;
        g.lat_e6 = strtol(argv[3], 0, 10);
        g.lon_e6 = strtol(argv[4], 0, 10);
        g.speed_kph = 40;
        return nbte_gps_write_to(argv[2], &g) ? 1 : 0;
    }
    if (argc == 4 && !strcmp(argv[1], "read")) {
        int fresh = nbte_gps_read_from(argv[2], &g, strtol(argv[3], 0, 10));
        printf("%s fix=%d lat=%ld lon=%ld seq=%lu spd=%ld [%s]\n", fresh ? "fresh" : "no", g.fix, g.lat_e6, g.lon_e6,
               g.seq, g.speed_kph, g.city);
        return 0;
    }
    if (argc == 4 && !strcmp(argv[1], "round")) {
        printf("%ld\n", nbte_gps_round(strtol(argv[2], 0, 10), (int)strtol(argv[3], 0, 10)));
        return 0;
    }
    return 64;
}
