#pragma once
#include "polynomial/bostan_mori.hpp"
#include "polynomial/convolution.hpp"
#include <cassert>
#include <utility>
#include <vector>

template <class T>
T linear_recurrence(const std::vector<T>& a, const std::vector<T>& c, long long n) {
    int d = (int)c.size();
    assert(n >= 0 && d > 0 && a.size() == c.size());
    if (n < d) return a[n];

    std::vector<T> q(d + 1);
    q[0] = 1;
    for (int i = 0; i < d; ++i) {
        q[i + 1] = -c[i];
    }
    // 母関数に Q を掛けると、漸化式により d 次以降の係数が消える。
    auto p = convolution(a, q);
    p.resize(d);
    return bostan_mori(std::move(p), std::move(q), n);
}
