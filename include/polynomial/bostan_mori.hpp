#pragma once
#include "polynomial/convolution.hpp"
#include <cassert>
#include <vector>

template <class T>
T bostan_mori(std::vector<T> p, std::vector<T> q, long long n) {
    assert(n >= 0 && !q.empty() && q[0] != T(0));
    if (p.empty()) return T(0);

    // 偶数次または奇数次の係数だけを残し、次数を半分にする。
    auto extract = [](std::vector<T>& a, int parity) {
        int size = 0;
        for (int i = parity; i < (int)a.size(); i += 2) {
            a[size++] = a[i];
        }
        a.resize(size);
    };
    while (n > 0) {
        auto neg = q;
        for (int i = 1; i < (int)neg.size(); i += 2) {
            neg[i] = -neg[i];
        }
        p = convolution(p, neg);
        q = convolution(q, neg);
        // Q(x)Q(-x) は偶数次の項しか持たない。
        extract(p, n & 1);
        if (p.empty()) return T(0);
        extract(q, 0);
        n >>= 1;
    }
    return p[0] / q[0];
}
