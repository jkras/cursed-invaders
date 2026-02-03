"""Curses-based renderer for Space Invaders."""

import curses
from typing import Optional

from .constants import (
    PLAYER_SPRITE,
    ENEMY_SPRITES,
    BULLET_SPRITE,
    ENEMY_BULLET_SPRITE,
    COLOR_PLAYER,
    COLOR_ENEMY_SQUID,
    COLOR_ENEMY_CRAB,
    COLOR_ENEMY_OCTOPUS,
    COLOR_BULLET,
    COLOR_UI,
    COLOR_GAME_OVER,
)
from .game_state import GameState, GameStatus, InputAction


class CursesRenderer:
    """Handles all curses-based rendering."""

    def __init__(self, stdscr):
        """Initialize the renderer with a curses screen."""
        self.stdscr = stdscr
        self._setup_curses()

    def _setup_curses(self) -> None:
        """Configure curses settings."""
        curses.curs_set(0)  # Hide cursor
        self.stdscr.nodelay(True)  # Non-blocking input
        self.stdscr.keypad(True)  # Enable special keys

        # Initialize colors if available
        if curses.has_colors():
            curses.start_color()
            curses.use_default_colors()
            curses.init_pair(COLOR_PLAYER, curses.COLOR_GREEN, -1)
            curses.init_pair(COLOR_ENEMY_SQUID, curses.COLOR_MAGENTA, -1)
            curses.init_pair(COLOR_ENEMY_CRAB, curses.COLOR_CYAN, -1)
            curses.init_pair(COLOR_ENEMY_OCTOPUS, curses.COLOR_YELLOW, -1)
            curses.init_pair(COLOR_BULLET, curses.COLOR_WHITE, -1)
            curses.init_pair(COLOR_UI, curses.COLOR_WHITE, -1)
            curses.init_pair(COLOR_GAME_OVER, curses.COLOR_RED, -1)

    def get_screen_size(self) -> tuple:
        """Return (height, width) of the screen."""
        return self.stdscr.getmaxyx()

    def get_input(self) -> InputAction:
        """Get player input, non-blocking."""
        try:
            key = self.stdscr.getch()
        except curses.error:
            return InputAction.NONE

        if key == -1:
            return InputAction.NONE
        elif key == curses.KEY_LEFT or key == ord("a") or key == ord("A"):
            return InputAction.LEFT
        elif key == curses.KEY_RIGHT or key == ord("d") or key == ord("D"):
            return InputAction.RIGHT
        elif key == ord(" "):
            return InputAction.SHOOT
        elif key == ord("p") or key == ord("P"):
            return InputAction.PAUSE
        elif key == ord("q") or key == ord("Q"):
            return InputAction.QUIT
        elif key == ord("r") or key == ord("R"):
            return InputAction.RESTART
        elif key == ord("n") or key == ord("N"):
            return InputAction.NEXT_LEVEL

        return InputAction.NONE

    def render(self, game_state: GameState) -> None:
        """Render the entire game state."""
        self.stdscr.erase()

        self._render_border()
        self._render_ui(game_state)

        if game_state.status == GameStatus.PLAYING:
            self._render_game(game_state)
        elif game_state.status == GameStatus.PAUSED:
            self._render_game(game_state)
            self._render_paused()
        elif game_state.status == GameStatus.GAME_OVER:
            self._render_game_over(game_state)
        elif game_state.status == GameStatus.VICTORY:
            self._render_victory(game_state)

        self.stdscr.refresh()

    def _render_border(self) -> None:
        """Render game border."""
        height, width = self.get_screen_size()
        try:
            self.stdscr.border()
        except curses.error:
            pass

    def _render_ui(self, game_state: GameState) -> None:
        """Render score, lives, and level."""
        height, width = self.get_screen_size()
        color = curses.color_pair(COLOR_UI) if curses.has_colors() else 0

        # Score on left
        score_text = f" Score: {game_state.score} "
        self._safe_addstr(1, 2, score_text, color)

        # Level in center
        level_text = f" Level: {game_state.level} "
        center_x = (width - len(level_text)) // 2
        self._safe_addstr(1, center_x, level_text, color)

        # Lives on right
        lives_text = f" Lives: {game_state.lives} "
        self._safe_addstr(1, width - len(lives_text) - 2, lives_text, color)

    def _render_game(self, game_state: GameState) -> None:
        """Render player, enemies, and bullets."""
        self._render_enemies(game_state)
        self._render_player(game_state)
        self._render_bullets(game_state)

    def _render_player(self, game_state: GameState) -> None:
        """Render the player ship."""
        if not game_state.player:
            return

        color = curses.color_pair(COLOR_PLAYER) if curses.has_colors() else 0
        player = game_state.player

        for i, line in enumerate(PLAYER_SPRITE):
            self._safe_addstr(player.pos.y + i, player.pos.x, line, color)

    def _render_enemies(self, game_state: GameState) -> None:
        """Render all living enemies."""
        if not game_state.formation:
            return

        color_map = {
            "squid": COLOR_ENEMY_SQUID,
            "crab": COLOR_ENEMY_CRAB,
            "octopus": COLOR_ENEMY_OCTOPUS,
        }

        for enemy in game_state.formation.get_alive_enemies():
            color_idx = color_map.get(enemy.enemy_type, COLOR_ENEMY_OCTOPUS)
            color = curses.color_pair(color_idx) if curses.has_colors() else 0
            sprite = ENEMY_SPRITES.get(enemy.enemy_type, ENEMY_SPRITES["octopus"])

            for i, line in enumerate(sprite):
                self._safe_addstr(enemy.pos.y + i, enemy.pos.x, line, color)

    def _render_bullets(self, game_state: GameState) -> None:
        """Render all bullets."""
        color = curses.color_pair(COLOR_BULLET) if curses.has_colors() else 0

        # Player bullets
        for bullet in game_state.player_bullets:
            if bullet.active:
                self._safe_addstr(bullet.pos.y, bullet.pos.x, BULLET_SPRITE, color)

        # Enemy bullets
        for bullet in game_state.enemy_bullets:
            if bullet.active:
                self._safe_addstr(
                    bullet.pos.y, bullet.pos.x, ENEMY_BULLET_SPRITE, color
                )

    def _render_paused(self) -> None:
        """Render pause overlay."""
        height, width = self.get_screen_size()
        color = curses.color_pair(COLOR_UI) if curses.has_colors() else 0

        message = " PAUSED - Press P to continue "
        y = height // 2
        x = (width - len(message)) // 2
        self._safe_addstr(y, x, message, color | curses.A_REVERSE)

    def _render_game_over(self, game_state: GameState) -> None:
        """Render game over screen."""
        height, width = self.get_screen_size()
        color = curses.color_pair(COLOR_GAME_OVER) if curses.has_colors() else 0

        lines = [
            "╔════════════════════════════╗",
            "║        GAME OVER           ║",
            f"║    Final Score: {game_state.score:>6}     ║",
            "║                            ║",
            "║  Press R to restart        ║",
            "║  Press Q to quit           ║",
            "╚════════════════════════════╝",
        ]

        start_y = (height - len(lines)) // 2
        for i, line in enumerate(lines):
            x = (width - len(line)) // 2
            self._safe_addstr(start_y + i, x, line, color | curses.A_BOLD)

    def _render_victory(self, game_state: GameState) -> None:
        """Render victory screen."""
        height, width = self.get_screen_size()
        color = curses.color_pair(COLOR_PLAYER) if curses.has_colors() else 0

        lines = [
            "╔════════════════════════════╗",
            "║     LEVEL COMPLETE!        ║",
            f"║    Score: {game_state.score:>6}           ║",
            "║                            ║",
            "║  Press N for next level    ║",
            "║  Press Q to quit           ║",
            "╚════════════════════════════╝",
        ]

        start_y = (height - len(lines)) // 2
        for i, line in enumerate(lines):
            x = (width - len(line)) // 2
            self._safe_addstr(start_y + i, x, line, color | curses.A_BOLD)

    def _safe_addstr(
        self, y: int, x: int, text: str, attr: int = 0
    ) -> None:
        """Safely add a string, handling boundary errors."""
        height, width = self.get_screen_size()
        if y < 0 or y >= height or x < 0:
            return

        # Truncate text if it would go past screen edge
        max_len = width - x - 1
        if max_len <= 0:
            return
        text = text[:max_len]

        try:
            self.stdscr.addstr(y, x, text, attr)
        except curses.error:
            pass  # Ignore errors from writing to last cell

    def cleanup(self) -> None:
        """Clean up curses settings."""
        curses.curs_set(1)
        self.stdscr.nodelay(False)
