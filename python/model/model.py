"""Entidade Character e persistência em data/characters.json."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

from python.model.data_repository import DATA_DIR

CHARACTERS_FILE = DATA_DIR / "characters.json"
MIN_LEVEL, MAX_LEVEL = 1, 20


class StorageError(Exception):
    """Falha ao ler ou gravar as fichas salvas."""


def _text(value, field: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"The {field} must be text.")
    return value.strip()


class Character:
    def __init__(
        self,
        name: str,
        height: float,
        personality: str,
        past: str,
        level: int = MIN_LEVEL,
        char_class: str = "",
        archetype: str = "",
    ):
        name = _text(name, "name")
        if not name:
            raise ValueError("You must name the character.")

        if isinstance(height, bool) or not isinstance(height, (int, float)) \
                or not math.isfinite(height) or height <= 0:
            raise ValueError("The height must be a number greater than 0.")

        if isinstance(level, bool) or not isinstance(level, int) or not MIN_LEVEL <= level <= MAX_LEVEL:
            raise ValueError(f"The level must be a whole number from {MIN_LEVEL} to {MAX_LEVEL}.")

        self.name = name
        self.height = height
        self.personality = _text(personality, "personality")
        self.past = _text(past, "past")
        self.level = level
        self.char_class = _text(char_class, "class")
        self.archetype = _text(archetype, "archetype")

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "level": self.level,
            "height": self.height,
            "personality": self.personality,
            "past": self.past,
            "class": self.char_class,
            "archetype": self.archetype,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Character":
        # Campos novos têm padrão, então fichas antigas (só name/height/personality/past) continuam abrindo.
        return cls(
            name=data["name"],
            height=data["height"],
            personality=data["personality"],
            past=data["past"],
            level=data.get("level", MIN_LEVEL),
            char_class=data.get("class", ""),
            archetype=data.get("archetype", ""),
        )

    def __repr__(self) -> str:
        role = f"{self.char_class} " if self.char_class else ""
        return f"<Character: {self.name} ({role}lvl {self.level})>"


class CharacterRepository:
    def __init__(self, path: Path | str = CHARACTERS_FILE):
        self._path = Path(path)

    def load_all(self) -> list[Character]:
        try:
            text = self._path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return []
        except (OSError, ValueError) as exc:
            raise StorageError(f"Could not read {self._path}: {exc}") from exc

        if not text.strip():
            return []
        try:
            raw = json.loads(text)
        except ValueError as exc:
            # Não devolve [] em silêncio: o próximo save apagaria as fichas existentes.
            raise StorageError(
                f"{self._path} is not valid JSON ({exc}). Fix or move the file; nothing was overwritten."
            ) from exc
        if not isinstance(raw, list):
            raise StorageError(f"{self._path} must contain a list of characters.")

        characters = []
        for position, record in enumerate(raw, start=1):
            try:
                characters.append(Character.from_dict(record))
            except KeyError as exc:
                raise StorageError(f"Record #{position} in {self._path} is missing the field {exc}.") from exc
            except (TypeError, ValueError) as exc:
                raise StorageError(f"Record #{position} in {self._path} is invalid: {exc}") from exc
        return characters

    def save_all(self, characters: list[Character]) -> None:
        # Escreve num arquivo temporário e troca no final: uma queda no meio não corrompe o original.
        tmp = self._path.with_name(self._path.name + ".tmp")
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_text(
                json.dumps([c.to_dict() for c in characters], indent=4, ensure_ascii=False),
                encoding="utf-8",
            )
            os.replace(tmp, self._path)
        except OSError as exc:
            raise StorageError(f"Could not save {self._path}: {exc}") from exc
