#pragma once
#include <optional>
#include <vector>

#include "permutation/permutation.hpp"

inline std::optional<Permutation> conjugator(const Permutation& p, const Permutation& q) {
    if (p.size() != q.size()) return std::nullopt;
    auto cycles = q.cycles();
    std::vector<std::vector<int>> by_length(q.size() + 1);
    for (int i = 0; i < int(cycles.size()); i += 1) {
        by_length[cycles[i].size()].push_back(i);
    }

    Permutation r(p.size());
    for (const auto& a : p.cycles()) {
        auto& ids = by_length[a.size()];
        if (ids.empty()) return std::nullopt;
        const auto& b = cycles[ids.back()];
        ids.pop_back();
        for (int i = 0; i < int(a.size()); i += 1) {
            r[a[i]] = b[i];
        }
    }
    return r;
}
