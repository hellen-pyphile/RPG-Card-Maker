from python.controller.character import CharacterController


def main() -> None:
    try:
        CharacterController().run()
    except (KeyboardInterrupt, EOFError):
        print("\nBye!")


if __name__ == "__main__":
    main()
