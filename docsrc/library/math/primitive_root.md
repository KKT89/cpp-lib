# 原始根

素数 $p$ を法とする最小の正の原始根を求めます

## Interface

```cpp
constexpr int g = primitive_root(998244353);   // 3
int r = primitive_root(p);                     // 実行時にも使用可能
```

## Notes

- $p$ には `int` の範囲の素数を指定します。$p = 2$ のときは $1$ を返します。
- $p - 1$ を試し割りで素因数分解し、各候補 $g$ について、すべての素因数 $q$ に対して $g^{(p-1)/q} \not\equiv 1 \pmod p$ が成り立つかを調べます。
- 最小の正の原始根を $g$、$p - 1$ の異なる素因数の個数を $k$ とすると、時間計算量は $O(\sqrt p + g k \log p)$ です。
