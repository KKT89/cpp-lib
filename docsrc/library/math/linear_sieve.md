# 線形篩

$n$ 以下の素数と各整数の最小素因数を $O(n)$ 時間で求めます

## Interface

```cpp
LinearSieve sieve(n);             // n 以下の整数を篩にかける, 時間・領域 O(n)
long long p = sieve.lp[i];        // i の最小素因数
bool b = sieve.isprime(i);        // i が素数なら true, O(1)
auto cnt = sieve.primes.size();   // n 以下の素数の個数
long long q = sieve.primes[k];    // k 番目の素数 (0-indexed)
auto ps = sieve.factorize(x);     // x の (素因数, 指数) を昇順で列挙, O(log(x + 1))
```

## Notes

- 構築時に $n \ge 0$ を指定します。`isprime(i)` は $0 \le i \le n$、`factorize(x)` は $1 \le x \le n$ の範囲で使えます。
- `lp` と `primes` の型は `vector<long long>` です。`lp[0]` と、$n \ge 1$ のときの `lp[1]` は `-1` です。
- `factorize(x)` は素因数と指数の組を `vector<pair<long long, int>>` で返します。$x=1$ の場合は空の列を返します。
