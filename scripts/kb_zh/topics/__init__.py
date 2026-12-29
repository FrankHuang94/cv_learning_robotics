"""Simplified Chinese translations of kb_topics.TOPIC_NOTES, one module per directory."""

from importlib import import_module
from pkgutil import iter_modules

TOPIC_NOTES_ZH: dict[str, str] = {}

for _module in iter_modules(__path__):
    _directory = _module.name[1:]
    _part = import_module(f"{__name__}.{_module.name}")
    TOPIC_NOTES_ZH.update({f"{_directory}/{slug}": text for slug, text in _part.NOTES.items()})
