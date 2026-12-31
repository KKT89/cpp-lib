# 剰余演算

64 bit 非負整数の剰余乗算・累乗

## Interface

```cpp
auto x = mod_mul(a, b, mod);   // a * b mod mod, O(1)
auto y = mod_pow(a, n, mod);   // a^n mod mod, O(log(n + 1))
```

## Notes

- 引数と返り値の型は `std::uint64_t` です。法には $1 \le \mathrm{mod} < 2^{64}$ の整数を指定します。
- 乗算の中間値には `__uint128_t` を使い、結果は $[0,\mathrm{mod})$ の範囲で返します。
- `mod_pow(a, 0, mod)` は $1 \bmod \mathrm{mod}$ を返します。法が $1$ の場合はどちらの関数も常に $0$ を返します。
- 空間計算量はどちらも $O(1)$ です。
