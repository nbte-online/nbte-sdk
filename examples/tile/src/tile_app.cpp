// tile_app.cpp - SDK example: a main-menu tile ("pad") and the screen it opens. The tile counts how often the
// screen was opened; every opening adds one and sends the new count to the tile and to the screen's label.
// Shows nbte::PadRow (fill a stock pad widget, nbte_pad.hpp), a pad action that opens a screen, and the
// card= line of res/nbtapp.ini that gives the tile a home-screen card of its own. Ids: res/Tile.xml and
// res/make_db.py.
// The user picks the tile once: Options > Contents of main menu > "Tile (SDK example)" on its card.
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"
#include "nbte_pad.hpp"

namespace {

const unsigned kStateMain = 20;          // hmiState the tile and the Apps row open
const unsigned kModelText = 31;          // raDataModel shown by the screen's label
const unsigned kModelPad = 96;           // raListModel of pad 960: the four columns of LT_Table_ID6L_Not_Pad
const unsigned kImagePicture = 57100;    // ImageDB picture in the middle of the tile (res/make_db.py)
const unsigned kFirstFillMs = 2000;      // fill again once the HMI has built the home screen
nbte::Timer g_firstFill;
unsigned g_opened;

void showCount() {
    char text[48];
    snprintf(text, sizeof text, "Opened: %u", g_opened);
    // Column order of model 96: Notification_Icon, Notification_Text (big text over the picture, kept empty),
    // NoMessageVisible (shows the bottom line), NoMessage_Text (about 20 characters fit).
    nbte::PadRow().image(kImagePicture).text("").flag(true).text(text).show(nbte::app(), kModelPad);
    nbte::app()->updateModel(kModelText, text);
}

void onShown(bool shown) {
    if (!shown) return;
    g_opened++;
    nbte::log("screen shown, %u times", g_opened);
    showCount();
}

bool start(bmw::PluginApp* app) {
    nbte::onScreen(app, kStateMain, bmw::kHandlerShown, &onShown);
    showCount();
    g_firstFill.start(app, kFirstFillMs, &showCount);
    return true;
}

void finalize(bmw::PluginApp*) { g_firstFill.stop(); }

} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 60)   // the Apps list opens screen 20 through <focusEvent id="60">
NBTE_PLUGIN("Tile", &start, &finalize)
