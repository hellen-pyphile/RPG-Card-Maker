"""Orquestração entre Model e View: cada opção do menu é um método deste controller."""
from __future__ import annotations

from python.model.data_repository import DataNotFoundError, DataRepository
from python.model.model import Character, CharacterRepository, StorageError
from python.view import identity, roles, view


class CharacterController:
    def __init__(self, characters: CharacterRepository | None = None,
                 data: DataRepository | None = None):
        self.characters = characters or CharacterRepository()
        self.data = data or DataRepository()

    def run(self) -> None:
        handlers = {
            "1": self.create_character,
            "2": self.list_characters,
            "3": self.browse_catalog,
            "4": self.edit_character,
            "5": self.remove_character,
        }
        while True:
            option = view.main_menu()
            if option == "0":
                return
            handler = handlers.get(option)
            if handler is None:
                view.show_error("Invalid option.")
            else:
                try:
                    handler()
                except (StorageError, DataNotFoundError, ValueError) as exc:
                    view.show_error(str(exc))
                except KeyboardInterrupt:  # Ctrl+C dentro de um formulário só cancela a operação
                    view.show_message("Cancelled.")
            view.pause()

    def create_character(self) -> Character:
        # Carrega tudo antes de perguntar: se a base ou as fichas salvas estiverem com problema, falha logo.
        classes, archetypes = self.data.classes(), self.data.archetypes()
        characters = self.characters.load_all()

        view.show_header("New character")
        name = identity.ask_name()
        level = identity.ask_level()
        height = identity.ask_height()
        personality = identity.ask_personality(name)
        past = identity.ask_past(name)
        char_class = roles.choose_class(classes, name)
        archetype = roles.choose_archetype(archetypes, name)

        new_char = Character(name=name, height=height, personality=personality, past=past,
                             level=level, char_class=char_class, archetype=archetype)
        characters.append(new_char)
        self.characters.save_all(characters)
        view.show_message(f"'{new_char.name}' successfully saved!")
        return new_char

    def list_characters(self) -> None:
        view.show_header("Characters")
        view.show_characters(self.characters.load_all(), self._class_info)

    def browse_catalog(self) -> None:
        roles.browse_catalog(self.data.classes(), self.data.archetypes())

    def edit_character(self) -> None:
        characters = self.characters.load_all()
        if not characters:
            view.show_message("No characters saved yet.")
            return
        classes, archetypes = self.data.classes(), self.data.archetypes()

        view.show_header("Edit character")
        index = view.choose_character(characters, "Which character?")
        if index is None:
            view.show_message("Cancelled.")
            return
        current = characters[index]

        view.show_header(f"Editing {current.name} (Enter keeps the current value)")
        name = identity.ask_name(default=current.name)
        level = identity.ask_level(default=current.level)
        height = identity.ask_height(default=current.height)
        personality = identity.ask_personality(name, default=current.personality)
        past = identity.ask_past(name, default=current.past)
        char_class = roles.choose_class(classes, name, default=current.char_class)
        archetype = roles.choose_archetype(archetypes, name, default=current.archetype)

        characters[index] = Character(name=name, height=height, personality=personality, past=past,
                                      level=level, char_class=char_class, archetype=archetype)
        self.characters.save_all(characters)
        view.show_message(f"'{name}' successfully updated!")

    def remove_character(self) -> None:
        characters = self.characters.load_all()
        if not characters:
            view.show_message("No characters saved yet.")
            return

        view.show_header("Remove character")
        index = view.choose_character(characters, "Which character?")
        if index is None or not view.confirm_removal(characters[index]):
            view.show_message("Cancelled.")
            return
        removed = characters.pop(index)
        self.characters.save_all(characters)
        view.show_message(f"'{removed.name}' removed.")

    def _class_info(self, class_name: str) -> dict | None:
        """Detalhes da classe para enriquecer a listagem; sem base local, lista sem eles."""
        try:
            return self.data.get_class(class_name)
        except DataNotFoundError:
            return None
