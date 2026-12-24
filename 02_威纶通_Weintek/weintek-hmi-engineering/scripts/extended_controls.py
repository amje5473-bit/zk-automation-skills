# -*- coding: utf-8 -*-
"""Thin bridge exposing d:\\Gemini\\hmi_control_library inside weintek-hmi-engineering."""
from __future__ import annotations

from pathlib import Path
import sys

EXT_LIB_DIR = Path(r"d:\Gemini\hmi_control_library")
if str(EXT_LIB_DIR) not in sys.path:
    sys.path.insert(0, str(EXT_LIB_DIR))

from weintek_adapter import (  # noqa: E402,F401
    LIB_ROOT,
    list_assets,
    load_manifest,
    register_equipment,
    register_glyph,
    register_widget,
)
from themes import THEMES, get_theme, list_themes  # noqa: E402,F401

__all__ = [
    "LIB_ROOT",
    "THEMES",
    "get_theme",
    "list_assets",
    "list_themes",
    "load_manifest",
    "register_equipment",
    "register_glyph",
    "register_widget",
]
