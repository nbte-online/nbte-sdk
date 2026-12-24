# ClusterList

[Українською](README.uk.md)

![ClusterList in the emulator](screenshot.png)

![The list on the emulated 6WB cluster](cluster-frame.png)

A list inside the rev counter of the 6WB instrument cluster, the place where the stock media list appears.

From the repository root run `bash sdk/examples/clusterlist/build.sh`. Install the whole
`sdk/examples/clusterlist/build/ClusterList-package` folder as `ClusterList` alongside Apps. Keep `hudsend` beside
the plugin.

Open **Apps → ClusterList**. **Next row** shows the list and moves the cursor, **Hide** gives the area back to the
dials. The cluster draws three rows, so the [plugin](src/clusterlist_app.cpp) sends the three around the current one.
The list stays on the display after `hudsend` ends: press **Hide** before leaving the screen.

- [nbte_kilist.h](../../nbte/c/nbte_kilist.h) turns the texts, the cursor and the view into three `hudsend` arguments.
- [nbte_hudsend.hpp](../../nbte/c/nbte_hudsend.hpp) starts `hudsend` and reports its end on the app thread.

The cluster draws the list on one display only: on the head-up display when the car is coded for it and the driver has
the entertainment list switched on for the HUD, otherwise in the rev counter. Checked in the emulator on both, not yet
on a car. The label says **finished** because HmiMain3D reaps its children itself; it does not prove that the cluster
drew anything.

The same messages from the computer, run in `sdk`:

```sh
python3 -c "from nbte import kilist; print(kilist.hudsend_command(kilist.window(['a', 'b', 'c'], 1)))"
```
