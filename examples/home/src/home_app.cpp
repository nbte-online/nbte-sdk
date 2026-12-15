// home_app.cpp - SDK example: an own home screen, a grid of tiles drawn over the HMI, one per installed app.
//
// Two programs, the same split App Installer's own Home uses:
//   - this HMI plugin owns screen 20, whose only item is a list of blank rows (one per tile). The list takes the
//     knob: its selectAction reports the row, its action is the press. The plugin writes what to draw to
//     /dev/shmem/home.txt and opens the app of the pressed tile (nbte::openApp).
//   - home-qnx (src/home.c), started by the plugin from its own folder, draws the tiles in its own window in place
//     of the HMI (nbte_overlay) and draws again whenever the file changes.
// home.txt, written whole: "focus <row>", then one "tile <title>" line per tile; "hide" (an app opens: the HMI
// comes back) or "quit" (the screen was left: home-qnx ends) at the end.
// The tiles are the apps of the Apps list (apps_list=yes in their nbtapp.ini, nbte::listApps). Ids: res/Home.xml.
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"

namespace {

const unsigned kStateMain = 20;       // hmiState of the screen
const unsigned kModelRows = 32;       // raListModel: blank rows, one per tile
const unsigned kActPress = 21;        // raAction: the knob pressed
const unsigned kActSelect = 22;       // raAction: the list moved to a row
const char* const kModelPath = "/dev/shmem/home.txt";
const unsigned kMaxTiles = 24;

nbte::ListedApp g_tiles[kMaxTiles];
unsigned g_count;
int g_focus, g_renderer;

void writeModel(const char* last) {
    char text[2048];
    int n = snprintf(text, sizeof text, "focus %d\n", g_focus);
    for (unsigned i = 0; i < g_count && n < (int)sizeof text - 64; i++)
        n += snprintf(text + n, sizeof text - n, "tile %s\n", g_tiles[i].title);
    n += snprintf(text + n, sizeof text - n, "%s", last);
    int fd = open(kModelPath, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) return;
    write(fd, text, (size_t)n);
    close(fd);
}

/* The list gets one blank row per tile: the knob then stops at the first and the last tile by itself. */
void fillRows(bmw::PluginApp* app) {
    bmw::Map<unsigned, bmw::Variant> cells;
    bmw::DataTableBase table(&cells, 1);
    for (unsigned i = 0; i < g_count; i++) {
        bmw::Variant& v = cells[i];
        if (v.m_obj) delete v.m_obj;
        v.m_obj = new bmw::Variant::ObjectContainer< bmw::BasicString<char> >(bmw::BasicString<char>(" "));
    }
    app->updateModel(kModelRows, table);
}

/* home-qnx from this plugin's folder, without a shell (system() fails inside the HMI): stdio on /dev/null, own
 * process group, default signals. It ends itself on "quit" or when the HMI (its owner) is gone.
 * The emulator shows only the HMI's own surface; its wrapper <plugins>/_emu/sidecar-wrap.so (absent on a car), given
 * to the renderer as BDFS_SCREEN_LIB, shows the window there. */
int startRenderer() {
    char exe[200], owner[16], screenLib[240];
    if (!nbte::appLibrary("Home", exe, sizeof exe)) return 0;
    size_t folder = strlen(exe) - strlen("Home");   // ".../Plugins/Home/Home": the plugin; home-qnx lies beside it
    snprintf(exe + folder, sizeof exe - folder, "home-qnx");
    snprintf(screenLib, sizeof screenLib, "BDFS_SCREEN_LIB=%.*s_emu/sidecar-wrap.so", (int)(folder - 5), exe);
    snprintf(owner, sizeof owner, "%d", (int)getpid());
    int nullfd = open("/dev/null", O_RDWR);
    if (nullfd < 0) return 0;
    int fdmap[3] = {nullfd, nullfd, nullfd};
    struct qm_inheritance inh;
    memset(&inh, 0, sizeof inh);
    inh.flags = QM_SPAWN_SETGROUP | QM_SPAWN_SETSIGDEF | QM_SPAWN_SETSIGMASK;
    inh.pgroup = QM_SPAWN_NEWPGROUP;
    inh.sigdefault[0] = inh.sigdefault[1] = ~0ul;
    char arg0[] = "home-qnx", arg1[] = "--owner";
    char* argv[] = {arg0, arg1, owner, 0};
    char env0[] = "PATH=/proc/boot:/bin:/usr/bin:/sbin:/usr/sbin";
    char env1[] = "LD_LIBRARY_PATH=/proc/boot:/lib:/usr/lib";
    char* envp[] = {env0, env1, access(screenLib + 16, F_OK) == 0 ? screenLib : 0, 0};
    int pid = spawn(exe, 3, fdmap, &inh, argv, envp);
    close(nullfd);
    nbte::log("renderer %s -> %d", exe, pid);
    return pid > 0 ? pid : 0;
}

void onShown(bool shown) {
    if (!shown) { writeModel("quit\n"); g_renderer = 0; return; }
    g_count = 0;
    nbte::ListedApp all[kMaxTiles];
    for (unsigned i = 0, n = nbte::listApps(all, kMaxTiles); i < n; i++)
        if (strcmp(all[i].plugin, "Home")) g_tiles[g_count++] = all[i];   // every app but this one
    g_focus = 0;
    fillRows(nbte::app());
    writeModel("");
    if (!g_renderer || kill(g_renderer, 0) != 0) g_renderer = startRenderer();
    nbte::log("home: %u tiles", g_count);
}

/* selectAction: the action id, then the row as a big-endian int32 at the end of the parcel. */
bool onSelect(const bmw::Parcel& p) {
    const unsigned char* d = p.getRawData();
    const unsigned n = p.size();
    if (!d || n < 6) return true;
    int row = (int)((unsigned)d[n - 4] << 24 | (unsigned)d[n - 3] << 16 | (unsigned)d[n - 2] << 8 | d[n - 1]);
    if (row >= 0 && row < (int)g_count && row != g_focus) { g_focus = row; writeModel(""); }
    return true;
}

bool onPress(const bmw::Parcel&) {
    if (g_focus >= (int)g_count) return true;
    writeModel("hide\n");                         // the HMI comes back before the app's screen opens
    bool ok = nbte::openApp(g_tiles[g_focus].plugin);
    nbte::log("open %s -> %d", g_tiles[g_focus].plugin, (int)ok);
    if (!ok) writeModel("");
    return true;
}

bool start(bmw::PluginApp* app) {
    nbte::onScreen(app, kStateMain, bmw::kHandlerShown, &onShown);
    nbte::onAction(app, kActSelect, &onSelect);
    nbte::onAction(app, kActPress, &onPress);
    return true;
}

void finalize(bmw::PluginApp*) { writeModel("quit\n"); }

} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 60)   // the Apps list opens screen 20 through <focusEvent id="60">
NBTE_PLUGIN("Home", &start, &finalize)
