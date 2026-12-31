# 中国剰余定理

法が互いに素でない場合にも対応

## Interface

```cpp
vector<long long> r = {2, 3, 2};   // x = 23, lcm = 105
vector<long long> m = {3, 5, 7};   // 23 ≡ 2 (mod 3), 23 ≡ 3 (mod 5), 23 ≡ 2 (mod 7)
auto [x, lcm] = crt(r, m);         // O(n log lcm)
```

## Notes

- `crt(r, m)` は、すべての $i$ について $x \equiv r_i \pmod{m_i}$ を満たす最小の非負整数 $x$ と、法の最小公倍数を返します。
- `r` と `m` の要素数をそろえ、各 `m[i]` には正の整数を指定します。法の最小公倍数は `long long` の範囲に収めてください。
- 解が存在しない場合は `{0, 0}`、入力が空の場合は `{0, 1}` を返します。
