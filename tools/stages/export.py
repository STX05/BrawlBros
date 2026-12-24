"""Exports a stage that was edited by hand in Blender:

  blender --background tools/stages/courtyard.blend --python tools/stages/export.py

Building it again with courtyard.py or arena.py would overwrite those edits.
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).parent))
import kit  # noqa: E402

FILES = {"courtyard": "assets/3d/courtyard/courtyard.glb", "arena": "assets/3d/cage/cage.glb"}
kit.export(kit.ROOT / FILES[Path(bpy.data.filepath).stem])
