"""Import helpers.  Two sibling modules are both called ``worlds`` (plan-c's study worlds and the
memo's hand-built games), so both are loaded under distinct names: ``sc_worlds`` and
``mini_worlds``.  Nothing outside this folder is modified."""
from __future__ import annotations

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.abspath(os.path.join(HERE, ".."))
SIDE = os.path.abspath(os.path.join(HERE, "..", "..", "plan-c", "side-constraints"))
for p in (SIDE, PARENT):
    if p not in sys.path:
        sys.path.insert(0, p)


def _load(name: str, path: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


sc_engine = _load("engine", os.path.join(SIDE, "engine.py"))
sc_worlds = _load("sc_worlds", os.path.join(SIDE, "worlds.py"))
mini = _load("mini", os.path.join(PARENT, "mini.py"))
mini_worlds = _load("mini_worlds", os.path.join(PARENT, "worlds.py"))
