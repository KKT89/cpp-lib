# 素数判定

決定的 Miller-Rabin 法による 64 bit 非負整数の素数判定

## Interface

```cpp
bool ok = is_prime(n);   // 素数なら true
```

## Notes

- 引数の型は `std::uint64_t` で、$0 \le n < 2^{64}$ の全範囲に対応します。$0$ と $1$ に対しては `false` を返します。
- 時間計算量は $O(\log(n+1))$、空間計算量は $O(1)$ です。
- 乗算の中間値には `__uint128_t` を使います。
