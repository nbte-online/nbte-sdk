// Home menu contract example and checks. Run with test_hometile.py.
#include "nbte_hometile.hpp"
#include <initializer_list>
#include <cassert>
#include <cstring>

NBTE_HOME_TILE("Apps", "Apps", 57010, 750, 700)

int main() {
    nbte::HomeTileQuery query = nbte_home_tile_v1;
    const nbte::HomeTileSpec* apps = query();
    assert(apps->picture == 57010 && apps->pad == 750 && apps->action == 700);
    nbte::HomeMenu<7> menu;
    nbte::HomeTileSpec extra[] = {
        {"Weather", "Forecast", 2, 750, 60}, {"B", "B", 3, 1, 1}, {"C", "C", 4, 1, 1},
        {"D", "D", 5, 1, 1}, {"E", "E", 6, 1, 1}, {"F", "F", 7, 1, 1}
    };
    nbte::HomeTileSpec bad = {"a=b", "A", 1, 1, 1};
    assert(!menu.add(bad) && menu.add(*apps) && !menu.add(*apps));
    for (auto& tile : extra) assert(menu.add(tile));
    bad.app = "overflow";
    assert(!menu.add(bad) && menu.size() == 7 && !menu.at(7));
    assert(!menu.choose("Apps", "missing") && !menu.move(7, 1));
    assert(menu.choose("F", "Weather") && menu.choose("Weather", "Apps"));
    assert(menu.move(6, 0) && menu.at(0)->widget->action == 60);
    assert(menu.at(1)->widget == apps && menu.at(2)->widget == apps);
    char out[128];
    unsigned n = menu.save(out, sizeof out);
    const char expected[] = "HT1\nF=Weather\nApps=Apps\nWeather=Apps\nB=B\nC=C\nD=D\nE=E\n";
    assert(n == sizeof expected - 1 && !memcmp(out, expected, n));
    assert(!menu.save(out, n - 1) && menu.save(out, n) == n);
    assert(menu.move(0, 6) && menu.choose("F", "F") && menu.restore(out, n));
    assert(menu.at(0)->widget == extra && menu.at(0)->tile == extra + 5);
    assert(!menu.restore(out, n - 1) && !menu.restore(out, n - 4));
    for (unsigned index : {2u, 5u, n - 4}) {
        char old = out[index];
        out[index] = 'B';
        assert(!menu.restore(out, n));
        out[index] = old;
    }
    out[9] = 0;
    assert(!menu.restore(out, n) && menu.at(0)->widget == extra);
    assert(menu.save(out, n) == n && !memcmp(out, expected, n));
}
