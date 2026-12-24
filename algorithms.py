"""Path-planning algorithms used by FloodFillRase."""
from __future__ import annotations

from collections import deque
from maze import DIRECTIONS, OPPOSITE


def flood_fill(width: int, height: int, goals: set[tuple[int, int]], known_walls):
    """Compute distance labels from goals using currently known wall information.

    Unknown edges are treated as open (optimistic planning). A missing wall
    entry is therefore not interpreted as a confirmed wall.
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
            # An edge is blocked only if either side has positively sensed a wall.
            here_wall = known_walls.get(current, {}).get(direction)
            there_wall = known_walls.get(nxt, {}).get(OPPOSITE[direction])
            if here_wall is True or there_wall is True:
                continue
            if distance[nxt] > distance[current] + 1:
                distance[nxt] = distance[current] + 1
                queue.append(nxt)
    return distance


def bfs_path(start, goals, width, height, known_walls, allow_unknown=False):
    """Find a shortest path through confirmed-open edges.

    If allow_unknown=True, edges not known to be blocked are considered open.
    """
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
            blocked = (a is True or b is True) if allow_unknown else (a is not False and b is not False)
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
    """Route to the nearest reachable cell that still has an unknown edge."""
    candidates = []
    for y in range(height):
        for x in range(width):
            pos = (x, y)
            if pos not in visited:
                continue
            if any(d not in known_walls.get(pos, {}) for d in DIRECTIONS):
                candidates.append(pos)
    # Include the current cell even if it has just been visited.
    if any(d not in known_walls.get(start, {}) for d in DIRECTIONS):
        candidates.append(start)
    best = None
    best_path = []
    for target in candidates:
        path = bfs_path(start, {target}, width, height, known_walls, allow_unknown=False)
        if path and (best is None or len(path) < len(best_path)):
            best, best_path = target, path
    return best_path
