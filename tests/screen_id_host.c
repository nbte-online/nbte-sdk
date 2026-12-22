/* screen_id_host.c - drives nbte_screen_id.c over a fake libscreen (tests/test_screen_id.py).
 * usage: screen_id_host SHIM.so FAKE.so   (NBTE_SCREEN_NEXT and NBTE_SURFACE_ID come from the test) */
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>

static int g_failed;
#define CHECK(x) do { if (!(x)) { printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #x); g_failed = 1; } } while (0)

int main(int argc, char **argv) {
    if (argc < 3) return 2;
    void *shim = dlopen(argv[1], RTLD_NOW | RTLD_LOCAL), *fake = dlopen(argv[2], RTLD_NOW | RTLD_LOCAL);
    if (!shim || !fake) { printf("dlopen: %s\n", dlerror()); return 2; }
    int (*create)(void **, void *, int) = 0, (*post)(void *, void *, int, const int *, int) = 0;
    int (*missing)(void *) = 0;
    *(void **)&create = dlsym(shim, "screen_create_window_type");
    *(void **)&post = dlsym(shim, "screen_post_window");
    *(void **)&missing = dlsym(shim, "screen_destroy_window");
    const char *last_id = dlsym(fake, "fake_last_id");
    const int *last_prop = dlsym(fake, "fake_last_prop");
    CHECK(create && post && missing && last_id && last_prop);
    if (g_failed) return 1;
    void *window = 0;
    CHECK(create(&window, 0, 0) == 0 && window);
    CHECK(!strcmp(last_id, "3421") && *last_prop == 20);   /* named with NBTE_SURFACE_ID as ID_STRING */
    CHECK(post(window, 0, 0, 0, 0) == 0);                  /* forwarded: the fake counts */
    CHECK(post(window, 0, 0, 0, 0) == -1);
    CHECK(missing(window) == -1);                          /* the fake has no destroy: -1, no crash */
    *(char *)last_id = 0;
    CHECK(create(&window, 0, 99) == -1 && last_id[0] == 0); /* a failed create is not named */
    if (!g_failed) printf("ok\n");
    return g_failed;
}
