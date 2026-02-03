"""Game entities for Space Invaders."""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple
from .constants import (
    PLAYER_WIDTH,
    PLAYER_HEIGHT,
    PLAYER_SPEED,
    ENEMY_WIDTH,
    ENEMY_HEIGHT,
    ENEMY_POINTS,
    ENEMY_ROW_TYPES,
    ENEMY_COLS,
    ENEMY_ROWS,
    ENEMY_HORIZONTAL_SPACING,
    ENEMY_VERTICAL_SPACING,
    ENEMY_DROP_AMOUNT,
    BULLET_SPEED,
)


@dataclass
class Position:
    """A 2D position."""

    x: int
    y: int

    def move(self, dx: int, dy: int) -> "Position":
        """Return a new position moved by (dx, dy)."""
        return Position(self.x + dx, self.y + dy)

    def copy(self) -> "Position":
        """Return a copy of this position."""
        return Position(self.x, self.y)


@dataclass
class Player:
    """The player's ship."""

    pos: Position
    width: int = PLAYER_WIDTH
    height: int = PLAYER_HEIGHT
    speed: int = PLAYER_SPEED

    def move_left(self, min_x: int) -> None:
        """Move player left, respecting boundary."""
        if self.pos.x > min_x:
            self.pos.x -= self.speed

    def move_right(self, max_x: int) -> None:
        """Move player right, respecting boundary."""
        if self.pos.x + self.width < max_x:
            self.pos.x += self.speed

    def gun_position(self) -> Position:
        """Return position where bullets should spawn."""
        return Position(self.pos.x + self.width // 2, self.pos.y - 1)

    def get_rect(self) -> Tuple[int, int, int, int]:
        """Return (x, y, width, height) for collision detection."""
        return (self.pos.x, self.pos.y, self.width, self.height)


@dataclass
class Bullet:
    """A bullet (player or enemy)."""

    pos: Position
    direction: int  # -1 for up (player), 1 for down (enemy)
    speed: int = BULLET_SPEED
    active: bool = True

    def update(self) -> None:
        """Move the bullet in its direction."""
        self.pos.y += self.direction * self.speed

    def is_off_screen(self, min_y: int, max_y: int) -> bool:
        """Check if bullet has left the play area."""
        return self.pos.y < min_y or self.pos.y > max_y


@dataclass
class Enemy:
    """An enemy invader."""

    pos: Position
    enemy_type: str
    alive: bool = True
    width: int = ENEMY_WIDTH
    height: int = ENEMY_HEIGHT

    @property
    def points(self) -> int:
        """Return point value for this enemy type."""
        return ENEMY_POINTS.get(self.enemy_type, 10)

    def get_rect(self) -> Tuple[int, int, int, int]:
        """Return (x, y, width, height) for collision detection."""
        return (self.pos.x, self.pos.y, self.width, self.height)

    def gun_position(self) -> Position:
        """Return position where bullets should spawn."""
        return Position(self.pos.x + self.width // 2, self.pos.y + self.height)


@dataclass
class EnemyFormation:
    """Manages the grid of enemies."""

    enemies: List[List[Optional[Enemy]]] = field(default_factory=list)
    direction: int = 1  # 1 for right, -1 for left
    move_interval: float = 0.5
    time_since_move: float = 0.0

    def create_formation(
        self, start_x: int, start_y: int, rows: int = ENEMY_ROWS, cols: int = ENEMY_COLS
    ) -> None:
        """Create the initial enemy formation."""
        self.enemies = []
        for row in range(rows):
            enemy_row = []
            enemy_type = ENEMY_ROW_TYPES[row] if row < len(ENEMY_ROW_TYPES) else "octopus"
            for col in range(cols):
                x = start_x + col * ENEMY_HORIZONTAL_SPACING
                y = start_y + row * ENEMY_VERTICAL_SPACING
                enemy_row.append(Enemy(pos=Position(x, y), enemy_type=enemy_type))
            self.enemies.append(enemy_row)

    def get_alive_enemies(self) -> List[Enemy]:
        """Return list of all living enemies."""
        alive = []
        for row in self.enemies:
            for enemy in row:
                if enemy and enemy.alive:
                    alive.append(enemy)
        return alive

    def count_alive(self) -> int:
        """Return count of living enemies."""
        return len(self.get_alive_enemies())

    def update(self, delta_time: float, min_x: int, max_x: int) -> bool:
        """
        Update enemy positions based on timing.
        Returns True if enemies dropped down.
        """
        self.time_since_move += delta_time
        if self.time_since_move < self.move_interval:
            return False

        self.time_since_move = 0.0
        alive = self.get_alive_enemies()
        if not alive:
            return False

        # Check if we need to change direction
        should_drop = False
        for enemy in alive:
            if self.direction > 0 and enemy.pos.x + enemy.width >= max_x:
                should_drop = True
                break
            elif self.direction < 0 and enemy.pos.x <= min_x:
                should_drop = True
                break

        if should_drop:
            # Drop down and reverse direction
            for enemy in alive:
                enemy.pos.y += ENEMY_DROP_AMOUNT
            self.direction *= -1
            return True
        else:
            # Move horizontally
            for enemy in alive:
                enemy.pos.x += self.direction
            return False

    def get_bottom_enemies(self) -> List[Enemy]:
        """Return the bottom-most enemy in each column (for shooting)."""
        bottom_enemies = []
        if not self.enemies:
            return bottom_enemies

        cols = len(self.enemies[0]) if self.enemies else 0
        for col in range(cols):
            # Check from bottom row up
            for row in range(len(self.enemies) - 1, -1, -1):
                enemy = self.enemies[row][col]
                if enemy and enemy.alive:
                    bottom_enemies.append(enemy)
                    break
        return bottom_enemies

    def get_lowest_y(self) -> int:
        """Return the y position of the lowest enemy."""
        alive = self.get_alive_enemies()
        if not alive:
            return 0
        return max(enemy.pos.y + enemy.height for enemy in alive)

    def update_speed(self, initial_count: int) -> None:
        """Increase speed as fewer enemies remain."""
        alive = self.count_alive()
        if alive == 0 or initial_count == 0:
            return

        from .constants import INITIAL_ENEMY_MOVE_INTERVAL, MIN_ENEMY_MOVE_INTERVAL

        # Speed increases as enemies die
        ratio = alive / initial_count
        self.move_interval = max(
            MIN_ENEMY_MOVE_INTERVAL,
            MIN_ENEMY_MOVE_INTERVAL
            + (INITIAL_ENEMY_MOVE_INTERVAL - MIN_ENEMY_MOVE_INTERVAL) * ratio,
        )
