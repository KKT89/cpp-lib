# 高速素因数分解

Pollard's Rho 法による 64 bit 正整数の素因数分解

## Interface

```cpp
bool ok = factorize::is_prime(n);

vector<long long> ps = factorize::prime_factor(n);     // 素因数を昇順で列挙
map<long long, int> mp = factorize::factor_count(n);   // 素因数ごとの指数
vector<long long> ds = factorize::divisors(n);         // 約数を昇順で列挙
```

## Notes

- [素数判定](is_prime.md) には決定的 Miller-Rabin 法を使います。
- `prime_factor(n)` と `factor_count(n)` には $n \ge 1$ を指定します。$n=1$ の場合はどちらも空の結果を返します。
- `divisors(n)` には $n \ge 0$ を指定します。$n=0$ の場合は空の列、$n=1$ の場合は `{1}` を返します。
