"""Inputs de identidade do personagem: nome, nível, altura, personalidade e passado.

Em todas as funções, `default` é usado na edição: Enter mantém o valor atual.
"""
from __future__ import annotations

from python.model.model import MAX_LEVEL, MIN_LEVEL
from python.view import utilities


def ask_name(default: str | None = None) -> str:
    return utilities.ask_text("Enter character's name", default=default)


def ask_level(default: int | None = None) -> int:
    return utilities.ask_int(f"Level ({MIN_LEVEL}-{MAX_LEVEL})", minimum=MIN_LEVEL,
                             maximum=MAX_LEVEL, default=default)


def ask_height(default: float | None = None) -> float:
    return utilities.ask_float("Height (m)", default=default)


def ask_personality(character_name: str, default: str | None = None) -> str:
    return utilities.ask_text(f"Describe {character_name}'s personality and motivations", default=default)


def ask_past(character_name: str, default: str | None = None) -> str:
    return utilities.ask_text(f"{character_name}'s past", default=default)
