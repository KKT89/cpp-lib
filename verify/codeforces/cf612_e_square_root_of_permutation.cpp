#include <bits/stdc++.h>
using namespace std;

#include "permutation/permutation.hpp"

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    Permutation p(n);
    for (int& x : p) {
        cin >> x;
        x -= 1;
    }

    auto q = p.kth_root(2);
    if (!q) {
        cout << -1 << '\n';
        return 0;
    }
    for (int i = 0; i < n; ++i) {
        cout << (*q)[i] + 1 << (i + 1 == n ? '\n' : ' ');
    }
}
