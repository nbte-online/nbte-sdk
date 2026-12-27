// hud_app.cpp - Build with ./build.sh. Show a fixed 6WB HUD hint with hudsend (nbte_hudsend.hpp).
#include "nbte_hudsend.hpp"
#include "nbte_apps.hpp"

namespace {
const unsigned kActShow = 2811;
const unsigned kActHide = 2812;
const unsigned kModelStatus = 2831;
nbte::HudSend g_send;
bool g_hidePending;
bool sendHint(bool show);

// PlayNav pn_nav.c (pn_show_args / pn_hide_args), right turn in 150 m.
// sdk/nbte/hudterm.py documents the payloads. sdk/nbte/nav.py defines the 6WB HUD handles and geometry.
char g_show[][224] = {
    "2:220:0020", "2:219:002000", "2:21b:002004",
    ("2:21d:002000000317002f0041002f0026003000210031001c0033001800360015003a0013003f001200440011005000110050"
        "000a00630016005000210050001a0044001a0041001b003e001b003c001c003a001e00390020003900230038002600380041"),
    "2:20e:001f0020", "2:204:002001", "2:204:001f00", "2:204:001b01", "2:204:001c01",
    "2:210:001b000031003500300000", "2:210:001c00006d0000", "2:204:001701"
};
char g_hide[] = "2:204:001700";

void status(const char* text) {
    char line[64];
    snprintf(line, sizeof line, "hudsend: %s", text);
    nbte::app()->updateModel(kModelStatus, line);
}

void done(const char* result) {
    status(result);
    if (g_hidePending) {
        g_hidePending = false;
        sendHint(false);
    }
}

bool sendHint(bool show) {
    // Keep batches in order: Hide pressed while the arrow is still going out waits for it.
    if (g_send.busy()) {
        if (!show) g_hidePending = true;
        return true;
    }
    char* messages[nbte::HudSend::kMaxMessages];
    int count = 0;
    if (show) {
        for (auto& message : g_show) messages[count++] = message;
    } else {
        messages[count++] = g_hide;
    }
    status(g_send.start(messages, count, 0, &done) ? "running" : "launch failed");
    return true;
}

bool start(bmw::PluginApp* app) {
    nbte::onAction(app, kActShow, [](const bmw::Parcel&) { return sendHint(true); });
    nbte::onAction(app, kActHide, [](const bmw::Parcel&) { return sendHint(false); });
    status("-");
    return true;
}

void finalize(bmw::PluginApp*) { g_send.stop(); }
} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 2860)
NBTE_PLUGIN("Hud", &start, &finalize)
