/* overlay_host.c - host test of nbte_overlay's parsers and LayerManagerControl command lines (no LayerManager).
 * Built and run by test_overlay.py; prints "ok" or the first failed check and exits 1.
 */
#include "nbte_overlay.h"
#include "qnxmini.h"

static int g_failed;
#define CHECK(cond) do { if (!(cond)) { printf("FAILED line %d: %s\n", __LINE__, #cond); g_failed = 1; } } while (0)

static const char LAYER[] =
    "layer 2147483648 (0x80000000)\n---\n- opacity:              1\n- visibility:           1\n"
    "- surface render order: 256(0x100), 300(0x12c), \n- on screen:            0(0x0) \n";
static const char SURFACE[] =
    "surface 256 (0x100)\n---\n- opacity:            1\n- visibility:         1\n- on layer:           2147483648(0x80000000)\n";

static void parsers(void) {
    char order[64];
    CHECK(nbte_overlay_parse_order(LAYER, order, sizeof order) == 2);
    CHECK(!strcmp(order, "256,300"));
    CHECK(nbte_overlay_parse_order("- surface render order: \n", order, sizeof order) == 0);
    CHECK(nbte_overlay_parse_order("nothing here", order, sizeof order) == -1);
    CHECK(nbte_overlay_parse_order(LAYER, order, 5) == -1);              /* too small: refused, not cut */
    CHECK(nbte_overlay_parse_visibility(SURFACE) == 1);
    CHECK(nbte_overlay_parse_visibility("- visibility:         0\n") == 0);
    CHECK(nbte_overlay_parse_visibility("error") == -1);
    CHECK(nbte_overlay_has_surface(SURFACE, 256));
    CHECK(!nbte_overlay_has_surface(SURFACE, 3420));
    CHECK(!nbte_overlay_has_surface("surface 3420 (0xd5c) not found\n", 3420));
    static const char HMI[] = "surface 256 (0x100)\n- original size:      x=1280, y=480\n"
                              "- destination region: x=160, y=30, w=1280, h=480\n";
    int v[4];
    CHECK(nbte_overlay_parse_numbers(HMI, "- original size:", v, 2) == 2 && v[0] == 1280 && v[1] == 480);
    CHECK(nbte_overlay_parse_numbers(HMI, "- destination region:", v, 4) == 4 && v[0] == 160 && v[1] == 30
          && v[2] == 1280 && v[3] == 480);
    CHECK(nbte_overlay_parse_numbers(SURFACE, "- original size:", v, 2) == -1);
}

static void commands(void) {
    NbteOverlay o;
    char out[600];
    memset(&o, 0, sizeof o);
    o.surface = 3420; o.w = 1440; o.h = 540; o.hmi_visible = 1; o.area_top = -1;
    snprintf(o.order, sizeof o.order, "256,300");
    CHECK(nbte_overlay_commands(&o, 1, out, sizeof out) == 0);
    CHECK(strstr(out, "set layer 0x80000000 render order 3420\n") != 0);
    CHECK(strstr(out, "set surface 256 visibility 0\n") != 0);
    CHECK(strstr(out, "set surface 3420 destination region 0 0 1440 540\n") != 0);
    o.dst[0] = 160; o.dst[1] = 30; o.dst[2] = 1280; o.dst[3] = 480;     /* where the HMI stands: ours goes there */
    CHECK(nbte_overlay_commands(&o, 1, out, sizeof out) == 0);
    CHECK(strstr(out, "set surface 3420 destination region 160 30 1280 480\n") != 0);
    memset(o.dst, 0, sizeof o.dst);
    /* the HMI is hidden only after our surface is the layer's one surface: the last line shows ours */
    CHECK(strstr(out, "render order 3420") < strstr(out, "set surface 256 visibility 0"));
    const char *last = "set surface 3420 visibility 1\n";
    CHECK(strlen(out) > strlen(last) && !strcmp(out + strlen(out) - strlen(last), last));
    CHECK(nbte_overlay_commands(&o, 0, out, sizeof out) == 0);
    CHECK(!strcmp(out, "set layer 0x80000000 render order 256,300\nset surface 256 visibility 1\n"
                       "set surface 3420 visibility 0\n"));
    CHECK(nbte_overlay_commands(&o, 1, out, 40) == -1);
}

/* area mode (NBT-218): the HMI stays, ours goes on top of it below the status bar */
static void area(void) {
    NbteOverlay o;
    char out[600];
    memset(&o, 0, sizeof o);
    o.surface = 3420; o.w = 1280; o.h = 400; o.area_top = 80; o.hmi_visible = 1;
    snprintf(o.order, sizeof o.order, "256");
    o.dst[0] = 160; o.dst[1] = 30; o.dst[2] = 1280; o.dst[3] = 480;
    CHECK(nbte_overlay_commands(&o, 1, out, sizeof out) == 0);
    CHECK(strstr(out, "set layer 0x80000000 render order 256,3420\n") != 0);
    CHECK(strstr(out, "set surface 256 visibility") == 0);              /* the HMI is never hidden */
    CHECK(strstr(out, "set surface 3420 destination region 160 110 1280 400\n") != 0);
    o.dst[2] = 1440; o.dst[3] = 540; o.dst[0] = 0; o.dst[1] = 0;      /* HMI scaled up: 80 of 480 -> 90 of 540 */
    CHECK(nbte_overlay_commands(&o, 1, out, sizeof out) == 0);
    CHECK(strstr(out, "set surface 3420 destination region 0 90 1440 450\n") != 0);
    memset(o.dst, 0, sizeof o.dst);                                   /* no region known: the window's own size */
    CHECK(nbte_overlay_commands(&o, 1, out, sizeof out) == 0);
    CHECK(strstr(out, "set surface 3420 destination region 0 80 1280 400\n") != 0);
    CHECK(strstr(out, "set surface 3420 source region 0 0 1280 400\n") != 0);
    CHECK(nbte_overlay_crop_top(&o, 56) == 0);                        /* a window 56 rows taller: its header cut */
    CHECK(nbte_overlay_commands(&o, 1, out, sizeof out) == 0);
    CHECK(strstr(out, "set surface 3420 source region 0 56 1280 400\n") != 0);
    CHECK(strstr(out, "set surface 3420 destination region 0 80 1280 400\n") != 0);
    CHECK(nbte_overlay_commands(&o, 0, out, sizeof out) == 0);       /* restore is the same as the whole-screen one */
    CHECK(!strcmp(out, "set layer 0x80000000 render order 256\nset surface 256 visibility 1\n"
                       "set surface 3420 visibility 0\n"));
    o.shown = 0;
    CHECK(nbte_overlay_set_visible(&o, 0) == -1);                     /* not shown yet: nothing to toggle */
    o.area_top = -1;
    CHECK(nbte_overlay_crop_top(&o, 56) == -1);                       /* whole-screen mode: no crop */
}

int main(void) {
    parsers();
    commands();
    area();
    if (!g_failed) printf("ok\n");
    return g_failed;
}
