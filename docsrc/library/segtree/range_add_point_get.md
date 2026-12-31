---
parent: segtree/dual_segtree.hpp
---

# Range Add Point Get

[`DualSegmentTree`](dual_segtree.md) を用いた区間加算・一点取得

## Interface

```cpp
RangeAddPointGet<T> seg(n);      // 長さ n, 全要素を T() で初期化
RangeAddPointGet<T> seg(n, x);   // 長さ n, 全要素を x で初期化
RangeAddPointGet<T> seg(v);      // 配列 v で初期化
seg.add(l, r, x);                // [l, r) に x を加算, O(log n)
T x = seg.get(i);                // i 番目の値を取得, O(log n)
T x = seg[i];                    // i 番目の値を取得, O(log n)
```
