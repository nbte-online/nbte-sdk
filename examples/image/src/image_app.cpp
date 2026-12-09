// image_app.cpp - SDK example: a picture drawn by the app itself. A gauge is drawn with nbte_draw on an RGBA canvas,
// encoded to PNG and shown in an image component (raImageModel); the button moves the needle. This is the "canvas in
// the HMI" level of docs/decisions.md D12: any 2D picture, redrawn on events or by a timer. Ids: res/Image.xml.
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"
#include "nbte_draw.h"

namespace {

const unsigned kActStep = 21;         // raAction of the button
const unsigned kModelImage = 51;      // raImageModel shown by the image component
const int kWidth = 300, kHeight = 200;  // the image component's size in res/Image.xml (properties 9 and 10)
const int kSteps = 8;

unsigned char g_pixels[kWidth * kHeight * 4];
// nbte_png_max_size(300, 200) is 240 357 bytes; two buffers, since the HMI may still read the previous picture.
unsigned char g_png[2][kWidth * kHeight * 4 + 1024];
uint32_t g_work[6144];                // >= nbte_png_work_size(300) = 18 786 bytes, 4-byte aligned: compressed PNG
int g_value;

void drawGauge(NbteCanvas* c, int value) {
    const int cx = kWidth / 2, cy = 150, r = 120;
    const int a0 = 1800, sweep = 1800;    // a half circle from 9 o'clock over the top to 3 o'clock
    nbte_clear(c, NBTE_RGBA(0, 0, 0, 0));
    nbte_arc(c, cx, cy, r, r - 14, a0, a0 + sweep, NBTE_RGB(60, 70, 80));
    nbte_arc(c, cx, cy, r, r - 14, a0, a0 + sweep * value / kSteps, NBTE_RGB(80, 170, 255));
    nbte_needle(c, cx, cy, 0, r - 24, a0 + sweep * value / kSteps, 6, NBTE_RGB(255, 255, 255));
    nbte_disc(c, cx, cy, 10, NBTE_RGB(255, 255, 255));
    char text[16];
    snprintf(text, sizeof text, "%d / %d", value, kSteps);
    nbte_text(c, cx - nbte_text_width(text, 3) / 2, cy + 20, text, 3, NBTE_RGB(255, 255, 255));
}

void show(bmw::PluginApp* app) {
    static int buffer;
    NbteCanvas canvas;
    nbte_canvas_init(&canvas, g_pixels, kWidth, kHeight, kWidth * 4);
    drawGauge(&canvas, g_value);
    buffer ^= 1;
    size_t size = nbte_png_encode(&canvas, g_png[buffer], sizeof g_png[buffer], g_work, sizeof g_work);
    nbte::showPng(app, kModelImage, g_png[buffer], (unsigned)size);
    nbte::log("gauge %d: %u bytes of PNG", g_value, (unsigned)size);
}

bool onStep(const bmw::Parcel&) {
    g_value = (g_value + 1) % (kSteps + 1);
    show(nbte::app());
    return true;
}

bool start(bmw::PluginApp* app) {
    nbte::onAction(app, kActStep, &onStep);
    show(app);
    return true;
}

} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 60)   // the Apps list opens screen 20 through <focusEvent id="60">
NBTE_PLUGIN("Image", &start, 0)
