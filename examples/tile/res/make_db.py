#!/usr/bin/env python3
"""Build the two archives res/Tile.manifest names: Tile_ALL_Texts.zip and Tile_ALL_Images.zip.

The row of the pad in Options > Contents of main menu reads its label from a textIdModel and its preview from an
imageIdModel, and a String column of the pad model needs an existing text id as its default: so even a tile that
sends plain text needs these two small archives. Every textId / imageId used in Tile.xml and src/tile_app.cpp is
made here.

Usage: python3 res/make_db.py OUTDIR
"""
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))   # the nbte package of this SDK
from nbte import lineicon  # noqa: E402

LANGUAGES = ("de", "en-UK", "en-US", "es-ES", "fr-FR", "it", "pt", "ru")
TEXTS = {1: "Tile (SDK example)", 2: " "}     # 1: row label (textIdModel 97), 2: default of the String columns
IMAGE_PICTURE = 57100                          # the tile's picture (src/tile_app.cpp kImagePicture)
IMAGE_PREVIEW = 57101                          # preview of the row (imageIdModel 98)


def main():
    """Write both archives into the folder given."""
    out = sys.argv[1]
    with zipfile.ZipFile(os.path.join(out, "Tile_ALL_Texts.zip"), "w", zipfile.ZIP_DEFLATED) as texts:
        body = "".join("%d=%s\n" % item for item in sorted(TEXTS.items()))
        for language in LANGUAGES:
            texts.writestr(language + ".txt", body.encode("utf-8"))
    with zipfile.ZipFile(os.path.join(out, "Tile_ALL_Images.zip"), "w", zipfile.ZIP_DEFLATED) as images:
        images.writestr("%d.png" % IMAGE_PICTURE, lineicon.icon_png("apps", 160))
        images.writestr("%d.png" % IMAGE_PREVIEW, lineicon.icon_png("apps", 96))


if __name__ == "__main__":
    main()
