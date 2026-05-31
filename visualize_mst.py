#!/usr/bin/env python3
"""
visualize_mst.py – draw an MST produced by prim.c

Usage (pipe):
    ./generator <n> | ./prim results.csv | python3 visualize_mst.py -o mst.png

Usage (from file):
    python3 visualize_mst.py edges.txt -o mst.png

Input format (one edge per line):
    u v weight
"""

import sys
import argparse
import math
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.cm as cm


def read_edges(source):
    edges = []
    for line in source:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 3:
            continue
        try:
            u, v, w = int(parts[0]), int(parts[1]), float(parts[2])
            edges.append((u, v, w))
        except ValueError:
            continue
    return edges


def circular_layout_sorted(G):
    """Place nodes in a circle ordered by index for a clean look."""
    nodes = sorted(G.nodes())
    n = len(nodes)
    pos = {}
    for i, node in enumerate(nodes):
        angle = 2 * math.pi * i / n - math.pi / 2
        pos[node] = (math.cos(angle), math.sin(angle))
    return pos


def draw_mst(edges, output_path, title=None):
    if not edges:
        print("No edges to draw.", file=sys.stderr)
        sys.exit(1)

    G = nx.Graph()
    for u, v, w in edges:
        G.add_edge(u, v, weight=w)

    n = G.number_of_nodes()

    # Choose layout: spring for small graphs, circular for larger ones
    if n <= 20:
        pos = nx.spring_layout(G, seed=42, k=2.5 / math.sqrt(n) if n > 1 else 1)
    else:
        pos = circular_layout_sorted(G)

    weights = [d["weight"] for _, _, d in G.edges(data=True)]
    total_weight = sum(weights)
    min_w, max_w = min(weights), max(weights)
    norm_weights = [(w - min_w) / (max_w - min_w + 1e-12) for w in weights]

    # Map normalised weight → colour (viridis: dark=light edge, bright=heavy edge)
    cmap = cm.viridis
    edge_colors = [cmap(nw) for nw in norm_weights]

    # Node size scales with degree (all nodes in an MST have degree ≥ 1)
    degrees = dict(G.degree())
    max_deg = max(degrees.values()) if degrees else 1
    node_sizes = [300 + 600 * (degrees[node] / max_deg) for node in G.nodes()]

    fig_size = max(8, min(20, n // 3 + 8))
    fig, ax = plt.subplots(figsize=(fig_size, fig_size))
    ax.set_facecolor("#1a1a2e")
    fig.patch.set_facecolor("#1a1a2e")

    nx.draw_networkx_nodes(
        G, pos, ax=ax,
        node_color="#e94560",
        node_size=node_sizes,
        alpha=0.9,
    )
    nx.draw_networkx_labels(
        G, pos, ax=ax,
        font_color="white",
        font_size=max(6, 11 - n // 10),
        font_weight="bold",
    )
    nx.draw_networkx_edges(
        G, pos, ax=ax,
        edge_color=edge_colors,
        width=2.5,
        alpha=0.85,
    )

    # Edge weight labels (omit for large graphs to avoid clutter)
    if n <= 30:
        edge_labels = {(u, v): f"{d['weight']:.3f}" for u, v, d in G.edges(data=True)}
        nx.draw_networkx_edge_labels(
            G, pos, edge_labels=edge_labels, ax=ax,
            font_size=7, font_color="#cccccc",
            bbox=dict(boxstyle="round,pad=0.15", fc="#1a1a2e", alpha=0.6, lw=0),
        )

    # Colour bar for edge weights
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=min_w, vmax=max_w))
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, fraction=0.03, pad=0.02)
    cbar.set_label("Edge weight", color="white", fontsize=10)
    cbar.ax.yaxis.set_tick_params(color="white")
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color="white")

    graph_title = title or f"Minimum Spanning Tree  (n={n}, total weight={total_weight:.6f})"
    ax.set_title(graph_title, color="white", fontsize=13, pad=14)
    ax.axis("off")
    plt.tight_layout()

    plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    print(f"Saved: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Visualise an MST from prim.c output.")
    parser.add_argument("input", nargs="?", help="Edge list file (default: stdin)")
    parser.add_argument("-o", "--output", default="mst.png", help="Output image path (default: mst.png)")
    parser.add_argument("--title", default=None, help="Custom plot title")
    args = parser.parse_args()

    if args.input:
        with open(args.input) as f:
            edges = read_edges(f)
    else:
        if sys.stdin.isatty():
            print("Reading from stdin – paste edges (u v w), then EOF (Ctrl-D).", file=sys.stderr)
        edges = read_edges(sys.stdin)

    draw_mst(edges, args.output, title=args.title)


if __name__ == "__main__":
    main()