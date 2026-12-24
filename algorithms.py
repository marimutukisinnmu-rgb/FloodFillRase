"""Path-planning algorithms used by FloodFillRase."""
from __future__ import annotations

from collections import deque
from maze import DIRECTIONS, OPPOSITE


def flood_fill(width: int, height: int, goals: set[tuple[int, int]], known_walls):
    """Compute distance labels from goals.

    Unknown edges are treated as open for optimistic distance estimates.
    A confirmed wall on either side blocks an edge.
    """
    distance = {(x, y): float("inf") for y in range(height) for x in range(width)}
    queue = deque()
    for goal in goals:
        if goal in distance:
            distance[goal] = 0
            queue.append(goal)
    while queue:
        current = queue.popleft()
        for direction, (dx, dy) in DIRECTIONS.items():
            nxt = (current[0] + dx, current[1] + dy)
            if nxt not in distance:
                continue
            here_wall = known_walls.get(current, {}).get(direction)
            there_wall = known_walls.get(nxt, {}).get(OPPOSITE[direction])
            if here_wall is True or there_wall is True:
                continue
            if distance[nxt] > distance[current] + 1:
                distance[nxt] = distance[current] + 1
                queue.append(nxt)
    return distance


def bfs_path(start, goals, width, height, known_walls, allow_unknown=False):
    """Find a shortest path using confirmed-open edges, optionally optimistic."""
    queue = deque([start])
    previous = {start: None}
    found = None
    while queue:
        current = queue.popleft()
        if current in goals:
            found = current
            break
        for direction, (dx, dy) in DIRECTIONS.items():
            nxt = (current[0] + dx, current[1] + dy)
            if not (0 <= nxt[0] < width and 0 <= nxt[1] < height):
                continue
            a = known_walls.get(current, {}).get(direction)
            b = known_walls.get(nxt, {}).get(OPPOSITE[direction])
            blocked = (a is True or b is True) if allow_unknown else (a is not False or b is not False)
            if blocked or nxt in previous:
                continue
            previous[nxt] = current
            queue.append(nxt)
    if found is None:
        return []
    result = []
    cursor = found
    while cursor is not None:
        result.append(cursor)
        cursor = previous[cursor]
    return list(reversed(result))


def nearest_frontier_path(start, width, height, known_walls, visited):
    """Find a known-open route to the closest visited cell with an unvisited exit."""
    candidates = []
    for pos in visited:
        for direction, (dx, dy) in DIRECTIONS.items():
            nxt = (pos[0] + dx, pos[1] + dy)
            if not (0 <= nxt[0] < width and 0 <= nxt[1] < height):
                continue
            if nxt in visited:
                continue
            if known_walls.get(pos, {}).get(direction) is False:
                candidates.append(pos)
                break
    best_path = []
    for target in candidates:
        path = bfs_path(start, {target}, width, height, known_walls, allow_unknown=False)
        if path and (not best_path or len(path) < len(best_path)):
            best_path = path
    return best_path
