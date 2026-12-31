#pragma once
#include <vector>

inline std::vector<std::vector<int>> cycle_decomposition(const std::vector<int>& p) {
    const int n = (int)p.size();
    std::vector<std::vector<int>> cycles;
    std::vector<bool> seen(n);
    for (int i = 0; i < n; ++i) {
        if (seen[i]) continue;
        auto& cycle = cycles.emplace_back();
        for (int v = i; !seen[v]; v = p[v]) {
            seen[v] = true;
            cycle.push_back(v);
        }
    }
    return cycles;
}

inline std::vector<int> cycle_lengths(const std::vector<int>& p) {
    std::vector<int> lengths;
    for (const auto& cycle : cycle_decomposition(p)) {
        lengths.push_back((int)cycle.size());
    }
    return lengths;
}
