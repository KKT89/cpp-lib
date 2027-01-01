#include <bits/stdc++.h>
using namespace std;

#include "permutation/permutation.hpp"

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    Permutation a(n), b(n);
    vector<int> count_a(n), count_b(n);
    for (int& x : a) {
        cin >> x;
        x -= 1;
        count_a[x] += 1;
    }
    for (int& x : b) {
        cin >> x;
        x -= 1;
        count_b[x] += 1;
    }

    if (count_a != count_b) {
        cout << "No\n";
    } else if (*max_element(count_a.begin(), count_a.end()) > 1) {
        cout << "Yes\n";
    } else {
        cout << (a.sign() == b.sign() ? "Yes" : "No") << '\n';
    }
}
