"""Entry point for the Connect Four adversarial AI game."""

from src.connect4_gui import main, create_board, small_comparison


if __name__ == "__main__":
    print("Controls:")
    print("  Click: play move")
    print("  A: Alpha-Beta | M: Minimax")
    print("  + / - : change depth (1..8)")
    print("  R: reset")
    print("  V: export partial trees as DOT/TXT files")
    small_comparison(create_board(), depth_compare=5)
    main()
