#pragma once
#include <cassert>
#include <vector>

#include "polynomial/convolution.hpp"

template <class T>
std::vector<T> weighted_cycle_sums(const std::vector<T>& w) {
    assert(!w.empty());
    int n = int(w.size()) - 1;
    assert(n < T::get_mod());
    std::vector<T> f(n + 1), inv(n + 1);
    f[0] = 1;
    if (n > 0) {
        inv[1] = 1;
    }
    for (int i = 2; i <= n; i += 1) {
        inv[i] = -T(T::get_mod() / i) * inv[T::get_mod() % i];
    }
    // [l, r) より左の項からの寄与は加算済み。
    auto solve = [&](auto&& self, int l, int r) -> void {
        if (r - l <= 64) {
            for (int i = l; i < r; i += 1) {
                if (i != 0) {
                    f[i] *= inv[i];
                }
                for (int j = i + 1; j < r; j += 1) {
                    f[j] += f[i] * w[j - i];
                }
            }
            return;
        }
        int m = (l + r) / 2;
        self(self, l, m);
        {
            std::vector<T> a(f.begin() + l, f.begin() + m);
            std::vector<T> b(w.begin() + 1, w.begin() + (r - l));
            auto c = convolution(a, b);
            for (int j = m; j < r; j += 1) {
                f[j] += c[j - l - 1];
            }
        }
        self(self, m, r);
    };
    solve(solve, 0, n + 1);
    T fact = 1;
    for (int i = 1; i <= n; i += 1) {
        fact *= i;
        f[i] *= fact;
    }
    return f;
}
