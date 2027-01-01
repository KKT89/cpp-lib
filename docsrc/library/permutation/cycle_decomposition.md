---
library: permutation/permutation.hpp
verify: verify/atcoder/abc377_e_permute_k_times_2.cpp
---

# サイクル分解

固定点を含む順列のサイクル分解

## Interface

```cpp
auto cycles = p.cycles();   // vector<vector<int>>, O(n)
```

## Notes

各サイクルは最小の要素から始め、移動先を順にたどります。サイクルは先頭の要素の昇順に並びます。

```cpp
Permutation p = {2, 1, 3, 0};
auto cycles = p.cycles();   // {{0, 2, 3}, {1}}
```
