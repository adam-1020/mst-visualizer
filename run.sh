#!/usr/bin/env bash
# run.sh – compile, generate a random graph, run Prim's MST, and visualise it.
#
# Usage:
#   ./run.sh <n> [seed] [output_image] [csv_file]
#
# Examples:
#   ./run.sh 20
#   ./run.sh 50 42
#   ./run.sh 30 7 my_mst.png
#   ./run.sh 100 0 mst.png results.csv

set -euo pipefail

# arguments
N="${1:-}"
SEED="${2:-}"
OUTPUT_IMAGE="${3:-mst.png}"
CSV_FILE="${4:-results.csv}"

if [[ -z "$N" ]]; then
    echo "Usage: $0 <n> [seed] [output_image] [csv_file]"
    echo "  n            – number of vertices (>= 2)"
    echo "  seed         – optional RNG seed for reproducibility"
    echo "  output_image – output image path (default: mst.png)"
    echo "  csv_file     – CSV file for benchmark results (default: results.csv)"
    exit 1
fi

if [[ "$N" -lt 2 ]] 2>/dev/null; then
    echo "Error: n must be >= 2"
    exit 1
fi

# compilation
echo "Compiling..."
g++ -O2 -o generator generator.cpp
gcc -O2 -o prim prim.c

# pipeline
echo "Generating graph with n=$N${SEED:+, seed=$SEED}..."
if [[ -n "$SEED" ]]; then
    GEN_CMD="./generator $N $SEED"
else
    GEN_CMD="./generator $N"
fi

echo "Running Prim's algorithm..."
$GEN_CMD | ./prim "$CSV_FILE" | python3 visualize_mst.py -o "$OUTPUT_IMAGE"

echo "Done. Image saved to: $OUTPUT_IMAGE"
echo "Benchmark appended to: $CSV_FILE"