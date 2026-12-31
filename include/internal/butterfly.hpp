#pragma once
#include <array>
#include <bit>
#include <vector>

#include "internal/primitive_root_constexpr.hpp"

namespace cpp_lib_internal {

// AC Library の butterfly と同じ順序で、各ブロックの回転因子を更新する。
template <class T>
struct ButterflyInfo {
    static constexpr int rank = std::countr_zero(unsigned(T::get_mod() - 1));
    std::array<T, rank + 1> root, rate2, rate4;

    explicit ButterflyInfo(bool inverse) {
        constexpr int g = primitive_root_constexpr(T::get_mod());
        root[rank] = T(g).pow((T::get_mod() - 1) >> rank);
        if (inverse) root[rank] = root[rank].inv();
        for (int i = rank; i > 0; --i) {
            root[i - 1] = root[i] * root[i];
        }
        T prod2 = 1, prod4 = 1;
        for (int i = 2; i <= rank; ++i) {
            rate2[i - 2] = root[i] * prod2;
            T inv = root[i].inv();
            prod2 *= inv;
            if (i >= 3) {
                rate4[i - 3] = root[i] * prod4;
                prod4 *= inv;
            }
        }
    }
};

// 逆変換では要素数による除算を呼び出し側で行う。
template <bool inverse, class T>
void butterfly(std::vector<T>& a) {
    static const ButterflyInfo<T> info(inverse);
    int n = int(a.size());
    int h = std::countr_zero(unsigned(n));
    int len = inverse ? h : 0;
    while (inverse ? len > 0 : len < h) {
        int step = (inverse ? len : h - len) == 1 ? 1 : 2;
        if constexpr (inverse) len -= step;
        int blocks = 1 << len;
        int width = n >> (len + step);
        T rot = 1;
        for (int s = 0; s < blocks; ++s) {
            int start = s * (n >> len);
            if (step == 1) {
                for (int i = start; i < start + width; ++i) {
                    T x = a[i], y = a[i + width];
                    if constexpr (!inverse) y *= rot;
                    a[i] = x + y;
                    a[i + width] = x - y;
                    if constexpr (inverse) a[i + width] *= rot;
                }
            } else {
                T rot2 = rot * rot, rot3 = rot2 * rot;
                for (int i = start; i < start + width; ++i) {
                    T x = a[i], y = a[i + width], z = a[i + 2 * width], w = a[i + 3 * width];
                    if constexpr (inverse) {
                        T t = (z - w) * info.root[2];
                        a[i] = (x + y) + (z + w);
                        a[i + width] = (x - y + t) * rot;
                        a[i + 2 * width] = ((x + y) - (z + w)) * rot2;
                        a[i + 3 * width] = (x - y - t) * rot3;
                    } else {
                        y *= rot;
                        z *= rot2;
                        w *= rot3;
                        T t = (y - w) * info.root[2];
                        a[i] = (x + z) + (y + w);
                        a[i + width] = (x + z) - (y + w);
                        a[i + 2 * width] = x - z + t;
                        a[i + 3 * width] = x - z - t;
                    }
                }
            }
            if (s + 1 < blocks) {
                int i = std::countr_one(unsigned(s));
                rot *= step == 1 ? info.rate2[i] : info.rate4[i];
            }
        }
        if constexpr (!inverse) len += step;
    }
}

} // namespace cpp_lib_internal
