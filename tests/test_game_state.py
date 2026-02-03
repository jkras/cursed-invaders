"""Unit tests for game state and logic."""

import unittest
from game.entities import Position, Player, Bullet, Enemy, EnemyFormation
from game.game_state import GameState, GameStatus, InputAction


class TestGameState(unittest.TestCase):
    """Tests for GameState class."""

    def test_create_game_state(self):
        """Test creating a game state."""
        state = GameState(screen_width=80, screen_height=24)

        self.assertIsNotNone(state.player)
        self.assertIsNotNone(state.formation)
        self.assertEqual(state.score, 0)
        self.assertEqual(state.lives, 3)
        self.assertEqual(state.level, 1)
        self.assertEqual(state.status, GameStatus.PLAYING)

    def test_player_positioned_at_bottom(self):
        """Test player starts at bottom center."""
        state = GameState(screen_width=80, screen_height=24)

        # Player should be near bottom
        self.assertGreater(state.player.pos.y, state.screen_height // 2)

        # Player should be near center
        center = state.screen_width // 2
        self.assertAlmostEqual(state.player.pos.x, center, delta=5)

    def test_formation_created(self):
        """Test enemy formation is created."""
        state = GameState(screen_width=80, screen_height=24)

        self.assertEqual(state.initial_enemy_count, 55)
        self.assertEqual(state.formation.count_alive(), 55)

    def test_handle_input_move_left(self):
        """Test left input moves player."""
        state = GameState(screen_width=80, screen_height=24)
        initial_x = state.player.pos.x

        state.handle_input(InputAction.LEFT)

        self.assertEqual(state.player.pos.x, initial_x - 1)

    def test_handle_input_move_right(self):
        """Test right input moves player."""
        state = GameState(screen_width=80, screen_height=24)
        initial_x = state.player.pos.x

        state.handle_input(InputAction.RIGHT)

        self.assertEqual(state.player.pos.x, initial_x + 1)

    def test_handle_input_shoot(self):
        """Test shoot input creates bullet."""
        state = GameState(screen_width=80, screen_height=24)

        self.assertEqual(len(state.player_bullets), 0)

        state.handle_input(InputAction.SHOOT)

        self.assertEqual(len(state.player_bullets), 1)
        self.assertEqual(state.player_bullets[0].direction, -1)

    def test_handle_input_shoot_max_bullets(self):
        """Test can't shoot when at max bullets."""
        state = GameState(screen_width=80, screen_height=24)

        # Shoot 3 times (max)
        for _ in range(3):
            state.handle_input(InputAction.SHOOT)

        self.assertEqual(len(state.player_bullets), 3)

        # Try to shoot again
        state.handle_input(InputAction.SHOOT)

        self.assertEqual(len(state.player_bullets), 3)  # Still 3

    def test_handle_input_pause(self):
        """Test pause toggles game status."""
        state = GameState(screen_width=80, screen_height=24)

        self.assertEqual(state.status, GameStatus.PLAYING)

        state.handle_input(InputAction.PAUSE)
        self.assertEqual(state.status, GameStatus.PAUSED)

        state.handle_input(InputAction.PAUSE)
        self.assertEqual(state.status, GameStatus.PLAYING)

    def test_handle_input_quit(self):
        """Test quit returns True."""
        state = GameState(screen_width=80, screen_height=24)

        result = state.handle_input(InputAction.QUIT)

        self.assertTrue(result)

    def test_handle_input_ignored_when_paused(self):
        """Test movement ignored when paused."""
        state = GameState(screen_width=80, screen_height=24)
        state.status = GameStatus.PAUSED
        initial_x = state.player.pos.x

        state.handle_input(InputAction.LEFT)

        self.assertEqual(state.player.pos.x, initial_x)  # Unchanged

    def test_handle_input_restart_on_game_over(self):
        """Test restart works on game over."""
        state = GameState(screen_width=80, screen_height=24)
        state.status = GameStatus.GAME_OVER
        state.score = 500
        state.lives = 0

        state.handle_input(InputAction.RESTART)

        self.assertEqual(state.status, GameStatus.PLAYING)
        self.assertEqual(state.score, 0)
        self.assertEqual(state.lives, 3)

    def test_handle_input_next_level_on_victory(self):
        """Test next level works on victory."""
        state = GameState(screen_width=80, screen_height=24)
        state.status = GameStatus.VICTORY
        state.level = 1

        state.handle_input(InputAction.NEXT_LEVEL)

        self.assertEqual(state.status, GameStatus.PLAYING)
        self.assertEqual(state.level, 2)


class TestCollisions(unittest.TestCase):
    """Tests for collision detection."""

    def test_point_in_rect_inside(self):
        """Test point inside rect."""
        state = GameState(screen_width=80, screen_height=24)

        result = state._point_in_rect(5, 5, (3, 3, 5, 5))

        self.assertTrue(result)

    def test_point_in_rect_outside(self):
        """Test point outside rect."""
        state = GameState(screen_width=80, screen_height=24)

        result = state._point_in_rect(0, 0, (3, 3, 5, 5))

        self.assertFalse(result)

    def test_point_in_rect_edge(self):
        """Test point on edge of rect."""
        state = GameState(screen_width=80, screen_height=24)

        # On left edge (inside)
        result = state._point_in_rect(3, 5, (3, 3, 5, 5))
        self.assertTrue(result)

        # On right edge (outside - exclusive)
        result = state._point_in_rect(8, 5, (3, 3, 5, 5))
        self.assertFalse(result)

    def test_bullet_hits_enemy(self):
        """Test player bullet destroys enemy."""
        state = GameState(screen_width=80, screen_height=24)

        # Get first enemy
        enemy = state.formation.enemies[0][0]
        enemy_pos = enemy.pos.copy()

        # Create bullet at enemy position
        bullet = Bullet(pos=Position(enemy_pos.x + 1, enemy_pos.y + 1), direction=-1)
        state.player_bullets.append(bullet)

        initial_score = state.score

        # Run collision check
        state._check_collisions()

        # Enemy should be dead
        self.assertFalse(enemy.alive)
        # Bullet should be inactive
        self.assertFalse(bullet.active)
        # Score should increase
        self.assertGreater(state.score, initial_score)

    def test_enemy_bullet_hits_player(self):
        """Test enemy bullet damages player."""
        state = GameState(screen_width=80, screen_height=24)

        # Create bullet at player position
        player_pos = state.player.pos
        bullet = Bullet(pos=Position(player_pos.x + 1, player_pos.y), direction=1)
        state.enemy_bullets.append(bullet)

        initial_lives = state.lives

        # Run collision check
        state._check_collisions()

        # Player should lose a life
        self.assertEqual(state.lives, initial_lives - 1)
        # Bullet should be inactive
        self.assertFalse(bullet.active)


class TestGameOver(unittest.TestCase):
    """Tests for game over conditions."""

    def test_game_over_no_lives(self):
        """Test game over when lives reach 0."""
        state = GameState(screen_width=80, screen_height=24)
        state.lives = 1

        # Create bullet at player position
        player_pos = state.player.pos
        bullet = Bullet(pos=Position(player_pos.x + 1, player_pos.y), direction=1)
        state.enemy_bullets.append(bullet)

        state._check_collisions()

        self.assertEqual(state.status, GameStatus.GAME_OVER)

    def test_game_over_enemies_reach_bottom(self):
        """Test game over when enemies reach player."""
        state = GameState(screen_width=80, screen_height=24)

        # Move all enemies to player level
        for enemy in state.formation.get_alive_enemies():
            enemy.pos.y = state.player.pos.y

        state._check_game_over()

        self.assertEqual(state.status, GameStatus.GAME_OVER)

    def test_victory_all_enemies_dead(self):
        """Test victory when all enemies destroyed."""
        state = GameState(screen_width=80, screen_height=24)

        # Kill all enemies
        for enemy in state.formation.get_alive_enemies():
            enemy.alive = False

        state._check_game_over()

        self.assertEqual(state.status, GameStatus.VICTORY)


class TestUpdate(unittest.TestCase):
    """Tests for game update logic."""

    def test_update_moves_bullets(self):
        """Test update moves bullets."""
        state = GameState(screen_width=80, screen_height=24)

        # Add a bullet
        bullet = Bullet(pos=Position(40, 15), direction=-1)
        state.player_bullets.append(bullet)

        initial_y = bullet.pos.y

        # Update with enough time to trigger bullet movement
        state.update(delta_time=0.05)

        self.assertLess(bullet.pos.y, initial_y)

    def test_update_removes_offscreen_bullets(self):
        """Test update removes off-screen bullets."""
        state = GameState(screen_width=80, screen_height=24)

        # Add a bullet near top
        bullet = Bullet(pos=Position(40, 2), direction=-1)
        state.player_bullets.append(bullet)

        # Update to move bullet off screen
        for _ in range(10):
            state.update(delta_time=0.1)

        # Bullet should be removed
        self.assertEqual(len(state.player_bullets), 0)

    def test_update_paused_does_nothing(self):
        """Test update does nothing when paused."""
        state = GameState(screen_width=80, screen_height=24)
        state.status = GameStatus.PAUSED

        # Add a bullet
        bullet = Bullet(pos=Position(40, 15), direction=-1)
        state.player_bullets.append(bullet)
        initial_y = bullet.pos.y

        state.update(delta_time=0.1)

        self.assertEqual(bullet.pos.y, initial_y)  # Unchanged


class TestReset(unittest.TestCase):
    """Tests for game reset."""

    def test_reset_game(self):
        """Test full game reset."""
        state = GameState(screen_width=80, screen_height=24)

        # Modify state
        state.score = 1000
        state.lives = 1
        state.level = 3
        state.status = GameStatus.GAME_OVER

        state.reset_game()

        self.assertEqual(state.score, 0)
        self.assertEqual(state.lives, 3)
        self.assertEqual(state.level, 1)
        self.assertEqual(state.status, GameStatus.PLAYING)
        self.assertEqual(state.formation.count_alive(), 55)


if __name__ == "__main__":
    unittest.main()
