#pragma once
#include <cassert>
#include <vector>

namespace cpp_lib_internal {
constexpr int primitive_root_constexpr(int p) {
    assert(p >= 2);
    if (p == 2) return 1;

    int n = p - 1;
    std::vector<int> factors;
    for (int d = 2; d <= n / d; d++) {
        if (n % d != 0) continue;
        factors.push_back(d);
        do {
            n /= d;
        } while (n % d == 0);
    }
    if (n > 1) factors.push_back(n);

    auto power = [p](long long x, int e) {
        long long res = 1;
        while (e > 0) {
            if (e & 1) res = res * x % p;
            x = x * x % p;
            e >>= 1;
        }
        return res;
    };

    // 位数が p - 1 より小さければ、ある素因数 q について (p - 1) / q の約数になる。
    for (int g = 2; g < p; g++) {
        bool ok = true;
        for (int q : factors) {
            if (power(g, (p - 1) / q) == 1) {
                ok = false;
                break;
            }
        }
        if (ok) return g;
    }
    return -1;
}
} // namespace cpp_lib_internal
