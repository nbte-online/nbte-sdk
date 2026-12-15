// bus_app.cpp - Build with ./build.sh. IDs match res/Bus.xml.
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"
#include "bus_example.h"

namespace {
const unsigned kStateMain = 1820;
const unsigned kActAdd = 1811;
const unsigned kModelReply = 1831;
const unsigned kModelCounter = 1832;
const int kTimeoutMs = 30;
nbte::Timer g_tick;

void ensureDaemon() {
    char body[128];
    int n = nbus_call(BUS_LOOPBACK, BUS_PORT, "ping", "{}", body, sizeof body, kTimeoutMs);
    if (n != NBUS_ERR_SOCKET) return;  // A slow listener already owns the port.

    const char* roots[] = {"/var/opt/hmi/data/ID5/Plugins", "/opt/hmi/ID5/data/rw/Plugins",
                           "/fs/sda0/opt/hmi/ID5/data/rw/Plugins"};
    char path[160];
    for (const char* root : roots) {
        snprintf(path, sizeof path, "%s/Bus/busd", root);
        if (access(path, F_OK) != 0) continue;
        int sink = open("/dev/null", O_RDWR);
        if (sink < 0) return;
        int streams[] = {sink, sink, sink};
        qm_inheritance child = {};
        child.flags = QM_SPAWN_SETGROUP | QM_SPAWN_SETSIGDEF | QM_SPAWN_SETSIGMASK;
        child.pgroup = QM_SPAWN_NEWPGROUP;
        child.sigdefault[0] = child.sigdefault[1] = ~0ul;
        char libs[] = "LD_LIBRARY_PATH=/proc/boot:/lib:/usr/lib", stack[96];
        char* args[] = {path, 0};
        char* environment[] = {libs, 0, 0};
        // The daemon must listen on the HMI's own network stack (SOCK=/idrive), or calls from here cannot reach it.
        const char* sock = getenv("SOCK");
        if (sock && *sock) {
            snprintf(stack, sizeof stack, "SOCK=%s", sock);
            environment[1] = stack;
        }
        int pid = spawn(path, 3, streams, &child, args, environment);
        close(sink);
        nbte::log("busd spawn returned %d", pid);
        return;
    }
    nbte::log("busd missing");
}

bool onAdd(const bmw::Parcel&) {
    char body[128], text[160], error[96];
    int n = nbus_call(BUS_LOOPBACK, BUS_PORT, "add", "{\"a\":2,\"b\":3}", body, sizeof body - 1, kTimeoutMs);
    if (n < 0) {
        snprintf(text, sizeof text, "Error: nbus %d", n);
    } else {
        body[n] = 0;
        long result;
        if (nbus_reply_ok(body, n) && nbus_json_long(body, "r", &result))
            snprintf(text, sizeof text, "Reply: %ld", result);
        else
            snprintf(text, sizeof text, "Error: %s",
                     nbus_json_str(body, "e", error, sizeof error) ? error : "Bad reply");
    }
    nbte::app()->updateModel(kModelReply, text);
    return true;
}

void tick() {
    char path[200], body[128], text[64] = "Daemon counter: -";
    nbus_cap_path(path, sizeof path, BUS_CAP);
    int n = nbus_state_read(path, body, sizeof body - 1);
    if (n > 0) {
        body[n] = 0;
        long counter, timestamp;
        if (nbus_json_long(body, "ts", &timestamp) && timestamp >= time(0) - 3 &&
            nbus_json_long(body, "counter", &counter))
            snprintf(text, sizeof text, "Daemon counter: %ld", counter);
    }
    nbte::app()->updateModel(kModelCounter, text);
    g_tick.start(nbte::app(), 1000, &tick);
}

void onShown(bool shown) {
    g_tick.stop();
    if (!shown) return;
    ensureDaemon();
    tick();
}

bool start(bmw::PluginApp* app) {
    nbte::onAction(app, kActAdd, &onAdd);
    nbte::onScreen(app, kStateMain, bmw::kHandlerShown, &onShown);
    app->updateModel(kModelReply, "Reply: -");
    return true;
}

void finalize(bmw::PluginApp*) { g_tick.stop(); }
} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 1860)
NBTE_PLUGIN("Bus", &start, &finalize)
