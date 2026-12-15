/* home.c - SDK example, the renderer of the Home example (home-qnx): a grid of tiles in its own QNX Screen window,
 * shown in place of the HMI through nbte_overlay.
 *
 *   home-qnx --owner PID
 *
 * Draws /dev/shmem/home.txt (written by the plugin, src/home_app.cpp: "focus N", "tile <title>" lines, "hide",
 * "quit") and draws again when its bytes change. "hide" gives the HMI back, "quit" ends the process, and so does
 * the owner (the HMI process) going away; the overlay's guard gives the HMI back if this process dies any other way.
 * The HMI keeps the knob meanwhile: the plugin turns it into the focus line. The font is the unit's own UI font,
 * read at start (nothing of it is shipped); without it the SDK's bitmap font is used.
 * The layout (draw_home) has no I/O, so a host build can draw it into a PNG.
 */
#include "qnxmini.h"
#include "nbte_draw.h"
#include "nbte_overlay.h"
#include "nbte_screen.h"
#include "nbte_ttf.h"

#define MODEL_PATH "/dev/shmem/home.txt"
#define MODEL_MAX 2048
#define TILES_MAX 24
#define COLUMNS 4
#define ROWS 2

static const char *const FONTS[] = {
    "/opt/hmi/ID5/data/ro/common/font/BMWTARG.ttf",
    "/fs/sda0/opt/hmi/ID5/data/ro/common/font/BMWTARG.ttf",
};

typedef struct {
    int focus, count, hide, quit;
    char title[TILES_MAX][48];
} HomeModel;

static int read_file(const char *path, char *buf, int cap) {
    int fd = open(path, O_RDONLY), n = 0, r;
    if (fd < 0) return -1;
    while (n < cap - 1 && (r = (int)read(fd, buf + n, (size_t)(cap - 1 - n))) > 0) n += r;
    close(fd);
    buf[n] = 0;
    return n;
}

static void parse_model(HomeModel *m, const char *text) {
    memset(m, 0, sizeof *m);
    for (const char *p = text; *p;) {
        const char *end = p;
        while (*end && *end != '\n') end++;
        int len = (int)(end - p);
        if (!strncmp(p, "focus ", 6)) m->focus = (int)strtol(p + 6, 0, 10);
        else if (!strncmp(p, "tile ", 5) && m->count < TILES_MAX) {
            int n = len - 5 < 47 ? len - 5 : 47;
            memcpy(m->title[m->count], p + 5, (size_t)n);
            m->title[m->count++][n] = 0;
        } else if (len == 4 && !strncmp(p, "hide", 4)) m->hide = 1;
        else if (len == 4 && !strncmp(p, "quit", 4)) m->quit = 1;
        p = *end ? end + 1 : end;
    }
}

static void draw_text(NbteCanvas *c, NbteFont *font, int cx, int y, const char *text, int size, NbteColor color) {
    if (font) {
        nbte_ttf_text(c, font, cx - nbte_ttf_width(font, text, size) / 2, y, text, size, color);
        return;
    }
    nbte_text(c, cx - nbte_text_width(text, 3) / 2, y - 21, text, 3, color);
}

/* The page of COLUMNS x ROWS tiles that holds the focused one; the focused tile has a light frame. */
static void draw_home(NbteCanvas *c, NbteFont *font, const HomeModel *m) {
    const int per_page = COLUMNS * ROWS, top = c->h * 70 / 540, gap = c->w / 90;
    const int tile_w = (c->w - gap * (COLUMNS + 1)) / COLUMNS, tile_h = (c->h - top - gap * (ROWS + 1)) / ROWS;
    nbte_clear(c, NBTE_RGB(8, 10, 14));
    char header[32];
    snprintf(header, sizeof header, "Home  %d / %d", m->count ? m->focus + 1 : 0, m->count);
    draw_text(c, font, c->w / 2, top * 3 / 4, header, top / 2, NBTE_RGB(150, 160, 175));
    if (!m->count) draw_text(c, font, c->w / 2, c->h / 2, "No apps in the Apps list", top / 2, NBTE_RGB(220, 225, 230));
    int first = m->focus / per_page * per_page;
    for (int i = first; i < m->count && i < first + per_page; i++) {
        int x = gap + (i - first) % COLUMNS * (tile_w + gap), y = top + gap + (i - first) / COLUMNS * (tile_h + gap);
        if (i == m->focus) nbte_fill_round_rect(c, x - 4, y - 4, tile_w + 8, tile_h + 8, 22, NBTE_RGB(210, 220, 235));
        nbte_fill_round_rect(c, x, y, tile_w, tile_h, 18, NBTE_RGB(38, 44, 54));
        nbte_disc(c, x + tile_w / 2, y + tile_h * 2 / 5, tile_h / 5, NBTE_RGB(70, 120, 190));
        draw_text(c, font, x + tile_w / 2, y + tile_h * 5 / 6, m->title[i], tile_h / 7, NBTE_RGB(235, 238, 242));
    }
}

static int load_font(NbteFont *font) {
    for (unsigned i = 0; i < sizeof FONTS / sizeof FONTS[0]; i++) {
        int fd = open(FONTS[i], O_RDONLY);
        if (fd < 0) continue;
        off_t len = lseek(fd, 0, 2);
        lseek(fd, 0, 0);
        uint8_t *data = len > 0 ? malloc((size_t)len) : 0, *cache = malloc(1 << 20);
        int n = 0, r;
        while (data && n < len && (r = (int)read(fd, data + n, (size_t)(len - n))) > 0) n += r;
        close(fd);
        if (data && cache && n == len && nbte_ttf_init(font, data, (uint32_t)len, cache, 1 << 20) == 0) return 0;
        free(data);
        free(cache);
    }
    return -1;
}

static volatile int g_stop;
static void on_term(int sig) { (void)sig; g_stop = 1; }

/* shows the window in place of the HMI or gives the HMI back; a failed show leaves the HMI as it was */
static void set_shown(NbteScreen *screen, NbteOverlay *overlay, int ready, int on) {
    nbte_screen_visible(screen, on);
    if (!ready) return;
    if (on) nbte_overlay_show(overlay);
    else nbte_overlay_restore(overlay);
}

int main(int argc, char **argv) {
    if (nbte_overlay_guard_main(argc, argv)) return 0;
    /* only the plugin starts it; any other call ("stop", which the installer sends to every *-qnx before an update)
     * has nothing to do: the plugin's "quit" or its own end stops a running renderer */
    int owner = argc > 2 && !strcmp(argv[1], "--owner") ? (int)strtol(argv[2], 0, 10) : 0;
    if (owner <= 0) { printf("usage: home-qnx --owner PID\n"); return 2; }
    static NbteFont font;
    static NbteScreen screen;
    static NbteOverlay overlay;
    static HomeModel model;
    static char text[MODEL_MAX], last[MODEL_MAX];
    if (nbte_screen_open_as(&screen, 1440, 540, 0, 0, NBTE_OVERLAY_SURFACE)) return 1;
    int ready = nbte_overlay_open(&overlay, NBTE_OVERLAY_SURFACE, 1440, 540, argv[0]) == 0;
    signal(15, on_term);
    NbteFont *fp = load_font(&font) == 0 ? &font : 0;
    for (int first = 1; !g_stop && kill(owner, 0) == 0; usleep(20000)) {
        if (read_file(MODEL_PATH, text, MODEL_MAX) < 0) text[0] = 0;
        if (!first && !strcmp(text, last)) continue;
        memcpy(last, text, sizeof text);
        parse_model(&model, text);
        if (model.quit) break;
        draw_home(&screen.canvas, fp, &model);
        nbte_screen_present(&screen);
        if (first || model.hide == screen.visible) set_shown(&screen, &overlay, ready, !model.hide);
        first = 0;
    }
    set_shown(&screen, &overlay, ready, 0);
    return 0;
}
