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

    def explore_until_goal(self, max_steps=10000):
        """Explore online using Flood Fill guidance and reachable frontiers."""
        while self.position not in self.maze.goals and self.steps < max_steps:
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
                # Follow the most promising unvisited neighbor; tie-break deterministically.
                options.sort(key=lambda item: (item[0], item[1][1], item[1][0]))
                target = options[0][1]
            else:
                path = nearest_frontier_path(
                    self.position, self.maze.width, self.maze.height,
                    self.known_walls, self.visited
                )
                if len(path) < 2:
                    break
                target = path[1]
            self.move_to(target)
        return self.position in self.maze.goals

    def online_run(self, max_steps=10000):
        """Single continuous run: sense, re-plan, and move without a reset."""
        return self.explore_until_goal(max_steps=max_steps)

    def known_shortest_path(self):
        return bfs_path(
            self.maze.start, self.maze.goals,
            self.maze.width, self.maze.height,
            self.known_walls, allow_unknown=False
        )
