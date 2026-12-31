---
parent: segtree/dual_segtree.hpp
---

# Range Affine Point Get

[`DualSegmentTree`](dual_segtree.md) を用いた区間アフィン変換・一点取得

## Interface

```cpp
RangeAffinePointGet<T> seg(n);      // 長さ n, 全要素を T() で初期化
RangeAffinePointGet<T> seg(n, x);   // 長さ n, 全要素を x で初期化
RangeAffinePointGet<T> seg(v);      // 配列 v で初期化
seg.apply(l, r, a, b);              // [l, r) の各 x を a * x + b に更新, O(log n)
seg.set(i, x);                      // i 番目の値を x に更新, O(log n)
T x = seg.get(i);                   // i 番目の値を取得, O(log n)
T x = seg[i];                       // i 番目の値を取得, O(log n)
```
