# 区間素因数分解

区間篩を用いて、閉区間 $[L,R]$ の各整数をまとめて素因数分解します

## Interface

```cpp
auto factors = segmented_factorize(L, R);   // [L, R] をまとめて分解
auto ps = factors[x - L];                   // x の (素因数, 指数) を昇順で列挙
```

## Notes

- `L` と `R` には $1 \le L \le R$ を満たす `long long` 型の整数を指定します。
- `factors[x - L]` には、$x$ の素因数と指数の組が素因数の昇順に並びます。$x=1$ の場合は空の列です。返り値の型は `vector<vector<pair<long long, int>>>` です。
- 呼び出すたびに[線形篩](linear_sieve.md)で $\lfloor\sqrt R\rfloor$ 以下の素数を列挙し、各素数の倍数を区間内で順に割っていきます。
- $W=R-L+1$ とすると、時間計算量は $O(\sqrt R+W\log(R+1))$、返り値を除く空間計算量は $O(\sqrt R+W)$ です。
