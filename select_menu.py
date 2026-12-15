"""A small arrow-key menu for the terminal (macOS and Linux)."""

import os
import sys
import termios
import tty

UP = (b"\x1b[A", b"k")
DOWN = (b"\x1b[B", b"j")
ENTER = (b"\r", b"\n")
CANCEL = (b"\x1b", b"q")


def select(options, current=0):
    """Let the user pick an option. Return its index, or None if cancelled."""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    index = current

    def draw():
        for i, option in enumerate(options):
            line = f"\033[36m> {option}\033[0m" if i == index else f"  {option}"
            print(f"\r\033[K{line}")

    try:
        tty.setcbreak(fd)  # read single keys; Ctrl+C still works
        print("\033[?25l", end="")  # hide the cursor
        draw()
        while True:
            key = os.read(fd, 3)
            if key in ENTER:
                return index
            if key in CANCEL:
                return None
            if key in UP:
                index = (index - 1) % len(options)
            elif key in DOWN:
                index = (index + 1) % len(options)
            print(f"\033[{len(options)}A", end="")  # back to the first option
            draw()
    finally:
        print("\033[?25h", end="", flush=True)
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
