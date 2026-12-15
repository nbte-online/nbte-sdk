// list_app.cpp - Build with ./build.sh. Component, action and model IDs match res/List.xml.
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"

namespace {

const unsigned kActPick = 211;
const unsigned kActPress = 212;
const unsigned kActChange = 213;
const unsigned kModelItems = 231;
const unsigned kModelPicked = 232;
const unsigned kModelSlider = 233;
const unsigned kModelValue = 234;
const int kRows = 8;

void fillList(bmw::PluginApp* app) {
    // One map per column, keyed by zero-based row.
    bmw::Map<unsigned, bmw::Variant> cells;
    bmw::DataTableBase table(&cells, 1);
    for (int row = 0; row < kRows; ++row) {
        char text[24];
        snprintf(text, sizeof text, "Item %d", row + 1);
        bmw::Variant& cell = cells[row];
        delete cell.m_obj;
        cell.m_obj = new bmw::Variant::ObjectContainer<bmw::BasicString<char> >(bmw::BasicString<char>(text));
    }
    app->updateModel(kModelItems, table);
}

bool onPick(void*, const bmw::Map<unsigned, bmw::Variant>& args) {
    // Argument 1 holds the row index immediately after the container's vptr on QNX ARM.
    const bmw::Variant* index = args.find(1);
    if (!index || !index->m_obj || index->m_obj->type() != bmw::Variant::kTypeInt) return false;
    int row;
    memcpy(&row, reinterpret_cast<const char*>(index->m_obj) + sizeof(void*), sizeof row);
    if (row < 0 || row >= kRows) return false;
    char text[32];
    snprintf(text, sizeof text, "Picked: Item %d", row + 1);
    nbte::app()->updateModel(kModelPicked, text);
    nbte::log("%s", text);
    return true;
}

void showValue(int value) {
    char text[32];
    snprintf(text, sizeof text, "Slider: %d", value);
    nbte::app()->updateModel(kModelValue, text);
}

bool onSlider(const bmw::Parcel& args) {
    int value;
    if (args.readInt32(value)) showValue(value);
    return true;
}

bool start(bmw::PluginApp* app) {
    bmw::MapDelegate pick;
    pick.object = app;
    pick.stub = &onPick;
    app->addHandlerWithMap(kActPick, pick);
    nbte::onAction(app, kActPress, &onSlider);
    nbte::onAction(app, kActChange, &onSlider);
    fillList(app);
    app->updateModel(kModelPicked, "Pick an item");
    app->updateModel(kModelSlider, 50);
    showValue(50);
    return true;
}

void finalize(bmw::PluginApp*) {}

} // namespace

NBTE_OPEN_SCREEN(nbte::app(), 260)
NBTE_PLUGIN("List", &start, &finalize)
