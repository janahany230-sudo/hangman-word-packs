import ui_v2

if __name__ == "__main__":
    try:
        ui_v2.run()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
