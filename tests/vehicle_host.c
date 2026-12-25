/* vehicle_host.c - host driver for nbte_vehicle.h, called by test_vehicle.py.
 *   vehicle_host cds JSON...            parse CDS values one after another, print the line the publisher would store
 *   vehicle_host write PATH JSON        publish one CDS value to PATH
 *   vehicle_host read PATH MAX_AGE      print the values read back */
#include "nbte_vehicle.h"

int main(int argc, char **argv)
{
    struct nbte_vehicle v;
    char line[128];
    nbte_vehicle_clear(&v);
    if (argc >= 3 && !strcmp(argv[1], "cds")) {
        for (int i = 2; i < argc; i++)
            printf("%d ", nbte_vehicle_from_cds(argv[i], &v));
        if (nbte_vehicle_format(&v, line, sizeof line) < 0)
            return 1;
        puts(line);
        return 0;
    }
    if (argc == 4 && !strcmp(argv[1], "write"))
        return !nbte_vehicle_from_cds(argv[3], &v) || nbte_vehicle_write_to(argv[2], &v);
    if (argc == 4 && !strcmp(argv[1], "read")) {
        int ok = nbte_vehicle_read_from(argv[2], strtol(argv[3], 0, 10), &v);
        printf("%d fuel=%ld range=%ld odometer=%ld\n", ok, v.fuel, v.range, v.odometer);
        return 0;
    }
    return 64;
}
