"""Настройки Sphinx: документация извлекается из docstring проекта."""

from pathlib import Path
import os
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
project = "Кромка орбиты"
author = "Rizze"
release = "1.0"
language = "ru"
extensions = ["sphinx.ext.autodoc"]
exclude_patterns = ["_build"]
html_theme = "alabaster"
html_title = "Кромка орбиты — руководство и код"
html_show_sourcelink = False
html_copy_source = False
autodoc_member_order = "bysource"
