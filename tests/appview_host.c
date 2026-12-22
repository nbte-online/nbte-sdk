/* appview_host.c - host test of nbte_appview's run file parser and window size (no LayerManager, no window).
 * Built and run by test_appview.py; prints "ok" or the first failed check and exits 1.
 */
#include "nbte_appview.h"
#include "qnxmini.h"

static int g_failed;
#define CHECK(cond) do { if (!(cond)) { printf("FAILED line %d: %s\n", __LINE__, #cond); g_failed = 1; } } while (0)

int main(void) {
    int w, h, top;
    CHECK(nbte_appview_parse("focus 1\n") == 1);
    CHECK(nbte_appview_parse("focus 0\n") == 0);
    CHECK(nbte_appview_parse("page 2\nfocus 1\n") == 1);            /* a line of its own, anywhere */
    CHECK(nbte_appview_parse("nofocus 1\n") == -1);
    CHECK(nbte_appview_parse("focus ") == -1);                      /* half written */
    CHECK(nbte_appview_parse("") == -1);
    nbte_appview_size(1440, 540, NBTE_APPVIEW_TOP, &w, &h, &top);
    CHECK(w == 1440 && top == 64 && h == 476);
    nbte_appview_size(1280, 480, NBTE_APPVIEW_TOP, &w, &h, &top);   /* the 8.8" HMI: the bar scales with it */
    CHECK(w == 1280 && top == 57 && h == 423);
    nbte_appview_size(0, 0, 64, &w, &h, &top);
    CHECK(top == 64);
    if (!g_failed) printf("ok\n");
    return g_failed;
}
