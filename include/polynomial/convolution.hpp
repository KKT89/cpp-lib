#pragma once
#include <algorithm>
#include <bit>
#include <cassert>
#include <vector>

#include "internal/butterfly.hpp"

template <class T>
std::vector<T> convolution(const std::vector<T>& a, const std::vector<T>& b) {
    if (a.empty() || b.empty()) return {};
    int n = int(a.size()), m = int(b.size());
    if (std::min(n, m) <= 60) {
        std::vector<T> c(n + m - 1);
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < m; ++j) {
                c[i + j] += a[i] * b[j];
            }
        }
        return c;
    }

    int z = int(std::bit_ceil(unsigned(n + m - 1)));
    assert((T::get_mod() - 1) % z == 0);
    std::vector<T> x(z), y(z);
    std::copy(a.begin(), a.end(), x.begin());
    std::copy(b.begin(), b.end(), y.begin());
    cpp_lib_internal::butterfly<false>(x);
    cpp_lib_internal::butterfly<false>(y);
    for (int i = 0; i < z; ++i) {
        x[i] *= y[i];
    }
    cpp_lib_internal::butterfly<true>(x);
    x.resize(n + m - 1);
    T inv = T(z).inv();
    for (auto& v : x) {
        v *= inv;
    }
    return x;
}
