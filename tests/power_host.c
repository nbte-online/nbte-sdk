/* Host side of test_power.py: one command per run, the settings file is power.conf in the current folder. */
#define NBTE_POWER_PATH "power.conf"
#include "nbte_power.h"

/* steps BUSY...: the wait after each round; "e" behind it when the once-a-second work was due in that round */
static int steps(struct nbte_power *p, int count, char **busy)
{
    int waited = 0;
    for (int i = 0; i < count; i++) {
        int due = nbte_power_every(p, &waited, 1000);
        printf("%s%d%s", i ? " " : "", nbte_power_next(p, busy[i][0] == '1'), due ? "e" : "");
    }
    printf("\n");
    return 0;
}

int main(int argc, char **argv)
{
    struct nbte_power p;
    unsigned slot = 0;
    nbte_power_init(&p, "tach", 100, 500, 300);
    if (argc > 2 && !strcmp(argv[1], "steps"))
        return steps(&p, argc - 2, argv + 2);
    if (argc > 2 && !strcmp(argv[1], "changed")) {
        for (int i = 2; i < argc; i++)
            printf("%d", nbte_power_changed(&p, &slot, argv[i], strlen(argv[i])));
        printf("\n");
        return 0;
    }
    printf("full=%d always=%d active=%d idle=%d settle=%d\n", p.full, p.always, p.active_ms, p.idle_ms, p.settle_ms);
    return 0;
}
