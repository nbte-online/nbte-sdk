/* screen_id_fake.c - a stand-in libscreen for tests/test_screen_id.py: makes windows and records ID_STRING.
 * build: cc -shared -fPIC screen_id_fake.c -o libfake.so */
#include <string.h>

static int g_window;
char fake_last_id[32];
int fake_last_prop = -1, fake_posts;

int screen_create_window_type(void **window, void *context, int type) {
    (void)context;
    if (type == 99) return -1;                      /* the test's failing call: no name expected */
    *window = &g_window;
    return 0;
}

int screen_set_window_property_cv(void *window, int prop, int len, const char *value) {
    if (window != &g_window || len < 0 || len >= (int)sizeof fake_last_id) return -1;
    fake_last_prop = prop;
    memcpy(fake_last_id, value, (size_t)len);
    fake_last_id[len] = 0;
    return 0;
}

int screen_post_window(void *window, void *buffer, int count, const int *dirty, int flags) {
    (void)window, (void)buffer, (void)count, (void)dirty, (void)flags;
    return ++fake_posts == 1 ? 0 : -1;
}
