"""FloodFillRase - Python micromouse algorithm playground.

Run:
    python main.py
    python main.py --mode online --seed 42
    python main.py --mode compare --seed 42
"""
from __future__ import annotations

import argparse

from simulator import run_online, run_explore_then_sprint, print_result


def parse_args():
    parser = argparse.ArgumentParser(description="FloodFillRase micromouse simulator")
    parser.add_argument("--width", type=int, default=16, help="Maze width (default: 16)")
    parser.add_argument("--height", type=int, default=16, help="Maze height (default: 16)")
    parser.add_argument("--seed", type=int, default=42, help="Random maze seed")
    parser.add_argument(
        "--mode", choices=("online", "classic", "compare"), default="compare",
        help="online: explore while moving; classic: explore then sprint; compare: both"
    )
    return parser.parse_args()


def main():
    args = parse_args()
    if args.mode in ("online", "compare"):
        maze, mouse, online = run_online(args.width, args.height, args.seed)
        print("\n=== ONLINE / ONE-RUN MODE ===")
        print_result(online)
        print("\nMaze (R is final robot position, G is goal):")
        print(maze.render(robot=mouse.position))
    if args.mode in ("classic", "compare"):
        maze, mouse, classic, path = run_explore_then_sprint(
            args.width, args.height, args.seed
        )
        print("\n=== EXPLORE THEN SPRINT MODE ===")
        print_result(classic)
        print("\nShortest path found with full maze knowledge:")
        print(maze.render(path=path))


if __name__ == "__main__":
    main()
