"""Turns pictures into .jpg next to them, inside Blender."""
import sys

import bpy

for path in sys.argv[sys.argv.index("--") + 1:]:
    image = bpy.data.images.load(path)
    image.colorspace_settings.name = "sRGB"
    image.update()
    len(image.pixels)                    # loads it
    image.pixels[0]
    image.file_format = "JPEG"
    image.filepath_raw = path[:-3] + "jpg"
    image.save(quality=93)
