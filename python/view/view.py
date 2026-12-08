"""Interface principal: menu e exibição das fichas."""
from __future__ import annotations

from typing import Callable

from python.model.model import Character
from python.view import utilities
from python.view.roles import format_class_summary

MENU_OPTIONS = (
    ("1", "Add character"),
    ("2", "List characters"),
    ("3", "Browse classes and archetypes"),
    ("4", "Edit character"),
    ("5", "Remove character"),
    ("0", "Exit"),
)


def show_header(title: str) -> None:
    utilities.clean_screen()
    print(f"\t{title}\n")


def main_menu() -> str:
    show_header("RPG CARD MAKER")
    for key, label in MENU_OPTIONS:
        print(f"[{key}] - {label}")
    return input("\nEnter an option: ").strip()


def show_message(text: str) -> None:
    print(f"\n{text}")


def show_error(text: str) -> None:
    print(f"\nError: {text}")


def pause() -> None:
    utilities.pause()


def format_character(character: Character, class_info: dict | None = None) -> str:
    class_line = character.char_class or "-"
    if class_info:
        class_line = format_class_summary(class_info)
    return "\n".join([
        f"Name:        {character.name}",
        f"Level:       {character.level}",
        f"Class:       {class_line}",
        f"Archetype:   {character.archetype or '-'}",
        f"Height:      {character.height} m",
        f"Personality: {character.personality}",
        f"Past:        {character.past}",
    ])


def show_characters(characters: list[Character],
                    class_lookup: Callable[[str], dict | None] | None = None) -> None:
    if not characters:
        show_message("No characters saved yet.")
        return
    for character in characters:
        info = class_lookup(character.char_class) if class_lookup and character.char_class else None
        print("-" * 60)
        print(format_character(character, info))
    print("-" * 60)


def choose_character(characters: list[Character], prompt: str) -> int | None:
    """Devolve o índice (0-based) do personagem escolhido, ou None se cancelar."""
    for position, character in enumerate(characters, start=1):
        role = f" - {character.char_class}" if character.char_class else ""
        print(f"{position:>3}. {character.name}{role} (lvl {character.level})")
    choice = utilities.ask_int(f"\n{prompt} (0 to cancel)", minimum=0, maximum=len(characters))
    return choice - 1 if choice else None


def confirm_removal(character: Character) -> bool:
    return utilities.confirm(f"Remove '{character.name}' permanently?")
