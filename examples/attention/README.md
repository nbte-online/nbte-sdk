# Attention

[Українською](README.uk.md)

![Attention screen in the emulator](screenshot.png)

![Apps list with the Attention badge](apps-badge.png)

Run `bash build.sh` here to create `build/Attention-package`. After installation, open My Vehicle > Apps > Attention.

Press **Add an action** twice to see `Waiting: 2 (Example action)` starting from zero.
The button calls `nbte_attention_set` with the next count (up to 99). **Clear** calls `nbte_attention_clear`
to reset the label to `Waiting: 0`. **Refresh** reads without writing. Opening the screen and pressing any
button both refresh the label with `nbte_attention_read`.

The Apps list and its home tile sum the counts in installed apps' files. This example writes
`/var/opt/nbte/attention/Attention.txt`. The tile also includes updates found by Deck, so clearing
Attention can leave a nonzero total. See the [SDK guide](../../README.md).
