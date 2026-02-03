"""Game state and logic for Space Invaders."""

import random
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import List, Optional, Tuple

from .constants import (
    GAME_AREA_TOP,
    GAME_AREA_LEFT,
    GAME_AREA_RIGHT_MARGIN,
    GAME_AREA_BOTTOM_MARGIN,
    PLAYER_START_LIVES,
    PLAYER_WIDTH,
    MAX_PLAYER_BULLETS,
    MAX_ENEMY_BULLETS,
    ENEMY_COLS,
    ENEMY_ROWS,
    ENEMY_HORIZONTAL_SPACING,
    INITIAL_ENEMY_MOVE_INTERVAL,
    ENEMY_SHOOT_INTERVAL,
    BULLET_MOVE_INTERVAL,
)
from .entities import Position, Player, Bullet, Enemy, EnemyFormation


class GameStatus(Enum):
    """Current game status."""

    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()


class InputAction(Enum):
    """Player input actions."""

    NONE = auto()
    LEFT = auto()
    RIGHT = auto()
    SHOOT = auto()
    PAUSE = auto()
    QUIT = auto()
    RESTART = auto()
    NEXT_LEVEL = auto()


@dataclass
class GameState:
    """Manages all game state and logic."""

    screen_width: int
    screen_height: int
    player: Optional[Player] = None
    formation: Optional[EnemyFormation] = None
    player_bullets: List[Bullet] = field(default_factory=list)
    enemy_bullets: List[Bullet] = field(default_factory=list)
    score: int = 0
    lives: int = PLAYER_START_LIVES
    level: int = 1
    status: GameStatus = GameStatus.PLAYING
    initial_enemy_count: int = 0
    time_since_enemy_shot: float = 0.0
    time_since_bullet_move: float = 0.0

    def __post_init__(self):
        """Initialize game entities."""
        self.init_level()

    @property
    def play_area_left(self) -> int:
        """Left boundary of play area."""
        return GAME_AREA_LEFT

    @property
    def play_area_right(self) -> int:
        """Right boundary of play area."""
        return self.screen_width - GAME_AREA_RIGHT_MARGIN

    @property
    def play_area_top(self) -> int:
        """Top boundary of play area."""
        return GAME_AREA_TOP

    @property
    def play_area_bottom(self) -> int:
        """Bottom boundary of play area."""
        return self.screen_height - GAME_AREA_BOTTOM_MARGIN

    def init_level(self) -> None:
        """Initialize or reset the current level."""
        # Create player at bottom center
        player_x = (self.screen_width - PLAYER_WIDTH) // 2
        player_y = self.play_area_bottom - 2
        self.player = Player(pos=Position(player_x, player_y))

        # Create enemy formation at top
        formation_width = ENEMY_COLS * ENEMY_HORIZONTAL_SPACING
        start_x = (self.screen_width - formation_width) // 2
        start_y = self.play_area_top + 1

        self.formation = EnemyFormation()
        self.formation.create_formation(start_x, start_y)
        self.formation.move_interval = max(
            0.1, INITIAL_ENEMY_MOVE_INTERVAL - (self.level - 1) * 0.05
        )

        self.initial_enemy_count = self.formation.count_alive()
        self.player_bullets = []
        self.enemy_bullets = []
        self.time_since_enemy_shot = 0.0
        self.time_since_bullet_move = 0.0
        self.status = GameStatus.PLAYING

    def handle_input(self, action: InputAction) -> bool:
        """
        Handle player input.
        Returns True if game should quit.
        """
        if action == InputAction.QUIT:
            return True

        if action == InputAction.RESTART:
            if self.status == GameStatus.GAME_OVER:
                self.reset_game()
            return False

        if action == InputAction.NEXT_LEVEL:
            if self.status == GameStatus.VICTORY:
                self.level += 1
                self.init_level()
            return False

        if action == InputAction.PAUSE:
            if self.status == GameStatus.PLAYING:
                self.status = GameStatus.PAUSED
            elif self.status == GameStatus.PAUSED:
                self.status = GameStatus.PLAYING
            return False

        if self.status != GameStatus.PLAYING:
            return False

        if action == InputAction.LEFT and self.player:
            self.player.move_left(self.play_area_left)
        elif action == InputAction.RIGHT and self.player:
            self.player.move_right(self.play_area_right)
        elif action == InputAction.SHOOT:
            self.player_shoot()

        return False

    def player_shoot(self) -> None:
        """Fire a bullet from the player if allowed."""
        if not self.player:
            return
        if len(self.player_bullets) >= MAX_PLAYER_BULLETS:
            return

        gun_pos = self.player.gun_position()
        bullet = Bullet(pos=gun_pos, direction=-1)
        self.player_bullets.append(bullet)

    def enemy_shoot(self) -> None:
        """Fire a bullet from a random bottom enemy."""
        if not self.formation:
            return
        if len(self.enemy_bullets) >= MAX_ENEMY_BULLETS:
            return

        bottom_enemies = self.formation.get_bottom_enemies()
        if not bottom_enemies:
            return

        shooter = random.choice(bottom_enemies)
        gun_pos = shooter.gun_position()
        bullet = Bullet(pos=gun_pos, direction=1)
        self.enemy_bullets.append(bullet)

    def update(self, delta_time: float) -> None:
        """Update game state."""
        if self.status != GameStatus.PLAYING:
            return

        # Update bullets
        self.time_since_bullet_move += delta_time
        if self.time_since_bullet_move >= BULLET_MOVE_INTERVAL:
            self.time_since_bullet_move = 0.0
            self._update_bullets()

        # Update enemy formation
        if self.formation:
            self.formation.update(
                delta_time, self.play_area_left, self.play_area_right
            )
            self.formation.update_speed(self.initial_enemy_count)

        # Enemy shooting
        self.time_since_enemy_shot += delta_time
        shoot_interval = max(0.5, ENEMY_SHOOT_INTERVAL - (self.level - 1) * 0.2)
        if self.time_since_enemy_shot >= shoot_interval:
            self.time_since_enemy_shot = 0.0
            self.enemy_shoot()

        # Check collisions
        self._check_collisions()

        # Check win/lose conditions
        self._check_game_over()

    def _update_bullets(self) -> None:
        """Move bullets and remove off-screen ones."""
        # Update player bullets
        for bullet in self.player_bullets:
            bullet.update()
        self.player_bullets = [
            b
            for b in self.player_bullets
            if not b.is_off_screen(self.play_area_top, self.play_area_bottom)
            and b.active
        ]

        # Update enemy bullets
        for bullet in self.enemy_bullets:
            bullet.update()
        self.enemy_bullets = [
            b
            for b in self.enemy_bullets
            if not b.is_off_screen(self.play_area_top, self.play_area_bottom)
            and b.active
        ]

    def _point_in_rect(
        self, px: int, py: int, rect: Tuple[int, int, int, int]
    ) -> bool:
        """Check if point (px, py) is inside rect (x, y, w, h)."""
        x, y, w, h = rect
        return x <= px < x + w and y <= py < y + h

    def _check_collisions(self) -> None:
        """Check and handle all collisions."""
        if not self.formation or not self.player:
            return

        # Player bullets vs enemies
        for bullet in self.player_bullets:
            if not bullet.active:
                continue
            for enemy in self.formation.get_alive_enemies():
                if self._point_in_rect(
                    bullet.pos.x, bullet.pos.y, enemy.get_rect()
                ):
                    bullet.active = False
                    enemy.alive = False
                    self.score += enemy.points
                    break

        # Enemy bullets vs player
        player_rect = self.player.get_rect()
        for bullet in self.enemy_bullets:
            if not bullet.active:
                continue
            if self._point_in_rect(bullet.pos.x, bullet.pos.y, player_rect):
                bullet.active = False
                self.lives -= 1
                if self.lives <= 0:
                    self.status = GameStatus.GAME_OVER
                break

    def _check_game_over(self) -> None:
        """Check win/lose conditions."""
        if not self.formation:
            return

        # Victory: all enemies dead
        if self.formation.count_alive() == 0:
            self.status = GameStatus.VICTORY
            return

        # Game over: enemies reached bottom
        lowest_y = self.formation.get_lowest_y()
        if self.player and lowest_y >= self.player.pos.y:
            self.status = GameStatus.GAME_OVER

    def reset_game(self) -> None:
        """Reset entire game to initial state."""
        self.score = 0
        self.lives = PLAYER_START_LIVES
        self.level = 1
        self.init_level()
