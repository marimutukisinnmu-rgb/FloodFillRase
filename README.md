# FloodFillRase

A Python micromouse algorithm playground. The first version includes
randomized maze generation, local wall sensing, Flood Fill distance guidance,
BFS path planning, and a comparison between a continuous one-run policy and
an explore-map-return-sprint baseline.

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

- **Online / one-run:** the mouse senses walls at its current cell, updates
  its map, and continues exploring toward reachable frontiers until it reaches
  the goal. It does not reset or receive the full maze map.
- **Explore then sprint:** the mouse maps all reachable cells using local
  sensing, returns to the start using its learned map, then sprints along the
  shortest path it computed from that map.

## Important simulation notes

- The generated maze is a perfect maze (connected, with no loops).
- The goal is a central 2x2 region; the start is the bottom-left cell.
- The virtual mouse receives only local wall readings through its sensor
  interface. It does not receive the complete maze map while exploring.
- Flood Fill treats unknown edges as open when estimating distances. Confirmed
  walls block those edges.
- The current online policy is a simple frontier exploration baseline, not a
  competition-grade speed controller.
- CPU execution time is not physical robot time. A later version should add
  calibrated cell speed, turn time, acceleration, braking, and sensor latency.

## Next milestones

1. Validate the simulator and wall-map logic across many random seeds.
2. Add a visual maze viewer and live Flood Fill labels.
3. Compare online exploration policies and track the best results.
4. Add movement-time models and turn/straight-run optimization.
5. Port validated decision logic to a commercial microcontroller board.


## Run tests

```bash
python -m unittest -v
```
