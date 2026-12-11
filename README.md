# Shortest Path Blitz solver

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/khaliefk/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-top10b/rank.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/khaliefk/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-top10b/reward.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the make.fun bounty "Shortest Path Blitz: Fastest Solver Wins". Python 3.13, standard library only. Reads the single case in `/input/<id>.in`, writes one answer per query to `/output/<id>.out`: the least total weight of a directed path, or -1 when the target is unreachable.

## How it works

Inputs up to 8192 bytes take a compact path: plain grouped Dijkstra with tuple heap entries. Larger inputs take the main path described below.

Parsing splits by size. At 327680 bytes and up, the input bytes get spaces and newlines translated to commas and go through `json.loads`, which scans integers faster than `map(int, data.split())`. Below that size the split-and-map route wins because it skips the json import.

Edges pack into one integer each, `(weight << shift) | target`, stored in per-node lists. Self-loops drop out during the build. The build also counts in-degrees and records each node's single outgoing edge when it has exactly one.

Queries group by source into packed `(target << qs) | index` lists, so one search answers every query from that source. When the query count passes 20000 and a sample shows heavy repetition, duplicate pairs collapse to one target each and answers fan back out through a dict. A search stops as soon as its last target settles.

Nodes with in-degree 1 settle the moment their only predecessor settles, because no later path can beat the distance already assigned. Those nodes go on a stack instead of the priority queue, and a node with one outgoing edge walks straight into that edge's target when the target also has in-degree 1. Chains and fan-outs settle with far fewer queue operations this way.

Two queue engines sit under that frame. When the largest edge weight stays at or below 32768, a circular Dial bucket queue of width `wmax + 1` replaces the heap. A scan variant handles low average weights by walking bucket offsets directly; an active variant tracks bucket minima in a heap for wide weight ranges. Bucket entries whose distance drifted past the current bucket window stay in a keep list and settle on a later pass, with the bucket minimum tracked only over entries whose distance matches the bucket residue. Above that weight limit, Dijkstra runs on a binary heap of packed `(dist << shift) | node` integers.

Distance storage splits by source count. Few sources get a fresh distance list per source. Many sources share one distance array guarded by a generation stamp, so a new source starts in O(1) instead of paying for a fresh N-entry list. The Dial engine uses a touched list for the same job. An edgeless case answers 0 for `s == t` and -1 otherwise without building a graph.

## Run

```
python3 main.py
```

The program takes no arguments; it finds the one file in `/input` and writes the matching file in `/output`.

## License

MIT, see [LICENSE](LICENSE).
