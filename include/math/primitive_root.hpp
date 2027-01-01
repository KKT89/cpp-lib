#pragma once
#include <cassert>

#include "internal/mod_arithmetic.hpp"
#include "math/factorize.hpp"

inline long long primitive_root(long long p) {
    assert(p >= 2);
    if (p == 2) return 1;

    const auto factors = factorize::factor_count(p - 1);
    for (long long g = 2; g < p; ++g) {
        bool ok = true;
        for (auto [q, exponent] : factors) {
            if (cpp_lib_internal::mod_pow(g, (p - 1) / q, p) == 1) {
                ok = false;
                break;
            }
        }
        if (ok) return g;
    }
    return -1;
}
