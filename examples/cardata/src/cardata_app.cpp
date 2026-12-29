// cardata_app.cpp - Build with ./build.sh. Model and screen IDs match res/CarData.xml.
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"
#include "nbte_drive_cds.hpp"
#include "nbte_gps_cds.hpp"

namespace {

const unsigned kStateMain = 16220;
const unsigned kModelMode = 16231;
const unsigned kModelSpeed = 16232;
const unsigned kModelHeading = 16233;
const unsigned kModelFix = 16234;
const long kMaxAgeSeconds = 120;  // Allow two one-minute publisher intervals.
nbte::Timer g_tick;

void refresh() {
    nbte::drive::refresh();
    nbte::gps::refresh();

    char text[48];
    int mode = nbte_drive_read(kMaxAgeSeconds);
    if (mode == NBTE_DRIVE_NONE)
        snprintf(text, sizeof text, "Drive mode: --");
    else if (mode >= NBTE_DRIVE_TRACTION && mode <= NBTE_DRIVE_COMFORT_PLUS)
        snprintf(text, sizeof text, "Drive mode: %s", nbte_drive_name(mode));
    else
        snprintf(text, sizeof text, "Drive mode: %d", mode);
    nbte::app()->updateModel(kModelMode, text);

    // The reader can leave old values in gps even when it returns false.
    nbte_gps gps;
    bool fix = nbte_gps_read(&gps, kMaxAgeSeconds);
    if (fix && gps.speed_kph != NBTE_GPS_NONE)
        snprintf(text, sizeof text, "Speed: %ld km/h", gps.speed_kph);
    else
        snprintf(text, sizeof text, "Speed: -- km/h");
    nbte::app()->updateModel(kModelSpeed, text);
    if (fix && gps.heading != NBTE_GPS_NONE)
        snprintf(text, sizeof text, "Heading: %ld deg", gps.heading);
    else
        snprintf(text, sizeof text, "Heading: -- deg");
    nbte::app()->updateModel(kModelHeading, text);
    nbte::app()->updateModel(kModelFix, fix ? "GPS fix: yes" : "GPS fix: no");
    g_tick.start(nbte::app(), 1000, &refresh);  // Timer fires once per start.
}

void onShown(bool shown) {
    if (shown) refresh();
    else g_tick.stop();
}

bool start(bmw::PluginApp* app) {
    nbte::drive::subscribe(app);
    nbte::gps::subscribe(app);
    nbte::onScreen(app, kStateMain, bmw::kHandlerShown, &onShown);
    return true;
}

void finalize(bmw::PluginApp* app) {
    g_tick.stop();
    nbte::gps::unsubscribe(app);
    nbte::drive::unsubscribe(app);
}

} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 16260)
NBTE_PLUGIN("CarData", &start, &finalize)
