#pragma once
#include <cstddef>
#include <numeric>
#include <set>
#include <vector>

inline std::vector<std::vector<int>> permutation_group(int n, const std::vector<std::vector<int>>& generators) {
    std::vector<int> identity(n);
    std::iota(identity.begin(), identity.end(), 0);
    std::vector<std::vector<int>> group{identity};
    std::set<std::vector<int>> seen{identity};

    std::vector<int> next(n);
    for (std::size_t i = 0; i < group.size(); ++i) {
        for (const auto& g : generators) {
            for (int j = 0; j < n; ++j) {
                next[j] = g[group[i][j]];
            }
            if (seen.insert(next).second) {
                group.push_back(next);
            }
        }
    }
    return group;
}
