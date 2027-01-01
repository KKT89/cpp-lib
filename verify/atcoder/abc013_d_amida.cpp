#include <bits/stdc++.h>
using namespace std;

#include "permutation/permutation.hpp"

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m, d;
    cin >> n >> m >> d;
    Permutation p(n);
    while (m--) {
        int a;
        cin >> a;
        swap(p[a - 1], p[a]);
    }

    // p[i] は下端 i に着く出発点。
    for (int x : p.inv().pow(d)) {
        cout << x + 1 << '\n';
    }
}
