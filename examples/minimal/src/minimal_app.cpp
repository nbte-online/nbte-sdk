// minimal_app.cpp - the smallest useful HMI plugin: a "Minimal" row in My Vehicle > Apps opens a screen with a text
// and a button that counts presses. Ids are shared with res/Minimal.xml. Build: ./build.sh; install: copy the staged
// folder like any plugin (installer or nbte dev). Everything repeated by every plugin lives in nbte_plugin.hpp.
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"

namespace {

const unsigned kActPress = 21;        // raAction of the button
const unsigned kModelText = 31;       // raDataModel shown by the label
unsigned g_presses;

bool onPress(const bmw::Parcel&) {
    char text[64];
    g_presses++;
    snprintf(text, sizeof text, "Pressed %u time%s", g_presses, g_presses == 1 ? "" : "s");
    nbte::app()->updateModel(kModelText, text);
    nbte::log("press %u", g_presses);
    return true;
}

bool start(bmw::PluginApp* app) {
    nbte::onAction(app, kActPress, &onPress);
    app->updateModel(kModelText, "Hello from Minimal");
    return true;
}

} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 60)   // the Apps list opens screen 20 through <focusEvent id="60">
NBTE_PLUGIN("Minimal", &start, 0)
