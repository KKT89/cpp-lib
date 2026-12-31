#include <iostream>

#include "math/primitive_root.hpp"

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int q;
    std::cin >> q;
    while (q--) {
        long long p;
        std::cin >> p;
        std::cout << primitive_root(p) << '\n';
    }
}
