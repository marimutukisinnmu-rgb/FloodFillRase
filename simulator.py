"""High-level simulation modes and comparable run statistics."""
from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from maze import Maze
from robot import Mouse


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
    explored = mouse.explore_until_goal()
    explore_steps = mouse.steps
    explore_turns = mouse.turns
    if explored:
        path = maze.shortest_path(maze.start, maze.goals)
        sprint_steps = max(0, len(path) - 1)
        success = bool(path)
    else:
        sprint_steps = 0
        success = False
        path = []
    elapsed = perf_counter() - started
    result = RunResult(
        "Explore then sprint", success,
        explore_steps + sprint_steps, explore_turns,
        elapsed, len(path) - 1 if path else 0
    )
    return maze, mouse, result, path


def print_result(result: RunResult):
    print(f"Mode:       {result.mode}")
    print(f"Success:    {'YES' if result.success else 'NO'}")
    print(f"Steps:      {result.steps}")
    print(f"Turns:      {result.turns}")
    print(f"Path length:{result.path_length}")
    print(f"CPU time:   {result.elapsed_seconds:.6f} s")
