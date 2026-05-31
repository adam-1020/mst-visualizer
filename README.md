# mst-visualizer

Generate a random complete weighted graph, compute its **Minimum Spanning Tree** with Prim's algorithm, and produce a visual image of the result — all in a single command.

```
./run.sh 30 42
```

![Example MST on 30 vertices](<img width="2683" height="2684" alt="mst" src="https://github.com/user-attachments/assets/d23a7e97-80be-47f7-9735-808efb4a6b4c" />)

---

## Project structure

```
mst-visualizer/
├── generator.cpp       # Random complete-graph generator
├── prim.c              # Prim's MST algorithm (O(n²))
├── visualize_mst.py    # MST visualiser (networkx + matplotlib)
├── run.sh              # One-shot build + run script
└── results.csv         # Benchmark output (auto-created)
```

---

## Quick start

**Requirements:** `g++`, `gcc`, `python3`, `pip`

```bash
git clone https://github.com/adam-1020/mst-visualizer.git
cd mst-visualizer
chmod +x run.sh
./run.sh <n> [seed] [output_image] [csv_file]
```

| Argument | Default | Description |
|---|---|---|
| `n` | *(required)* | Number of vertices (≥ 2) |
| `seed` | random | RNG seed for reproducibility |
| `output_image` | `mst.png` | Path for the output image |
| `csv_file` | `results.csv` | File where benchmark rows are appended |

### Examples

```bash
./run.sh 20                        # 20 vertices, random seed
./run.sh 50 42                     # 50 vertices, seed 42 (reproducible)
./run.sh 30 7 my_tree.png          # custom output filename
./run.sh 100 0 mst.png bench.csv   # custom CSV file
```

---

## How it works

### 1. `generator.cpp` – graph generation

Outputs a complete undirected weighted graph to **stdout**:

```
n
u v weight
...
```

Edge weights are drawn uniformly from the open interval `(0, 1)` using a Mersenne Twister (`mt19937_64`).

### 2. `prim.c` – Prim's MST

Reads the graph from **stdin**, computes the MST with the classic O(n²) adjacency-matrix variant of Prim's algorithm, then:

- Writes MST edges (`u v weight`) to **stdout** — consumed by the visualiser.
- Appends a benchmark row (`n, total_weight, nanoseconds`) to the CSV file.

### 3. `visualize_mst.py` – visualisation

Reads MST edges from **stdin** (or a file with `-i`) and saves a PNG image.

- Spring layout for small graphs (n ≤ 20), circular layout otherwise.
- Edge colour encodes weight (viridis colour map).
- Node size scales with degree.
- Weight labels shown for n ≤ 30.

```bash
# Use standalone (e.g. from a saved edge list)
python3 visualize_mst.py edges.txt -o mst.png
python3 visualize_mst.py -o mst.png          # read from stdin
python3 visualize_mst.py --title "My MST" -o mst.png
```

### Full pipeline

```
generator  ──stdout──>  prim  ──stdout──>  visualize_mst.py
                         └──append──>  results.csv
```

---

## Benchmark CSV format

`results.csv` grows one row per run:

```
n,mst_total_weight,elapsed_ns
20,1.8423107491,142300
50,2.1056294830,891200
```

---

## Manual build

```bash
g++ -O2 -o generator generator.cpp
gcc -O2 -o prim prim.c
pip install networkx matplotlib

# run the pipeline manually
./generator 40 | ./prim results.csv | python3 visualize_mst.py -o mst.png
```
