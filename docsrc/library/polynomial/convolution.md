# Convolution

数論変換（NTT）を用いた多項式の積の計算

## Interface

```cpp
using modint = static_modint<998244353>;
vector<modint> a = {1, 2, 3}, b = {4, 5};
auto c = convolution(a, b);                 // {4, 13, 22, 15}
```

## Notes

- 係数には素数 $p$ を法とする [`static_modint`](../math/static_modint.md) を使います。係数は定数項から次数の昇順に並べます。
- どちらかの列が空なら空の列を返します。それ以外では、長さ $n, m$ の入力に対して長さ $n+m-1$ の列を返します。
- $\min(n,m) \le 60$ なら、係数を直接掛け合わせて $O(nm)$ 時間で計算します。
- それ以外では、$n+m-1$ 以上の最小の 2 冪を $z$ として、$z$ が $p-1$ を割り切る必要があります。$p=998244353$ の場合は $z \le 2^{23}$ です。計算時間は $O(z\log z)$ です。
