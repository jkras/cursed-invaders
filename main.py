#!/usr/bin/env python3
"""Space Invaders - Terminal Game using curses."""

import curses
import sys
import time

from game.constants import MIN_TERMINAL_WIDTH, MIN_TERMINAL_HEIGHT, FRAME_TIME
from game.game_state import GameState
from game.renderer import CursesRenderer


def check_terminal_size(stdscr) -> bool:
    """Check if terminal is large enough."""
    height, width = stdscr.getmaxyx()
    return width >= MIN_TERMINAL_WIDTH and height >= MIN_TERMINAL_HEIGHT


def main(stdscr):
    """Main game function."""
    # Check terminal size
    if not check_terminal_size(stdscr):
        height, width = stdscr.getmaxyx()
        curses.endwin()
        print(f"Terminal too small: {width}x{height}")
        print(f"Minimum required: {MIN_TERMINAL_WIDTH}x{MIN_TERMINAL_HEIGHT}")
        sys.exit(1)

    # Initialize renderer
    renderer = CursesRenderer(stdscr)
    height, width = renderer.get_screen_size()

    # Initialize game state
    game_state = GameState(screen_width=width, screen_height=height)

    # Game loop
    last_time = time.time()

    while True:
        current_time = time.time()
        delta_time = current_time - last_time
        last_time = current_time

        # Handle input
        action = renderer.get_input()
        should_quit = game_state.handle_input(action)
        if should_quit:
            break

        # Update game state
        game_state.update(delta_time)

        # Render
        renderer.render(game_state)

        # Frame timing
        elapsed = time.time() - current_time
        if elapsed < FRAME_TIME:
            time.sleep(FRAME_TIME - elapsed)

    renderer.cleanup()


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
