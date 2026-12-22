/* Host check of nbte_video.c: argv[1] is a fake mmecli (writes its stdin to argv[2]), argv[3] a scratch folder.
 * Prints "ok" or the first failure. */
#include "nbte_video.h"

#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

#define CHECK(cond) do { if (!(cond)) { printf("fail line %d: %s\n", __LINE__, #cond); return 1; } } while (0)

static void put32(uint8_t *p, uint32_t v) { p[0] = v >> 24, p[1] = v >> 16, p[2] = v >> 8, p[3] = v; }

/* A tiny MP4 head: ftyp then moov/mvhd version 0, timescale 1000, duration 2500 (2.5 s). */
static size_t make_mp4(uint8_t *b)
{
    memset(b, 0, 128);
    put32(b, 16), memcpy(b + 4, "ftypisom", 8);
    put32(b + 16, 8 + 108), memcpy(b + 20, "moov", 4);
    put32(b + 24, 108), memcpy(b + 28, "mvhd", 4);
    put32(b + 32 + 12, 1000), put32(b + 32 + 16, 2500);
    return 140;
}

static int check_frame(NbteVideo *v, const char *dir)
{
    char path[512];
    uint32_t header[16] = {0x4d485356, 4, 2, 2, 8, 9, 16, 1, 1, 2, 2};
    uint8_t pixels[16] = {0x10, 0x20, 0x30, 0, 0x10, 0x20, 0x30, 0, 0x10, 0x20, 0x30, 0, 0x10, 0x20, 0x30, 0};
    snprintf(path, sizeof path, "%s/video.raw", dir);
    int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    CHECK(fd >= 0 && write(fd, header, 64) == 64 && write(fd, pixels, 16) == 16);
    close(fd);
    v->raw = strdup(path);
    static uint8_t canvas_px[8 * 4 * 4];
    NbteCanvas canvas;
    nbte_canvas_init(&canvas, canvas_px, 8, 4, 32);
    CHECK(nbte_video_frame(v, &canvas, 0, 0, 8, 4) == 1);
    /* a 2x2 square fitted into 8x4: 4x4 in the middle, black on both sides */
    CHECK(canvas_px[0] == 0 && canvas_px[3] == 255);
    const uint8_t *mid = canvas_px + 1 * 32 + 3 * 4;
    CHECK(mid[0] == 0x30 && mid[1] == 0x20 && mid[2] == 0x10 && mid[3] == 255);
    header[1] = 5;   /* odd: the shim is writing, nothing drawn */
    fd = open(path, O_WRONLY);
    CHECK(fd >= 0 && write(fd, header, 64) == 64);
    close(fd);
    CHECK(nbte_video_frame(v, &canvas, 0, 0, 8, 4) == 0);
    return 0;
}

int main(int argc, char **argv)
{
    uint8_t mp4[256];
    char clip[512];
    if (argc < 4) return 2;
    size_t n = make_mp4(mp4);
    CHECK(nbte_mp4_duration(mp4, n) > 2.49 && nbte_mp4_duration(mp4, n) < 2.51);
    CHECK(nbte_mp4_duration(mp4, 20) == 0);
    snprintf(clip, sizeof clip, "%s/clip.mp4", argv[3]);
    int fd = open(clip, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    CHECK(fd >= 0 && write(fd, mp4, n) == (ssize_t)n);
    close(fd);

    NbteVideo v;
    nbte_video_init(&v);
    v.mmecli = argv[1];
    nbte_video_tick(&v, 1000);
    CHECK(nbte_video_play(&v, clip, 0, 1) == 0);
    CHECK(v.duration > 2.4);
    nbte_video_tick(&v, 2000);
    CHECK(nbte_video_time(&v) > 0.99 && nbte_video_time(&v) < 1.01);
    nbte_video_pause(&v);
    nbte_video_tick(&v, 5000);
    CHECK(nbte_video_time(&v) > 0.99 && nbte_video_time(&v) < 1.01);
    nbte_video_resume(&v);
    nbte_video_tick(&v, 6600);   /* 2.6 s: past the end, looping starts again */
    CHECK(v.playing && nbte_video_time(&v) < 0.01);
    v.loop = 0;
    nbte_video_seek(&v, 2.0);
    CHECK(nbte_video_tick(&v, 7200) == 1 && !v.playing);
    if (check_frame(&v, argv[3])) return 1;
    nbte_video_stop(&v);
    close(v.mme);
    printf("ok\n");
    return 0;
}
