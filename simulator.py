"""High-level simulation modes and comparable run statistics."""
from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from maze import Maze
from robot import Mouse
from algorithms import bfs_path


@dataclass
class RunResult:
    mode: str
    success: bool
    steps: int
    turns: int
    elapsed_seconds: float
    path_length: int


def run_online(width=16, height=16, seed=None):
    maze = Maze(width, height, seed)
    mouse = Mouse(maze)
    started = perf_counter()
    success = mouse.online_run()
    elapsed = perf_counter() - started
    return maze, mouse, RunResult(
        "One-run online exploration", success, mouse.steps, mouse.turns,
        elapsed, mouse.steps
    )


def run_explore_then_sprint(width=16, height=16, seed=None):
    maze = Maze(width, height, seed)
    mouse = Mouse(maze)
    started = perf_counter()

    # Search pass: map the maze through local sensing only.
    fully_mapped = mouse.explore_all()
    if fully_mapped:
        # Return to the start using the map the robot actually learned.
        return_path = bfs_path(
            mouse.position, {maze.start}, maze.width, maze.height,
            mouse.known_walls, allow_unknown=False
        )
        if return_path:
            mouse.follow_path(return_path)
        sprint_path = mouse.known_shortest_path()
        if sprint_path:
            mouse.follow_path(sprint_path)
        success = bool(sprint_path) and mouse.position in maze.goals
    else:
        sprint_path = []
        success = False

    elapsed = perf_counter() - started
    result = RunResult(
        "Explore all, return, then sprint", success, mouse.steps, mouse.turns,
        elapsed, len(sprint_path) - 1 if sprint_path else 0
    )
    return maze, mouse, result, sprint_path


def print_result(result: RunResult):
    print(f"Mode:       {result.mode}")
    print(f"Success:    {'YES' if result.success else 'NO'}")
    print(f"Steps:      {result.steps}")
    print(f"Turns:      {result.turns}")
    print(f"Path length:{result.path_length}")
    print(f"CPU time:   {result.elapsed_seconds:.6f} s")
