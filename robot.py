"""Virtual micromouse with local sensing and online exploration."""
from __future__ import annotations

from algorithms import bfs_path, flood_fill, nearest_frontier_path
from maze import DIRECTIONS, OPPOSITE


class Mouse:
    def __init__(self, maze):
        self.maze = maze
        self.position = maze.start
        self.heading = "N"
        self.known_walls = {}
        self.visited = set()
        self.steps = 0
        self.turns = 0
        self.sense_here()

    def sense_here(self):
        sensed = self.maze.sense(self.position)
        self.known_walls[self.position] = sensed
        for direction, blocked in sensed.items():
            nxt = self.maze.neighbor(self.position, direction)
            if nxt is not None:
                self.known_walls.setdefault(nxt, {})[OPPOSITE[direction]] = blocked
        self.visited.add(self.position)

    def move_to(self, target):
        dx = target[0] - self.position[0]
        dy = target[1] - self.position[1]
        direction = next((d for d, delta in DIRECTIONS.items() if delta == (dx, dy)), None)
        if direction is None:
            raise ValueError("A mouse move must be to an adjacent cell.")
        if not self.maze.can_move(self.position, direction):
            raise RuntimeError("Attempted to move through a wall.")
        if direction != self.heading:
            self.turns += 1
        self.heading = direction
        self.position = target
        self.steps += 1
        self.sense_here()

    def follow_path(self, path):
        """Move along a path that starts at the current position."""
        if not path or path[0] != self.position:
            raise ValueError("Path must start at the mouse's current position.")
        for target in path[1:]:
            self.move_to(target)

    def _next_exploration_target(self):
        distances = flood_fill(
            self.maze.width, self.maze.height, self.maze.goals, self.known_walls
        )
        options = []
        for direction, (dx, dy) in DIRECTIONS.items():
            nxt = (self.position[0] + dx, self.position[1] + dy)
            if not self.maze.inside(nxt):
                continue
            if self.known_walls.get(self.position, {}).get(direction) is not False:
                continue
            if nxt not in self.visited:
                options.append((distances[nxt], nxt))
        if options:
            options.sort(key=lambda item: (item[0], item[1][1], item[1][0]))
            return options[0][1]
        path = nearest_frontier_path(
            self.position, self.maze.width, self.maze.height,
            self.known_walls, self.visited
        )
        return path[1] if len(path) >= 2 else None

    def explore_until_goal(self, max_steps=10000):
        """Explore online using Flood Fill guidance until a goal is reached."""
        while self.position not in self.maze.goals and self.steps < max_steps:
            target = self._next_exploration_target()
            if target is None:
                break
            self.move_to(target)
        return self.position in self.maze.goals

    def explore_all(self, max_steps=100000):
        """Map every reachable cell using only local wall readings."""
        total_cells = self.maze.width * self.maze.height
        while len(self.visited) < total_cells and self.steps < max_steps:
            target = self._next_exploration_target()
            if target is None:
                break
            self.move_to(target)
        return len(self.visited) == total_cells

    def online_run(self, max_steps=10000):
        """Single continuous run: sense, re-plan, and move without a reset."""
        return self.explore_until_goal(max_steps=max_steps)

    def known_shortest_path(self):
        return bfs_path(
            self.maze.start, self.maze.goals,
            self.maze.width, self.maze.height,
            self.known_walls, allow_unknown=False
        )
