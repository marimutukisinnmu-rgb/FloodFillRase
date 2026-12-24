"""Virtual micromouse with local sensing and online exploration."""
from __future__ import annotations

from algorithms import bfs_path, nearest_frontier_path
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
        # A sensed wall/open passage is reciprocal knowledge.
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

    def explore_until_goal(self, max_steps=10000):
        """Explore online, moving toward reachable frontier cells until a goal is found."""
        while self.position not in self.maze.goals and self.steps < max_steps:
            path = nearest_frontier_path(
                self.position, self.maze.width, self.maze.height,
                self.known_walls, self.visited
            )
            if not path or len(path) < 2:
                # Sense any adjacent unknown cell by stepping into it if possible.
                options = []
                for direction in DIRECTIONS:
                    nxt = self.maze.neighbor(self.position, direction)
                    if nxt is not None and nxt not in self.visited and self.maze.can_move(self.position, direction):
                        options.append(nxt)
                if not options:
                    break
                target = options[0]
            else:
                target = path[1]
            self.move_to(target)
        return self.position in self.maze.goals

    def online_run(self, max_steps=10000):
        """Single continuous run: sense, re-plan, and move without a reset."""
        success = self.explore_until_goal(max_steps=max_steps)
        return success

    def known_shortest_path(self):
        return bfs_path(
            self.maze.start, self.maze.goals,
            self.maze.width, self.maze.height,
            self.known_walls, allow_unknown=False
        )
