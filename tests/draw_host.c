/* draw_host.c - host CLI around nbte_draw for the unit tests and timing.
 *
 *   draw_host gauge   OUT.png W H VALUE [stored]   render a demo gauge (VALUE 0..100)
 *   draw_host pattern OUT.png [stored]             64x32 fixture with known pixels (see test_draw.py)
 *   draw_host bench   W H ITER                     encode timing: "<mode> <ms per encode> <bytes>" per mode
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "../nbte/c/nbte_draw.h"

typedef struct {
    NbteCanvas c;
    uint8_t *pixels, *png, *work;
    size_t cap, work_size;
} Surface;

static void surface_open(Surface *s, int w, int h) {
    s->pixels = calloc((size_t)w * (size_t)h, 4);
    s->cap = nbte_png_max_size(w, h);
    s->png = malloc(s->cap);
    s->work_size = nbte_png_work_size(w);
    s->work = malloc(s->work_size);
    if (!s->pixels || !s->png || !s->work) {
        fprintf(stderr, "out of memory\n");
        exit(1);
    }
    nbte_canvas_init(&s->c, s->pixels, w, h, 4 * w);
}

static size_t surface_encode(Surface *s, int stored) {
    return nbte_png_encode(&s->c, s->png, s->cap, stored ? NULL : s->work, stored ? 0 : s->work_size);
}

static int surface_save(Surface *s, const char *path, int stored) {
    size_t n = surface_encode(s, stored);
    FILE *f = fopen(path, "wb");
    if (!n || !f || fwrite(s->png, 1, n, f) != n) {
        fprintf(stderr, "cannot write %s\n", path);
        return 1;
    }
    fclose(f);
    printf("%zu\n", n);
    return 0;
}

/* 270-degree gauge: start at 135 (lower left), clockwise through the top to 405 (lower right). */
static void draw_gauge(NbteCanvas *c, int value) {
    int w = c->w, h = c->h, cx = w / 2, cy = h / 2 + h / 12;
    int r = (h < w ? h : w) * 42 / 100, thick = r / 7;
    int a0 = 1350, sweep = 2700, av = a0 + sweep * value / 100;
    nbte_clear(c, NBTE_RGBA(0, 0, 0, 0));
    nbte_fill_round_rect(c, 2, 2, w - 4, h - 4, h / 10, NBTE_RGBA(16, 20, 28, 220));
    nbte_arc(c, cx, cy, r, r - thick, a0, a0 + sweep, NBTE_RGB(52, 58, 70));
    if (value > 0) nbte_arc(c, cx, cy, r, r - thick, a0, av, NBTE_RGB(0, 150, 255));
    if (value > 80) nbte_arc(c, cx, cy, r, r - thick, a0 + sweep * 80 / 100, av, NBTE_RGB(230, 40, 40));
    for (int i = 0; i <= 10; i++)
        nbte_needle(c, cx, cy, r - thick - r / 8, r - thick - 3, a0 + sweep * i / 10, i % 5 ? 1 : 2,
                    NBTE_RGB(200, 205, 215));
    nbte_needle(c, cx, cy, 0, r - thick / 2, av, 3, NBTE_RGB(255, 120, 0));
    nbte_disc(c, cx, cy, thick / 2 + 2, NBTE_RGB(230, 230, 235));
    char text[16];
    snprintf(text, sizeof text, "%d\xC2\xB0", value);
    int scale = r / 18 > 1 ? r / 18 : 1;
    nbte_text(c, cx - nbte_text_width(text, scale) / 2, cy + r / 3, text, scale, NBTE_RGB(255, 255, 255));
    nbte_text(c, 8, 8, "OIL TEMP", scale > 1 ? scale / 2 : 1, NBTE_RGB(160, 170, 185));
}

/* Fixture checked pixel by pixel in test_draw.py. */
static void draw_pattern(NbteCanvas *c) {
    nbte_clear(c, NBTE_RGBA(0, 0, 0, 0));
    nbte_fill_rect(c, 0, 0, 8, 8, NBTE_RGB(255, 0, 0));                 /* opaque red block */
    nbte_fill_rect(c, 4, 4, 8, 8, NBTE_RGBA(0, 0, 255, 128));           /* half blue over red and over clear */
    nbte_disc(c, 24, 16, 6, NBTE_RGB(0, 255, 0));                       /* green disc, centre (23.5..24.5) */
    nbte_line(c, 34, 2, 62, 2, 2, NBTE_RGB(255, 255, 255));             /* horizontal white line, rows 1..2 */
    nbte_text(c, 34, 8, "8", 2, NBTE_RGB(255, 255, 0));                 /* yellow digit, 10x14 cell */
    nbte_arc(c, 50, 22, 9, 5, 0, 900, NBTE_RGB(0, 255, 255));           /* cyan quarter: lower right of centre */
}

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

int main(int argc, char **argv) {
    Surface s;
    if (argc >= 6 && !strcmp(argv[1], "gauge")) {
        surface_open(&s, atoi(argv[3]), atoi(argv[4]));
        draw_gauge(&s.c, atoi(argv[5]));
        return surface_save(&s, argv[2], argc > 6 && !strcmp(argv[6], "stored"));
    }
    if (argc >= 3 && !strcmp(argv[1], "pattern")) {
        surface_open(&s, 64, 32);
        draw_pattern(&s.c);
        return surface_save(&s, argv[2], argc > 3 && !strcmp(argv[3], "stored"));
    }
    if (argc >= 5 && !strcmp(argv[1], "bench")) {
        int iter = atoi(argv[4]);
        surface_open(&s, atoi(argv[2]), atoi(argv[3]));
        double t = now_ms();
        for (int i = 0; i < iter; i++) draw_gauge(&s.c, i % 101);
        printf("draw %.3f\n", (now_ms() - t) / iter);
        draw_gauge(&s.c, 72);
        for (int stored = 1; stored >= 0; stored--) {
            size_t n = 0;
            t = now_ms();
            for (int i = 0; i < iter; i++) n = surface_encode(&s, stored);
            printf("%s %.3f %zu\n", stored ? "stored" : "deflate", (now_ms() - t) / iter, n);
        }
        return 0;
    }
    fprintf(stderr, "usage: draw_host gauge OUT W H VALUE [stored] | pattern OUT [stored] | bench W H ITER\n");
    return 2;
}
