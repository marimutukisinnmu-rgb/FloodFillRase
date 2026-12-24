"""Maze model and local wall sensing for FloodFillRase.

Coordinates are (x, y), with (0, 0) at the south-west/start corner.
Directions are N, E, S, W.
"""
from __future__ import annotations

import random
from collections import deque

DIRECTIONS = {
    "N": (0, 1),
    "E": (1, 0),
    "S": (0, -1),
    "W": (-1, 0),
}
OPPOSITE = {"N": "S", "E": "W", "S": "N", "W": "E"}


class Maze:
    def __init__(self, width: int = 16, height: int = 16, seed: int | None = None):
        if width < 4 or height < 4:
            raise ValueError("Maze dimensions must be at least 4x4.")
        self.width = width
        self.height = height
        self.rng = random.Random(seed)
        self.walls = {
            (x, y): {d: True for d in DIRECTIONS}
            for y in range(height) for x in range(width)
        }
        self._generate()
        self.start = (0, 0)
        # The standard-style central 2x2 goal region works for even and odd sizes.
        gx0, gy0 = (width - 2) // 2, (height - 2) // 2
        self.goals = {
            (gx0, gy0), (gx0 + 1, gy0),
            (gx0, gy0 + 1), (gx0 + 1, gy0 + 1),
        }

    def inside(self, pos: tuple[int, int]) -> bool:
        x, y = pos
        return 0 <= x < self.width and 0 <= y < self.height

    def neighbor(self, pos: tuple[int, int], direction: str) -> tuple[int, int] | None:
        dx, dy = DIRECTIONS[direction]
        nxt = (pos[0] + dx, pos[1] + dy)
        return nxt if self.inside(nxt) else None

    def _open_edge(self, pos: tuple[int, int], direction: str) -> None:
        nxt = self.neighbor(pos, direction)
        if nxt is None:
            return
        self.walls[pos][direction] = False
        self.walls[nxt][OPPOSITE[direction]] = False

    def _generate(self) -> None:
        """Generate a connected perfect maze with randomized depth-first search."""
        start = (0, 0)
        visited = {start}
        stack = [start]
        while stack:
            current = stack[-1]
            options = []
            for direction in DIRECTIONS:
                nxt = self.neighbor(current, direction)
                if nxt is not None and nxt not in visited:
                    options.append((direction, nxt))
            if not options:
                stack.pop()
                continue
            direction, nxt = self.rng.choice(options)
            self._open_edge(current, direction)
            visited.add(nxt)
            stack.append(nxt)

    def can_move(self, pos: tuple[int, int], direction: str) -> bool:
        nxt = self.neighbor(pos, direction)
        return nxt is not None and not self.walls[pos][direction]

    def sense(self, pos: tuple[int, int]) -> dict[str, bool]:
        """Return only the four walls visible from the robot's current cell."""
        return dict(self.walls[pos])

    def shortest_path(self, start: tuple[int, int], goals: set[tuple[int, int]] | None = None):
        goals = goals or self.goals
        queue = deque([start])
        previous = {start: None}
        found = None
        while queue:
            current = queue.popleft()
            if current in goals:
                found = current
                break
            for direction in DIRECTIONS:
                if self.can_move(current, direction):
                    nxt = self.neighbor(current, direction)
                    if nxt not in previous:
                        previous[nxt] = current
                        queue.append(nxt)
        if found is None:
            return []
        path = []
        cursor = found
        while cursor is not None:
            path.append(cursor)
            cursor = previous[cursor]
        return list(reversed(path))

    def render(self, path=None, robot=None, known_walls=None) -> str:
        """Render the maze as ASCII. known_walls=None shows the complete maze."""
        path_set = set(path or [])
        lines = []
        for y in range(self.height - 1, -1, -1):
            top = "+"
            for x in range(self.width):
                wall = self.walls[(x, y)]["N"] if known_walls is None else known_walls.get((x, y), {}).get("N", True)
                top += "---+" if wall else "   +"
            lines.append(top)
            middle = ""
            for x in range(self.width):
                west = self.walls[(x, y)]["W"] if known_walls is None else known_walls.get((x, y), {}).get("W", True)
                pos = (x, y)
                if robot == pos:
                    mark = " R "
                elif pos == self.start:
                    mark = " S "
                elif pos in self.goals:
                    mark = " G "
                elif pos in path_set:
                    mark = " . "
                else:
                    mark = "   "
                middle += ("|" if west else " ") + mark
            east = self.walls[(self.width - 1, y)]["E"] if known_walls is None else known_walls.get((self.width - 1, y), {}).get("E", True)
            middle += "|" if east else " "
            lines.append(middle)
        bottom = "+"
        for x in range(self.width):
            wall = self.walls[(x, 0)]["S"] if known_walls is None else known_walls.get((x, 0), {}).get("S", True)
            bottom += "---+" if wall else "   +"
        lines.append(bottom)
        return "\n".join(lines)
