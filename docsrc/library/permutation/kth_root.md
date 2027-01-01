---
library: permutation/permutation.hpp
verify: verify/codeforces/cf612_e_square_root_of_permutation.cpp
---

# K 乗根

置換の $k$ 乗根の存在判定・構築

## Interface

```cpp
auto q = p.kth_root(k);   // k は 1 以上の long long
```

戻り値の型は `std::optional<Permutation>` です。$k$ 乗すると `p` になる置換を 1 つ返します。存在しない場合は `std::nullopt` を返します。

## Example

```cpp
Permutation p = {1, 0, 3, 2};
auto q = p.kth_root(2);
assert(q && q->pow(2) == p);
```

## Notes

サイクルの長さ $L$ ごとに、$k$ の正の約数で $\gcd(k/g,L)=1$ を満たす最小のものを $g$ とします。$k$ 乗根が存在する必要十分条件は、どの長さ $L$ についてもサイクルの個数が $g$ の倍数になることです。

例えば平方根の場合、偶数長のサイクルは同じ長さのものを 2 個ずつ組にします。奇数長のサイクルは 1 個ずつ扱えます。

長さ $dL$ のサイクルを $k$ 乗して長さ $L$ のサイクルが $d$ 個できるとき、$\gcd(k,dL)=d$ です。したがって $d$ は $k$ の約数で、$\gcd(k/d,L)=1$ です。$L$ と共通の素因数を $k$ からすべて取り除く必要があるため、$d$ は $g$ の倍数です。

逆に、長さ $L$ のサイクルを $g$ 個ずつ長さ $gL$ の 1 つのサイクルにまとめます。先頭の $g$ か所に各サイクルの始点を置き、そこから $k$ 個ずつ進みながら残りの要素を順に置きます。$\gcd(k,gL)=g$ なので、各要素は異なる位置に入ります。

時間計算量・空間計算量はともに $O(n)$ です。
