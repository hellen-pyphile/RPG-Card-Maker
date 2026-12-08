"""Seleção e exibição de classes e arquétipos.

A view recebe as listas já carregadas (dicts de data/*.json) e filtra por nome localmente,
sem conhecer o Model. Escolhe-se por número, nome exato ou parte do nome.
"""
from __future__ import annotations

import textwrap

from python.view import utilities

_KEEP = object()  # sinaliza "Enter: mantém o valor atual" (diferente de "nenhum")
_DESCRIPTION_LIMIT = 700


# ---------- formatação ----------

def format_class_summary(info: dict) -> str:
    parts = []
    if info.get("hp") is not None:
        parts.append(f"HP {info['hp']}")
    if info.get("key_ability"):
        parts.append("key ability: " + "/".join(info["key_ability"]))
    if info.get("source"):
        parts.append(info["source"])
    return f"{info['name']} ({', '.join(parts)})" if parts else info["name"]


def show_class_details(info: dict) -> None:
    print(f"\n{format_class_summary(info)}")
    _print_description(info.get("description"))


def show_archetype_details(info: dict) -> None:
    parts = []
    if info.get("level") is not None:
        parts.append(f"dedication at level {info['level']}")
    if info.get("source"):
        parts.append(info["source"])
    print(f"\n{info['name']}" + (f" ({', '.join(parts)})" if parts else ""))
    _print_description(info.get("description"))


def _print_description(text: str | None) -> None:
    if not text:
        return
    text = " ".join(text.split())
    if len(text) > _DESCRIPTION_LIMIT:
        text = text[:_DESCRIPTION_LIMIT].rsplit(" ", 1)[0] + "..."
    print(textwrap.fill(text, width=90, initial_indent="  ", subsequent_indent="  "))


# ---------- escolha ----------

def choose_class(classes: list[dict], character_name: str, default: str = "") -> str:
    """Devolve o nome da classe escolhida (ou `default`, se o usuário só apertar Enter)."""
    print(f"\nChoose {character_name}'s class.")
    result = _choose(classes, "class", default=default, allow_empty=False, list_first=True)
    return default if result is _KEEP else result["name"]


def choose_archetype(archetypes: list[dict], character_name: str, default: str = "") -> str:
    """Devolve o nome do arquétipo, ou '' se o usuário não quiser nenhum."""
    print(f"\nChoose {character_name}'s archetype (optional).")
    result = _choose(archetypes, "archetype", default=default, allow_empty=True, list_first=False)
    if result is _KEEP:
        return default
    return result["name"] if result else ""


def browse_catalog(classes: list[dict], archetypes: list[dict]) -> None:
    while True:
        utilities.clean_screen()
        print("\tCLASSES AND ARCHETYPES\n")
        print("[1] - Classes\n[2] - Archetypes\n[0] - Back")
        option = input("\nEnter an option: ").strip()
        if option == "0":
            return
        if option == "1":
            kind, items, show = "class", classes, show_class_details
        elif option == "2":
            kind, items, show = "archetype", archetypes, show_archetype_details
        else:
            print("Invalid option.")
            utilities.pause()
            continue
        while True:
            chosen = _choose(items, kind, default="", allow_empty=True, list_first=(kind == "class"))
            if not chosen:
                break
            show(chosen)


def _choose(items: list[dict], kind: str, *, default: str, allow_empty: bool, list_first: bool):
    """Devolve um item (dict), None (nenhum/voltar) ou _KEEP (manter o valor atual)."""
    if not items:
        print(f"No {kind}s available.")
        return None

    shown = list_first
    if list_first:
        _print_list(items)

    hints = ["type a number" if shown else None, "a name or part of it", "'?' lists all"]
    if default:
        hints.append(f"Enter keeps '{default}'")
        if allow_empty:
            hints.append("'none' removes it")
    elif allow_empty:
        hints.append("Enter skips")
    print("(" + ", ".join(h for h in hints if h) + ")")

    while True:
        raw = input(f"{kind.title()}: ").strip()

        if not raw:
            if default:
                return _KEEP
            if allow_empty:
                return None
            print(f"You must choose a {kind}.")
            continue
        if default and allow_empty and raw.casefold() in ("none", "-"):
            return None
        if raw == "?":
            _print_list(items)
            shown = True
            continue

        if raw.isdigit() and shown:
            position = int(raw)
            if 1 <= position <= len(items):
                return _selected(items[position - 1], kind)
            print(f"Enter a number from 1 to {len(items)}.")
            continue

        exact = [i for i in items if i["name"].casefold() == raw.casefold()]
        matches = exact or [i for i in items if raw.casefold() in i["name"].casefold()]
        if not matches:
            print(f"No {kind} matches '{raw}'. Type ? to list all.")
        elif len(matches) == 1:
            return _selected(matches[0], kind)
        else:
            print(f"{len(matches)} matches:")
            _print_list(matches)
            pick = utilities.ask_int("Pick a number (0 to search again)", minimum=0, maximum=len(matches))
            if pick:
                return _selected(matches[pick - 1], kind)


def _selected(item: dict, kind: str) -> dict:
    print(f"{kind.title()} {item['name']} selected successfully!")
    return item


def _print_list(items: list[dict]) -> None:
    for position, item in enumerate(items, start=1):
        print(f"{position:>4}. {item['name']}")
