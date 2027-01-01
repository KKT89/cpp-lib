#include <iostream>
#include <vector>

#include "math/static_modint_998244353.hpp"
#include "polynomial/convolution.hpp"

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int n, m;
    std::cin >> n >> m;
    std::vector<modint> a(n), b(m);
    for (auto& x : a) {
        std::cin >> x;
    }
    for (auto& x : b) {
        std::cin >> x;
    }

    auto c = convolution(a, b);
    for (int i = 0; i < n + m - 1; ++i) {
        if (i) std::cout << ' ';
        std::cout << c[i];
    }
    std::cout << '\n';
}
