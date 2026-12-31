# 二項係数

素数を法とする二項係数の計算

## Interface

```cpp
using modint = static_modint<998244353>;
Combination<modint, 1 << 20> comb;                // [0, 2^20] を前計算

modint a = comb.comb(10, 3);                      // C(10, 3), 前計算済みかつ n < mod なら O(1)
modint b = comb.comb(1 << 21, 5);                 // 前計算の範囲を自動で拡張
modint c = comb.big_comb(modint(1LL << 51), 5);   // n が大きく r が小さい場合, 前計算後 O(r)
```

## Notes

- 法 $p$ は素数とします。階乗と逆階乗のテーブルは必要に応じて自動で拡張します。$k$ 要素の追加にかかる時間は $O(k+\log p)$ です。
- `comb(n, r)` は $n \ge p$ のとき Lucas の定理を使います。各桁の計算に応じて、最大で $p-1$ までテーブルを拡張します。
- $n$ が大きく $r$ が小さい場合は、`big_comb(n, r)` を使うと $r$ までの前計算で済みます。$0 \le r < p$ の範囲外では $0$ を返します。
