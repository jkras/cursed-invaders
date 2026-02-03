"""Integration tests for Space Invaders game."""

import unittest
from game.entities import Position, Bullet
from game.game_state import GameState, GameStatus, InputAction


class TestFullGameLoop(unittest.TestCase):
    """Integration tests for complete game scenarios."""

    def test_shoot_and_destroy_enemy(self):
        """Test complete flow of shooting and destroying an enemy."""
        state = GameState(screen_width=80, screen_height=24)

        # Find an enemy and position player below it
        enemy = state.formation.enemies[0][5]  # Middle enemy
        state.player.pos.x = enemy.pos.x

        initial_score = state.score
        initial_count = state.formation.count_alive()

        # Create bullet that will hit the enemy
        bullet = Bullet(
            pos=Position(enemy.pos.x + 1, enemy.pos.y + 1),
            direction=-1,
        )
        state.player_bullets.append(bullet)

        # Run collision detection
        state._check_collisions()

        # Verify enemy destroyed and score increased
        self.assertFalse(enemy.alive)
        self.assertGreater(state.score, initial_score)
        self.assertEqual(state.formation.count_alive(), initial_count - 1)

    def test_complete_level(self):
        """Test winning a level by destroying all enemies."""
        state = GameState(screen_width=80, screen_height=24)

        # Kill all enemies
        for enemy in state.formation.get_alive_enemies():
            enemy.alive = False
            state.score += enemy.points

        # Check game over conditions
        state._check_game_over()

        self.assertEqual(state.status, GameStatus.VICTORY)

        # Advance to next level
        state.handle_input(InputAction.NEXT_LEVEL)

        self.assertEqual(state.status, GameStatus.PLAYING)
        self.assertEqual(state.level, 2)
        self.assertEqual(state.formation.count_alive(), 55)

    def test_speed_increases_as_enemies_die(self):
        """Test that game speeds up as enemies are destroyed."""
        state = GameState(screen_width=80, screen_height=24)

        initial_interval = state.formation.move_interval

        # Kill 80% of enemies
        alive = state.formation.get_alive_enemies()
        for enemy in alive[:44]:  # Kill 44 of 55
            enemy.alive = False

        state.formation.update_speed(state.initial_enemy_count)

        # Interval should be much smaller (faster)
        self.assertLess(state.formation.move_interval, initial_interval * 0.5)

    def test_player_loses_all_lives(self):
        """Test game over when player loses all lives."""
        state = GameState(screen_width=80, screen_height=24)
        state.lives = 3

        for i in range(3):
            # Create bullet at player position
            bullet = Bullet(
                pos=Position(state.player.pos.x + 1, state.player.pos.y),
                direction=1,
            )
            state.enemy_bullets.append(bullet)
            state._check_collisions()
            state.enemy_bullets = [b for b in state.enemy_bullets if b.active]

        self.assertEqual(state.lives, 0)
        self.assertEqual(state.status, GameStatus.GAME_OVER)

    def test_game_over_and_restart(self):
        """Test restarting after game over."""
        state = GameState(screen_width=80, screen_height=24)

        # Accumulate score
        state.score = 500
        state.lives = 0
        state.status = GameStatus.GAME_OVER

        # Restart
        state.handle_input(InputAction.RESTART)

        self.assertEqual(state.status, GameStatus.PLAYING)
        self.assertEqual(state.score, 0)
        self.assertEqual(state.lives, 3)
        self.assertEqual(state.level, 1)

    def test_enemies_drop_and_reverse(self):
        """Test enemies drop when hitting wall."""
        state = GameState(screen_width=80, screen_height=24)

        # Create small formation near right edge
        state.formation.enemies = []
        state.formation.create_formation(
            start_x=10,
            start_y=state.play_area_top + 2,
            rows=1,
            cols=1,
        )
        # Position enemy at right boundary (pos.x + width >= max_x)
        enemy_width = state.formation.enemies[0][0].width
        state.formation.enemies[0][0].pos.x = state.play_area_right - enemy_width
        state.formation.direction = 1
        state.formation.move_interval = 0.01
        state.initial_enemy_count = 1

        initial_y = state.formation.enemies[0][0].pos.y

        # Update to hit wall
        dropped = state.formation.update(
            delta_time=0.1,
            min_x=state.play_area_left,
            max_x=state.play_area_right,
        )

        self.assertTrue(dropped)
        self.assertEqual(state.formation.direction, -1)
        self.assertGreater(state.formation.enemies[0][0].pos.y, initial_y)

    def test_multiple_levels_increase_difficulty(self):
        """Test that higher levels are more difficult."""
        state = GameState(screen_width=80, screen_height=24)

        level1_interval = state.formation.move_interval

        # Go to level 2
        state.level = 2
        state.init_level()

        level2_interval = state.formation.move_interval

        # Level 2 should be faster
        self.assertLess(level2_interval, level1_interval)

    def test_pause_and_resume(self):
        """Test pausing and resuming game."""
        state = GameState(screen_width=80, screen_height=24)

        # Add bullet
        bullet = Bullet(pos=Position(40, 15), direction=-1)
        state.player_bullets.append(bullet)
        initial_y = bullet.pos.y

        # Pause
        state.handle_input(InputAction.PAUSE)
        self.assertEqual(state.status, GameStatus.PAUSED)

        # Update shouldn't move bullet
        state.update(delta_time=0.1)
        self.assertEqual(bullet.pos.y, initial_y)

        # Resume
        state.handle_input(InputAction.PAUSE)
        self.assertEqual(state.status, GameStatus.PLAYING)

        # Now update should move bullet
        state.update(delta_time=0.1)
        self.assertNotEqual(bullet.pos.y, initial_y)

    def test_enemy_shooting(self):
        """Test enemies can shoot."""
        state = GameState(screen_width=80, screen_height=24)

        self.assertEqual(len(state.enemy_bullets), 0)

        # Trigger enemy shot
        state.enemy_shoot()

        self.assertEqual(len(state.enemy_bullets), 1)
        self.assertEqual(state.enemy_bullets[0].direction, 1)  # Moving down


class TestBoundaryConditions(unittest.TestCase):
    """Tests for edge cases and boundary conditions."""

    def test_player_stays_in_bounds_left(self):
        """Test player can't move past left boundary."""
        state = GameState(screen_width=80, screen_height=24)

        # Move player to left edge
        state.player.pos.x = state.play_area_left

        state.handle_input(InputAction.LEFT)

        self.assertEqual(state.player.pos.x, state.play_area_left)

    def test_player_stays_in_bounds_right(self):
        """Test player can't move past right boundary."""
        state = GameState(screen_width=80, screen_height=24)

        # Move player to right edge
        state.player.pos.x = state.play_area_right - state.player.width

        state.handle_input(InputAction.RIGHT)

        self.assertLessEqual(
            state.player.pos.x + state.player.width, state.play_area_right
        )

    def test_max_enemy_bullets(self):
        """Test max enemy bullets limit."""
        state = GameState(screen_width=80, screen_height=24)

        # Shoot max bullets
        from game.constants import MAX_ENEMY_BULLETS

        for _ in range(MAX_ENEMY_BULLETS + 2):
            state.enemy_shoot()

        self.assertEqual(len(state.enemy_bullets), MAX_ENEMY_BULLETS)

    def test_no_enemies_no_crash(self):
        """Test game handles no enemies gracefully."""
        state = GameState(screen_width=80, screen_height=24)

        # Kill all enemies
        for enemy in state.formation.get_alive_enemies():
            enemy.alive = False

        # These should not crash
        state.formation.get_bottom_enemies()
        state.formation.get_lowest_y()
        state.formation.update(delta_time=0.1, min_x=0, max_x=80)
        state.enemy_shoot()


if __name__ == "__main__":
    unittest.main()
