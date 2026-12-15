// attention_app.cpp - report actions waiting in the Apps list. Build with ./build.sh. IDs in res/Attention.xml.
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"
#include "nbte_attention.h"

namespace {

const unsigned kActAdd = 1911;
const unsigned kActClear = 1912;
const unsigned kActRefresh = 1913;
const unsigned kStateMain = 1920;
const unsigned kModelWaiting = 1931;
int g_count;

void refresh() {
    char reason[41], text[64];
    if (nbte_attention_read("Attention", &g_count, reason, sizeof reason)) {
        nbte::app()->updateModel(kModelWaiting, "Waiting: unavailable");
        return;
    }
    if (reason[0]) snprintf(text, sizeof text, "Waiting: %d (%s)", g_count, reason);
    else snprintf(text, sizeof text, "Waiting: %d", g_count);
    nbte::app()->updateModel(kModelWaiting, text);
}

void onShown(bool shown) {
    if (shown) refresh();
}

bool onAdd(const bmw::Parcel&) {
    if (nbte_attention_set("Attention", g_count + 1, "Example action")) nbte::log("Cannot save action");
    refresh();
    return true;
}

bool onClear(const bmw::Parcel&) {
    if (nbte_attention_clear("Attention")) nbte::log("Cannot clear actions");
    refresh();
    return true;
}

bool onRefresh(const bmw::Parcel&) {
    refresh();
    return true;
}

bool start(bmw::PluginApp* app) {
    nbte::onScreen(app, kStateMain, bmw::kHandlerShown, &onShown);
    nbte::onAction(app, kActAdd, &onAdd);
    nbte::onAction(app, kActClear, &onClear);
    nbte::onAction(app, kActRefresh, &onRefresh);
    return true;
}

} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 1960)
NBTE_PLUGIN("Attention", &start, 0)
