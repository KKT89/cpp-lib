---
library: permutation/permutation.hpp
verify: verify/atcoder/abc013_d_amida.cpp
---

# 累乗

サイクル分解を用いた置換の $k$ 乗の計算

## Interface

```cpp
Permutation q = p.pow(k);   // k は long long, O(n)
```

## Notes

長さ $m$ のサイクル上で各要素を $k \bmod m$ 個先に移します。$k = 0$ なら恒等置換、$k < 0$ なら逆置換の $|k|$ 乗を返します。

```cpp
Permutation p = {1, 2, 0};
auto q = p.pow(-1);   // {2, 0, 1}
```
