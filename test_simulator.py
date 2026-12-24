"""Basic regression tests for the first FloodFillRase version."""
import unittest

from maze import Maze
from robot import Mouse
from algorithms import flood_fill


class FloodFillRaseTests(unittest.TestCase):
    def test_generated_maze_is_connected(self):
        maze = Maze(16, 16, seed=123)
        path = maze.shortest_path(maze.start, maze.goals)
        self.assertTrue(path)
        self.assertIn(path[-1], maze.goals)

    def test_flood_fill_assigns_zero_to_goals(self):
        maze = Maze(8, 8, seed=5)
        mouse = Mouse(maze)
        distances = flood_fill(maze.width, maze.height, maze.goals, mouse.known_walls)
        for goal in maze.goals:
            self.assertEqual(distances[goal], 0)

    def test_online_mouse_reaches_goal_without_full_map_input(self):
        maze = Maze(8, 8, seed=42)
        mouse = Mouse(maze)
        success = mouse.online_run()
        self.assertTrue(success)
        self.assertIn(mouse.position, maze.goals)
        self.assertLessEqual(len(mouse.visited), maze.width * maze.height)

    def test_full_exploration_maps_every_cell(self):
        maze = Maze(8, 8, seed=42)
        mouse = Mouse(maze)
        self.assertTrue(mouse.explore_all())
        self.assertEqual(len(mouse.visited), 64)
        path = mouse.known_shortest_path()
        self.assertTrue(path)
        self.assertEqual(path[0], maze.start)
        self.assertIn(path[-1], maze.goals)


if __name__ == "__main__":
    unittest.main()
