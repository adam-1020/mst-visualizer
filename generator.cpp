#include <iostream>
#include <random>
#include <cstdlib>

// Generates a complete weighted graph on n vertices.
// Edge weights are drawn uniformly from the open interval (0, 1).
// Output format:
//   n
//   u v w   (for every unique pair u < v)

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cerr << "Usage: " << argv[0] << " <n> [seed]\n";
        return 1;
    }

    int n = std::atoi(argv[1]);
    if (n < 2) {
        std::cerr << "n must be >= 2\n";
        return 1;
    }

    // Use provided seed or a random one from hardware entropy
    unsigned long seed = (argc >= 3) ? std::stoul(argv[2]) : std::random_device{}();
    std::mt19937_64 rng(seed);
    std::uniform_real_distribution<double> dist(0.0, 1.0);

    std::cout << n << "\n";
    for (int u = 0; u < n; u++) {
        for (int v = u + 1; v < n; v++) {
            double w = dist(rng);
            // Reject exact endpoints to keep weights in the open interval (0, 1)
            while (w == 0.0 || w == 1.0) w = dist(rng);
            std::cout << u << " " << v << " " << w << "\n";
        }
    }
    return 0;
}