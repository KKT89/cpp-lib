#pragma once

#include <cassert>
#include <initializer_list>
#include <numeric>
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

    std::vector<std::pair<int, int>> sorting_swaps() const {
        std::vector<std::pair<int, int>> res;
        for (const auto& cycle : cycles()) {
            for (int i = 1; i < int(cycle.size()); i += 1) {
                res.emplace_back(cycle[0], cycle[i]);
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
};
