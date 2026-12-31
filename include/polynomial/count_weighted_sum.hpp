#pragma once
#include "polynomial/bostan_mori.hpp"
#include <cassert>
#include <utility>
#include <vector>

template <class T>
T count_weighted_sum(const std::vector<int>& weights, long long n) {
    if (n < 0) return T(0);
    std::vector<T> q = {1};
    for (int w : weights) {
        assert(w > 0);
        if (w > n) continue;
        // Q(x) に 1 - x^w を掛ける。
        int size = (int)q.size();
        q.resize(size + w);
        for (int i = size - 1; i >= 0; --i) {
            q[i + w] -= q[i];
        }
    }
    if (q.size() == 1) return T(n == 0);
    return bostan_mori<T>({1}, std::move(q), n);
}
