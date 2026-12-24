// clusterlist_app.cpp - Build with ./build.sh. A list inside the 6WB rev counter: rows from nbte_kilist.h, sent by
// hudsend, which hosts the FBlock the cluster listens to (nbte_hudsend.hpp).
#include "nbte_hudsend.hpp"
#include "nbte_apps.hpp"
#include "nbte_kilist.h"

namespace {
const unsigned kActNext = 2911;
const unsigned kActHide = 2912;
const unsigned kModelStatus = 2931;
const char* const kItems[] = {"Coffee", "Fuel", "Car wash", "Home", "Garage"};
const int kCount = sizeof kItems / sizeof kItems[0];
nbte::HudSend g_send;
char g_args[NBTE_KILIST_ARGS][NBTE_KILIST_ARG_BYTES];
int g_current = -1;                                   // -1: the dials are back
bool g_hidePending;

void status(const char* text) {
    char line[64];
    snprintf(line, sizeof line, "%s: %s", g_current < 0 ? "Hidden" : kItems[g_current], text);
    nbte::app()->updateModel(kModelStatus, line);
}

void sendList();

void done(const char* result) {
    status(result);
    if (g_hidePending) {
        g_hidePending = false;
        g_current = -1;
        sendList();
    }
}

// The cluster draws three rows, so the plugin scrolls: the current row stays in the middle where it can.
void sendList() {
    nbte_kilist list = {};
    char title[16];
    if (g_current >= 0) {
        int first = g_current - 1;
        if (first > kCount - NBTE_KILIST_ROWS) first = kCount - NBTE_KILIST_ROWS;
        if (first < 0) first = 0;
        for (int i = 0; i < NBTE_KILIST_ROWS; i++) list.rows[i] = kItems[first + i];
        snprintf(title, sizeof title, "%d/%d", g_current + 1, kCount);
        list.title = title;
        list.cursor = g_current - first + 1;
        list.view = NBTE_KILIST_LIST;
        list.level = NBTE_KILIST_NO_LEVEL;
    }
    list.line = 4;
    nbte_kilist_args(&list, g_args);
    char* messages[] = {g_args[0], g_args[1], g_args[2]};
    status(g_send.start(messages, NBTE_KILIST_ARGS, NBTE_KILIST_HOST, &done) ? "sending" : "launch failed");
}

bool start(bmw::PluginApp* app) {
    nbte::onAction(app, kActNext, [](const bmw::Parcel&) {
        if (g_send.busy()) return true;               // one batch at a time; press again
        g_current = (g_current + 1) % kCount;
        sendList();
        return true;
    });
    nbte::onAction(app, kActHide, [](const bmw::Parcel&) {
        g_hidePending = g_send.busy();
        if (g_hidePending) return true;
        g_current = -1;
        sendList();
        return true;
    });
    app->updateModel(kModelStatus, "Hidden");
    return true;
}

void finalize(bmw::PluginApp*) { g_send.stop(); }
} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 2960)
NBTE_PLUGIN("ClusterList", &start, &finalize)
