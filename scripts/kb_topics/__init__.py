"""Topic-specific content for each note, merged from one module per directory.

Module ``n<directory>.py`` defines ``NOTES`` (slug -> markdown body rendered as
the "Topic Notes" section) and ``READING`` (slug -> list of (name, url) pairs
shown first under "Further Reading"). Keys are merged as "directory/slug".
"""

from importlib import import_module
from pkgutil import iter_modules

TOPIC_NOTES: dict[str, str] = {}
TOPIC_READING: dict[str, list[tuple[str, str]]] = {}

for _module in iter_modules(__path__):
    _directory = _module.name[1:]
    _part = import_module(f"{__name__}.{_module.name}")
    TOPIC_NOTES.update({f"{_directory}/{slug}": text for slug, text in _part.NOTES.items()})
    TOPIC_READING.update({f"{_directory}/{slug}": list(rows) for slug, rows in _part.READING.items()})
