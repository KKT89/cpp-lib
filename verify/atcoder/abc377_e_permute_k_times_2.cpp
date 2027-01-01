#include <bits/stdc++.h>
using namespace std;

#include "math/dynamic_modint.hpp"
#include "permutation/permutation.hpp"

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long k;
    cin >> n >> k;
    Permutation p(n);
    for (int& x : p) {
        cin >> x;
        x -= 1;
    }

    using modint = dynamic_modint<0>;
    for (const auto& cycle : p.cycles()) {
        int m = int(cycle.size());
        modint::set_mod(m);
        int shift = modint(2).pow(k).val();
        for (int i = 0; i < m; ++i) {
            p[cycle[i]] = cycle[(i + shift) % m];
        }
    }
    for (int i = 0; i < n; ++i) {
        cout << p[i] + 1 << (i + 1 == n ? '\n' : ' ');
    }
}
