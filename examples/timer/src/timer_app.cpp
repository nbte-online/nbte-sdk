// timer_app.cpp - SDK example: a timer that runs only while its screen is on. The screen shows how many seconds it
// has been open; the count stops when the screen is left and starts again from zero when it is opened again.
// Shows nbte::Timer (work on the app thread later) and nbte::onScreen (shown / hidden). Ids: res/Timer.xml.
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"

namespace {

const unsigned kStateMain = 20;       // hmiState of the screen
const unsigned kModelText = 31;       // raDataModel shown by the label
const unsigned kTickMs = 1000;
nbte::Timer g_tick;
unsigned g_seconds;

void showSeconds() {
    char text[48];
    snprintf(text, sizeof text, "Open for %u s", g_seconds);
    nbte::app()->updateModel(kModelText, text);
}

void tick() {
    g_seconds++;
    showSeconds();
    g_tick.start(nbte::app(), kTickMs, &tick);    // one call per start: start again to repeat
}

void onShown(bool shown) {
    nbte::log("screen %s", shown ? "shown" : "hidden");
    if (!shown) { g_tick.stop(); return; }
    g_seconds = 0;
    showSeconds();
    g_tick.start(nbte::app(), kTickMs, &tick);
}

bool start(bmw::PluginApp* app) {
    nbte::onScreen(app, kStateMain, bmw::kHandlerShown, &onShown);
    return true;
}

void finalize(bmw::PluginApp*) { g_tick.stop(); }

} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 60)   // the Apps list opens screen 20 through <focusEvent id="60">
NBTE_PLUGIN("Timer", &start, &finalize)
