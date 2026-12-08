"""Helpers de input e limpeza de tela usados por todas as views."""
from __future__ import annotations

import math
import os
import sys


def clean_screen() -> None:
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def pause(message: str = "\nPress Enter to continue...") -> None:
    input(message)


def ask_text(prompt: str, *, default: str | None = None, required: bool = True) -> str:
    """Pede um texto. Enter mantém `default`; se não for obrigatório, Enter devolve ''."""
    suffix = f" [{default}]" if default else ""
    while True:
        value = input(f"{prompt}{suffix}: ").strip()
        if value:
            return value
        if default:
            return default
        if not required:
            return ""
        print("You can't skip this step!")


def ask_int(prompt: str, *, minimum: int | None = None, maximum: int | None = None,
            default: int | None = None) -> int:
    suffix = f" [{default}]" if default is not None else ""
    while True:
        raw = input(f"{prompt}{suffix}: ").strip()
        if not raw and default is not None:
            return default
        try:
            value = int(raw)
        except ValueError:
            print("Invalid entry. Enter a whole number.")
            continue
        if (minimum is not None and value < minimum) or (maximum is not None and value > maximum):
            print(f"Enter a number from {minimum} to {maximum}.")
            continue
        return value


def ask_float(prompt: str, *, default: float | None = None) -> float:
    """Número maior que 0. Aceita vírgula ou ponto como separador decimal (1,75 ou 1.75)."""
    suffix = f" [{default}]" if default is not None else ""
    while True:
        raw = input(f"{prompt}{suffix}: ").strip().replace(",", ".")
        if not raw and default is not None:
            return default
        try:
            value = float(raw)
        except ValueError:
            print("Invalid entry. Try again!")
            continue
        if not math.isfinite(value) or value <= 0:
            print("The value must be greater than 0.")
            continue
        return value


def confirm(prompt: str) -> bool:
    while True:
        answer = input(f"{prompt} (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please answer 'y' or 'n'.")
