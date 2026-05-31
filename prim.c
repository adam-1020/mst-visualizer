#include <stdio.h>
#include <stdlib.h>
#include <float.h>
#include <time.h>

// Prim's algorithm (O(n^2)) on a complete weighted graph.
//
// Reads from stdin:
//   n
//   u v w   (one edge per line)
//
// Writes to stdout (MST edges, one per line):
//   u v w
//
// Appends to CSV file (path given as argv[1]):
//   n, mst_total_weight, elapsed_nanoseconds

int main(int argc, char *argv[]) {
    if (argc < 2) {
        fprintf(stderr, "Usage: %s <output.csv>\n", argv[0]);
        return 1;
    }
    const char *csv_path = argv[1];

    int n;
    if (scanf("%d", &n) != 1) { fprintf(stderr, "bad input\n"); return 1; }

    // Adjacency matrix: adj[i][j] holds edge weight, 0.0 means no edge
    double **adj = (double **)malloc(n * sizeof(double *));
    for (int i = 0; i < n; i++) {
        adj[i] = (double *)malloc(n * sizeof(double));
        for (int j = 0; j < n; j++) adj[i][j] = 0.0;
    }

    int u, v;
    double w;
    while (scanf("%d %d %lf", &u, &v, &w) == 3) {
        adj[u][v] = w;
        adj[v][u] = w;
    }

    // key[i]    – cheapest edge weight connecting vertex i to the current MST
    // parent[i] – which MST vertex provides that cheapest edge
    // inMST[i]  – whether vertex i has been added to the MST
    double *key    = (double *)malloc(n * sizeof(double));
    int    *parent = (int    *)malloc(n * sizeof(int));
    int    *inMST  = (int    *)malloc(n * sizeof(int));

    for (int i = 0; i < n; i++) { key[i] = DBL_MAX; inMST[i] = 0; parent[i] = -1; }

    // Start from vertex 0 (zero cost to "enter" it)
    key[0] = 0.0;

    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);

    double mst_weight = 0.0;

    for (int iter = 0; iter < n; iter++) {
        // Pick the cheapest vertex not yet in MST
        int pick = -1;
        double best = DBL_MAX;
        for (int i = 0; i < n; i++) {
            if (!inMST[i] && key[i] < best) { best = key[i]; pick = i; }
        }

        inMST[pick] = 1;
        mst_weight += key[pick];

        // Relax neighbours of the newly added vertex
        for (int j = 0; j < n; j++) {
            if (!inMST[j] && adj[pick][j] > 0.0 && adj[pick][j] < key[j]) {
                key[j]    = adj[pick][j];
                parent[j] = pick;
            }
        }
    }

    clock_gettime(CLOCK_MONOTONIC, &t1);
    long long ns = (long long)(t1.tv_sec - t0.tv_sec) * 1000000000LL
                 + (t1.tv_nsec - t0.tv_nsec);

    // Print MST edges to stdout (skip root vertex 0 which has no parent)
    for (int i = 1; i < n; i++) {
        printf("%d %d %.10f\n", parent[i], i, key[i]);
    }

    // Append benchmark row to CSV
    FILE *fp = fopen(csv_path, "a");
    if (!fp) { perror("fopen"); return 1; }
    fprintf(fp, "%d,%.10f,%lld\n", n, mst_weight, ns);
    fclose(fp);

    for (int i = 0; i < n; i++) free(adj[i]);
    free(adj); free(key); free(parent); free(inMST);
    return 0;
}