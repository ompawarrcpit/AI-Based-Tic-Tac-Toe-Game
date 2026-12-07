"""Application entry point for the AI-Based Tic-Tac-Toe Game.

Initializes the Tkinter root window, configures sizing and centering,
instantiates the GUI application, and starts the Tkinter event loop.
"""

from __future__ import annotations

import tkinter as tk

from gui import TicTacToeGUI


def center_window(root: tk.Tk, width: int, height: int) -> None:
    """Center the main application window on the user's primary display."""
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    pos_x = max(0, (screen_width - width) // 2)
    pos_y = max(0, (screen_height - height) // 2)
    root.geometry(f"{width}x{height}+{pos_x}+{pos_y}")


def main() -> None:
    """Create the root Tkinter window and run the Tic-Tac-Toe application."""
    root = tk.Tk()
    root.title("AI-Based Tic-Tac-Toe")

    TicTacToeGUI(root)
    root.update_idletasks()

    min_width = max(500, root.winfo_reqwidth())
    min_height = max(640, root.winfo_reqheight())
    root.minsize(min_width, min_height)
    center_window(root, width=min_width, height=min_height)

    root.mainloop()


if __name__ == "__main__":
    main()
