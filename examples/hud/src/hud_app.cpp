// hud_app.cpp - Build with ./build.sh. Show a fixed 6WB HUD hint and poll hudsend on the app thread.
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"

namespace {
const unsigned kActShow = 2811;
const unsigned kActHide = 2812;
const unsigned kModelStatus = 2831;
nbte::Timer g_poll;
int g_pid = -1;
bool g_hidePending;
bool sendHint(bool show);

// PlayNav pn_nav.c (pn_show_args / pn_hide_args), right turn in 150 m.
// sdk/nbte/hudterm.py documents the payloads. sdk/nbte/nav.py defines the 6WB HUD handles and geometry.
char g_show[][96] = {
    "2:220:0020", "2:219:002000", "2:21b:002004",
    "2:21d:0020000003090035003f003500190047001900470010005600200047002f00470026004200260042003f",
    "2:20e:001f0020", "2:204:002001", "2:204:001f00", "2:204:001b01", "2:204:001c01",
    "2:210:001b000031003500300000", "2:210:001c00006d0000", "2:204:001701"
};
char g_hide[] = "2:204:001700";

int launch(char** args) {
    const char* roots[] = {"/var/opt/hmi/data/ID5/Plugins", "/opt/hmi/ID5/data/rw/Plugins",
                           "/fs/sda0/opt/hmi/ID5/data/rw/Plugins"};
    char path[160];
    for (const char* root : roots) {
        snprintf(path, sizeof path, "%s/Hud/hudsend", root);
        if (access(path, F_OK) != 0) continue;
        int sink = open("/dev/null", O_RDWR);
        if (sink < 0) return -1;
        int streams[] = {sink, sink, sink};
        qm_inheritance child = {};
        child.flags = QM_SPAWN_SETGROUP | QM_SPAWN_SETSIGDEF | QM_SPAWN_SETSIGMASK;
        child.pgroup = QM_SPAWN_NEWPGROUP;
        child.sigdefault[0] = child.sigdefault[1] = ~0ul;
        char libs[] = "LD_LIBRARY_PATH=/proc/boot:/lib:/usr/lib", stack[96];
        args[0] = path;
        char* environment[] = {libs, 0, 0};
        // Use the same network stack as the HMI.
        const char* sock = getenv("SOCK");
        if (sock && *sock) {
            snprintf(stack, sizeof stack, "SOCK=%s", sock);
            environment[1] = stack;
        }
        int pid = spawn(path, 3, streams, &child, args, environment);
        close(sink);
        return pid;
    }
    return -1;
}

void pollExit() {
    int status;
    int result = waitpid(g_pid, &status, QM_WNOHANG);
    if (result == 0 || (result < 0 && qm_errno == 4)) { // EINTR
        g_poll.start(nbte::app(), 100, &pollExit);
        return;
    }
    g_pid = -1;
    // HmiMain3D reaps its children itself, so waitpid usually ends with ECHILD (10): the child has finished,
    // but its exit code is gone. A plugin that needs the result must read it another way (a file, nbus).
    const char* text = (result < 0 && qm_errno == 10) ? "hudsend: finished" : "hudsend: wait failed";
    if (result > 0) {
        const char* labels[] = {"hudsend: 0 OK", "hudsend: 1 error answer", "hudsend: 2 setup failed",
                                "hudsend: 3 timeout"};
        unsigned code = (status >> 8) & 0xff;
        text = (status & 0x7f) ? "hudsend: interrupted" : code < 4 ? labels[code] : "hudsend: unknown exit";
    }
    nbte::app()->updateModel(kModelStatus, text);
    if (g_hidePending) {
        g_hidePending = false;
        sendHint(false);
    }
}

bool sendHint(bool show) {
    // Keep batches in order. Even if the screen closes, poll until the child is reaped.
    if (g_pid > 0) {
        if (!show) g_hidePending = true;
        return true;
    }
    char* args[sizeof g_show / sizeof g_show[0] + 2] = {};
    int next = 1;
    if (show) {
        for (auto& message : g_show) args[next++] = message;
    } else {
        args[next++] = g_hide;
    }
    g_pid = launch(args);
    nbte::app()->updateModel(kModelStatus, g_pid > 0 ? "hudsend: running" : "hudsend: launch failed");
    if (g_pid > 0) pollExit();
    return true;
}

bool start(bmw::PluginApp* app) {
    nbte::onAction(app, kActShow, [](const bmw::Parcel&) { return sendHint(true); });
    nbte::onAction(app, kActHide, [](const bmw::Parcel&) { return sendHint(false); });
    app->updateModel(kModelStatus, "hudsend: -");
    return true;
}

void finalize(bmw::PluginApp*) { g_poll.stop(); }
} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 2860)
NBTE_PLUGIN("Hud", &start, &finalize)
