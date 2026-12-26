"""Shared result persistence for both command-line catalogs."""
from itertools import count
from pathlib import Path


def save_json(payload, when):
    """Keep the first name for each second and reserve later names atomically."""
    directory = Path("results")
    directory.mkdir(exist_ok=True)
    stem = when.strftime("nilcmetrix_result_%Y%m%d_%H%M%S")
    for i in count():
        suffix = "_{}".format(i) if i else ""
        path = directory / (stem + suffix + ".json")
        try:
            stream = path.open("x", encoding="utf-8")
        except FileExistsError:
            continue
        with stream:
            stream.write(payload)
        return path
