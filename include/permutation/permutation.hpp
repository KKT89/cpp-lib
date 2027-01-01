#pragma once

#include <cassert>
#include <initializer_list>
#include <numeric>
#include <optional>
#include <utility>
#include <vector>

struct Permutation : std::vector<int> {
    Permutation() = default;
    explicit Permutation(int n) : std::vector<int>(n) { std::iota(begin(), end(), 0); }
    Permutation(std::initializer_list<int> p) : std::vector<int>(p) {}
    Permutation(std::vector<int> p) : std::vector<int>(std::move(p)) {}

    Permutation inv() const {
        Permutation res(size());
        for (int i = 0; i < int(size()); ++i) {
            res[(*this)[i]] = i;
        }
        return res;
    }

    Permutation operator*(const Permutation& q) const {
        assert(size() == q.size());
        Permutation res = q;
        for (int& x : res) {
            x = (*this)[x];
        }
        return res;
    }

    Permutation& operator*=(const Permutation& q) { return *this = *this * q; }

    std::vector<std::vector<int>> cycles() const {
        std::vector<std::vector<int>> res;
        std::vector<bool> seen(size());
        for (int i = 0; i < int(size()); ++i) {
            if (seen[i]) continue;
            res.emplace_back();
            for (int j = i; !seen[j]; j = (*this)[j]) {
                seen[j] = true;
                res.back().push_back(j);
            }
        }
        return res;
    }

    int sign() const { return (size() - cycles().size()) % 2 ? -1 : 1; }

    Permutation pow(long long k) const {
        Permutation res(size());
        for (const auto& cycle : cycles()) {
            int n = int(cycle.size());
            int j = int(k % n);
            if (j < 0) {
                j += n;
            }
            for (int i : cycle) {
                res[i] = cycle[j];
                if (++j == n) {
                    j = 0;
                }
            }
        }
        return res;
    }

    std::optional<Permutation> kth_root(long long k) const {
        assert(k >= 1);
        auto parts = cycles();
        std::vector<std::vector<int>> by_length(size() + 1);
        for (int i = 0; i < int(parts.size()); ++i) {
            by_length[parts[i].size()].push_back(i);
        }

        Permutation res(size());
        std::vector<int> merged;
        for (int len = 1; len <= int(size()); ++len) {
            const auto& ids = by_length[len];
            int m = int(ids.size());
            if (m == 0) continue;

            // k / g と len が互いに素になる最小の約数 g を求める。
            long long g = 1;
            while (true) {
                long long d = std::gcd(k / g, len);
                if (d == 1) break;
                g *= d;
                if (m % g != 0) return std::nullopt;
            }

            int block = int(g);
            int n = len * block;
            long long step = k % n;
            merged.resize(n);
            for (int start = 0; start < m; start += block) {
                // k 個先に進むと元のサイクルの次の要素に着くように並べる。
                for (int i = 0; i < block; ++i) {
                    int pos = i;
                    for (int x : parts[ids[start + i]]) {
                        merged[pos] = x;
                        pos = int((pos + step) % n);
                    }
                }
                for (int i = 0; i < n; ++i) {
                    res[merged[i]] = merged[(i + 1) % n];
                }
            }
        }
        return res;
    }
};
