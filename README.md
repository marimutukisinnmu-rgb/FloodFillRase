# FloodFillRase

A Python micromouse algorithm playground. The first version focuses on maze
generation, local wall sensing, Flood Fill distance maps, BFS path planning,
and comparing continuous online exploration with an explore-then-sprint
baseline.

## Requirements

- Python 3.10+
- No third-party packages

## Run

```bash
python main.py
```

Compare both strategies on the same generated maze:

```bash
python main.py --mode compare --seed 42
```

Run only continuous online exploration:

```bash
python main.py --mode online --seed 42
```

Try another maze:

```bash
python main.py --mode compare --seed 2026
```

## Current modes

- **Online / one-run:** the mouse senses walls at its current cell, updates its
  map, and continues exploring toward reachable frontiers without resetting.
- **Explore then sprint:** the mouse explores first, then computes a shortest
  path from the start using the complete maze and reports the combined travel
  steps plus sprint path length.

## Important simulation notes

- The generated maze is a perfect maze (connected, with no loops).
- The goal is a central 2x2 region; the start is the bottom-left cell.
- The virtual mouse receives only local wall readings. It does not receive the
  complete maze map through its sensor interface.
- The current online policy is a simple frontier exploration baseline, not a
  competition-grade speed controller.
- CPU execution time is not physical robot time. A later version should add
  calibrated cell speed, turn time, acceleration, braking, and sensor latency.
- The current first version establishes the software architecture. A true
  Flood Fill distance visualization and animation are planned next.

## Project direction

1. Validate the simulator and wall-map logic.
2. Add a visual maze viewer and live Flood Fill labels.
3. Compare online exploration policies over many random seeds.
4. Add movement-time models and turn/straight-run optimization.
5. Port the validated decision logic to a commercial microcontroller board.
