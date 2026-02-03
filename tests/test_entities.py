"""Unit tests for game entities."""

import unittest
from game.entities import Position, Player, Bullet, Enemy, EnemyFormation


class TestPosition(unittest.TestCase):
    """Tests for Position dataclass."""

    def test_create_position(self):
        """Test creating a position."""
        pos = Position(10, 20)
        self.assertEqual(pos.x, 10)
        self.assertEqual(pos.y, 20)

    def test_move(self):
        """Test moving a position."""
        pos = Position(10, 20)
        new_pos = pos.move(5, -3)
        self.assertEqual(new_pos.x, 15)
        self.assertEqual(new_pos.y, 17)
        # Original unchanged
        self.assertEqual(pos.x, 10)
        self.assertEqual(pos.y, 20)

    def test_copy(self):
        """Test copying a position."""
        pos = Position(10, 20)
        copy = pos.copy()
        self.assertEqual(copy.x, 10)
        self.assertEqual(copy.y, 20)
        # Modify copy, original unchanged
        copy.x = 50
        self.assertEqual(pos.x, 10)


class TestPlayer(unittest.TestCase):
    """Tests for Player entity."""

    def test_create_player(self):
        """Test creating a player."""
        player = Player(pos=Position(40, 20))
        self.assertEqual(player.pos.x, 40)
        self.assertEqual(player.pos.y, 20)
        self.assertEqual(player.width, 3)
        self.assertEqual(player.height, 2)

    def test_move_left(self):
        """Test player moving left."""
        player = Player(pos=Position(40, 20))
        player.move_left(min_x=0)
        self.assertEqual(player.pos.x, 39)

    def test_move_left_boundary(self):
        """Test player can't move past left boundary."""
        player = Player(pos=Position(5, 20))
        player.move_left(min_x=5)
        self.assertEqual(player.pos.x, 5)

    def test_move_right(self):
        """Test player moving right."""
        player = Player(pos=Position(40, 20))
        player.move_right(max_x=80)
        self.assertEqual(player.pos.x, 41)

    def test_move_right_boundary(self):
        """Test player can't move past right boundary."""
        player = Player(pos=Position(77, 20))  # 77 + 3 = 80 (at boundary)
        player.move_right(max_x=80)
        self.assertEqual(player.pos.x, 77)

    def test_gun_position(self):
        """Test gun position is center-top of player."""
        player = Player(pos=Position(40, 20))
        gun = player.gun_position()
        self.assertEqual(gun.x, 41)  # 40 + 3//2 = 41
        self.assertEqual(gun.y, 19)  # 20 - 1 = 19

    def test_get_rect(self):
        """Test getting collision rect."""
        player = Player(pos=Position(40, 20))
        rect = player.get_rect()
        self.assertEqual(rect, (40, 20, 3, 2))


class TestBullet(unittest.TestCase):
    """Tests for Bullet entity."""

    def test_create_bullet(self):
        """Test creating a bullet."""
        bullet = Bullet(pos=Position(40, 15), direction=-1)
        self.assertEqual(bullet.pos.x, 40)
        self.assertEqual(bullet.pos.y, 15)
        self.assertEqual(bullet.direction, -1)
        self.assertTrue(bullet.active)

    def test_update_up(self):
        """Test bullet moving up."""
        bullet = Bullet(pos=Position(40, 15), direction=-1)
        bullet.update()
        self.assertEqual(bullet.pos.y, 14)

    def test_update_down(self):
        """Test bullet moving down."""
        bullet = Bullet(pos=Position(40, 15), direction=1)
        bullet.update()
        self.assertEqual(bullet.pos.y, 16)

    def test_is_off_screen_top(self):
        """Test bullet off screen at top."""
        bullet = Bullet(pos=Position(40, 2), direction=-1)
        self.assertTrue(bullet.is_off_screen(min_y=3, max_y=20))

    def test_is_off_screen_bottom(self):
        """Test bullet off screen at bottom."""
        bullet = Bullet(pos=Position(40, 21), direction=1)
        self.assertTrue(bullet.is_off_screen(min_y=3, max_y=20))

    def test_not_off_screen(self):
        """Test bullet still on screen."""
        bullet = Bullet(pos=Position(40, 10), direction=-1)
        self.assertFalse(bullet.is_off_screen(min_y=3, max_y=20))


class TestEnemy(unittest.TestCase):
    """Tests for Enemy entity."""

    def test_create_enemy(self):
        """Test creating an enemy."""
        enemy = Enemy(pos=Position(20, 5), enemy_type="squid")
        self.assertEqual(enemy.pos.x, 20)
        self.assertEqual(enemy.pos.y, 5)
        self.assertEqual(enemy.enemy_type, "squid")
        self.assertTrue(enemy.alive)

    def test_enemy_points(self):
        """Test enemy point values."""
        squid = Enemy(pos=Position(0, 0), enemy_type="squid")
        crab = Enemy(pos=Position(0, 0), enemy_type="crab")
        octopus = Enemy(pos=Position(0, 0), enemy_type="octopus")

        self.assertEqual(squid.points, 30)
        self.assertEqual(crab.points, 20)
        self.assertEqual(octopus.points, 10)

    def test_gun_position(self):
        """Test enemy gun position."""
        enemy = Enemy(pos=Position(20, 5), enemy_type="crab")
        gun = enemy.gun_position()
        self.assertEqual(gun.x, 21)  # 20 + 3//2 = 21
        self.assertEqual(gun.y, 7)  # 5 + 2 = 7

    def test_get_rect(self):
        """Test getting collision rect."""
        enemy = Enemy(pos=Position(20, 5), enemy_type="crab")
        rect = enemy.get_rect()
        self.assertEqual(rect, (20, 5, 3, 2))


class TestEnemyFormation(unittest.TestCase):
    """Tests for EnemyFormation."""

    def test_create_formation(self):
        """Test creating an enemy formation."""
        formation = EnemyFormation()
        formation.create_formation(start_x=10, start_y=5)

        self.assertEqual(len(formation.enemies), 5)  # 5 rows
        self.assertEqual(len(formation.enemies[0]), 11)  # 11 columns
        self.assertEqual(formation.direction, 1)

    def test_get_alive_enemies(self):
        """Test getting alive enemies."""
        formation = EnemyFormation()
        formation.create_formation(start_x=10, start_y=5)

        alive = formation.get_alive_enemies()
        self.assertEqual(len(alive), 55)  # 5 * 11

    def test_count_alive(self):
        """Test counting alive enemies."""
        formation = EnemyFormation()
        formation.create_formation(start_x=10, start_y=5)

        self.assertEqual(formation.count_alive(), 55)

        # Kill some enemies
        formation.enemies[0][0].alive = False
        formation.enemies[0][1].alive = False
        self.assertEqual(formation.count_alive(), 53)

    def test_update_moves_enemies(self):
        """Test that update moves enemies horizontally."""
        formation = EnemyFormation()
        formation.create_formation(start_x=10, start_y=5)
        formation.move_interval = 0.1

        initial_x = formation.enemies[0][0].pos.x

        # Update with enough time to trigger a move
        formation.update(delta_time=0.15, min_x=0, max_x=100)

        new_x = formation.enemies[0][0].pos.x
        self.assertEqual(new_x, initial_x + 1)  # Moved right

    def test_update_direction_change(self):
        """Test that enemies change direction at boundaries."""
        formation = EnemyFormation()
        formation.create_formation(start_x=10, start_y=5, rows=1, cols=1)
        formation.move_interval = 0.01

        # Position enemy near right boundary
        formation.enemies[0][0].pos.x = 95

        # This should trigger direction change
        dropped = formation.update(delta_time=0.1, min_x=0, max_x=98)

        self.assertTrue(dropped)
        self.assertEqual(formation.direction, -1)  # Now moving left

    def test_get_bottom_enemies(self):
        """Test getting bottom enemies for shooting."""
        formation = EnemyFormation()
        formation.create_formation(start_x=10, start_y=5, rows=3, cols=3)

        bottom = formation.get_bottom_enemies()
        self.assertEqual(len(bottom), 3)  # One per column

        # Kill bottom row, should get middle row now
        for col in range(3):
            formation.enemies[2][col].alive = False

        bottom = formation.get_bottom_enemies()
        self.assertEqual(len(bottom), 3)
        for enemy in bottom:
            self.assertEqual(enemy.enemy_type, "crab")  # Row 1 is crab

    def test_get_lowest_y(self):
        """Test getting lowest y position."""
        formation = EnemyFormation()
        formation.create_formation(start_x=10, start_y=5, rows=3, cols=3)

        # Bottom row at y=5 + 2*2 = 9, height is 2, so lowest = 11
        lowest = formation.get_lowest_y()
        self.assertEqual(lowest, 11)

    def test_update_speed(self):
        """Test speed increases as enemies die."""
        formation = EnemyFormation()
        formation.create_formation(start_x=10, start_y=5)
        initial_interval = formation.move_interval

        # Kill half the enemies
        alive = formation.get_alive_enemies()
        for enemy in alive[:27]:
            enemy.alive = False

        formation.update_speed(initial_count=55)

        # Speed should have increased (interval decreased)
        self.assertLess(formation.move_interval, initial_interval)


if __name__ == "__main__":
    unittest.main()
