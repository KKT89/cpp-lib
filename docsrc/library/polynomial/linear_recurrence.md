# 線形漸化式の第 n 項

初期値と漸化式の係数から、定数係数線形漸化式の第 $n$ 項を求めます

## Interface

```cpp
std::vector<modint> a = {2, 5};
std::vector<modint> c = {3, 4};
modint x = linear_recurrence(a, c, 2);   // 3 * 5 + 4 * 2 = 23
```

## Notes

- 初期値は $a_0,\ldots,a_{d-1}$ の順に指定します。係数 `c[0]` は直前の項、`c[d - 1]` は $d$ 項前の項に掛けます。

$$
a_n = \sum_{i=0}^{d-1} c_i a_{n-1-i} \quad (n \ge d)
$$

- `a` と `c` は同じ長さ $d \ge 1$ の列、`n` は非負とします。$n<d$ のときは `a[n]` を返します。
- $Q(x)=1-\sum_{i=0}^{d-1} c_i x^{i+1}$ とし、初期値の多項式に $Q(x)$ を掛けた積の $d$ 次未満の部分を分子にして [Bostan–Mori](bostan_mori.md) を使います。
- [Convolution](convolution.md) で長さ $2d+1$ までの積を扱える係数型を使います。長さ $d$ の多項式積の計算量を $M(d)$ とすると、時間計算量は $O(M(d)\log(n+2))$、空間計算量は $O(d)$ です。
