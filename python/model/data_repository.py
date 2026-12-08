"""Leitura e indexação dos JSONs gerados em data/ (classes e arquétipos).

Os arquivos são produzidos por build_data/extract.js. Este módulo apenas lê:
nunca altera data/classes.json nem data/archetypes.json.
"""
from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
CLASSES_FILE = "classes.json"
ARCHETYPES_FILE = "archetypes.json"
_HINT = "Run 'npm install' and 'npm run extract' inside build_data/ to generate it."


class DataNotFoundError(Exception):
    """A base local (classes/arquétipos) está ausente, ilegível ou vazia."""


class _Catalog:
    """Lista ordenada por nome + índice por nome (sem diferenciar maiúsculas)."""

    def __init__(self, entries: list[dict]):
        self.entries = sorted(entries, key=lambda e: e["name"].casefold())
        self._by_name = {e["name"].strip().casefold(): e for e in self.entries}

    def get(self, name: str) -> dict | None:
        return self._by_name.get(name.strip().casefold())


class DataRepository:
    def __init__(self, data_dir: Path | str = DATA_DIR):
        self._dir = Path(data_dir)
        self._catalogs: dict[str, _Catalog] = {}

    def classes(self) -> list[dict]:
        return list(self._catalog(CLASSES_FILE).entries)

    def archetypes(self) -> list[dict]:
        return list(self._catalog(ARCHETYPES_FILE).entries)

    def get_class(self, name: str) -> dict | None:
        return self._catalog(CLASSES_FILE).get(name)

    def get_archetype(self, name: str) -> dict | None:
        return self._catalog(ARCHETYPES_FILE).get(name)

    def _catalog(self, filename: str) -> _Catalog:
        if filename not in self._catalogs:
            self._catalogs[filename] = self._load(filename)
        return self._catalogs[filename]

    def _load(self, filename: str) -> _Catalog:
        path = self._dir / filename
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise DataNotFoundError(f"{path} not found. {_HINT}") from None
        except (OSError, ValueError) as exc:  # ValueError cobre JSON inválido e UTF-8 inválido
            raise DataNotFoundError(f"Could not read {path}: {exc}. {_HINT}") from exc

        if not isinstance(raw, list) or not raw:
            raise DataNotFoundError(f"{path} must be a non-empty list. {_HINT}")
        for entry in raw:
            if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not entry["name"].strip():
                raise DataNotFoundError(f"{path} has an entry without a 'name'. {_HINT}")
        return _Catalog(raw)
