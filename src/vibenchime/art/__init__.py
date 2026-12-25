"""The scenes. Those of the user are Python files in ~/.config/chime/scenes; packs can never bring one."""

import importlib.util
import sys

from .. import config
from . import scenes  # noqa: F401  (fills SCENES)
from .engine import BITS, SCENES, Art, knit, scene

__all__ = ["BITS", "SCENES", "Art", "knit", "scene"]


def load_own():
    for path in sorted((config.HOME / "scenes").glob("*.py")):
        try:
            spec = importlib.util.spec_from_file_location(f"chime_scene_{path.stem}", path)
            spec.loader.exec_module(importlib.util.module_from_spec(spec))
        except Exception as error:  # a mistake in one file must not stop chime
            print(f"chime: {path} does not work: {error}", file=sys.stderr)


load_own()
