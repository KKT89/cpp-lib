---
parent: segtree/lazy_segtree.hpp
---

# Range Add Range Min

[`LazySegmentTree`](lazy_segtree.md) を用いた区間加算・区間最小値取得

## Interface

```cpp
RangeAddRangeMin<T> seg;         // 空の木を構築
RangeAddRangeMin<T> seg(n);      // 長さ n, 全要素を T() で初期化
RangeAddRangeMin<T> seg(n, x);   // 長さ n, 全要素を x で初期化
RangeAddRangeMin<T> seg(v);      // 配列 v で初期化
seg.add(l, r, x);                // [l, r) に x を加算, O(log n)
seg.set(i, x);                   // i 番目の値を x に更新, O(log n)
T x = seg.query(l, r);           // [l, r) の最小値を取得, O(log n)
T x = seg.all_query();           // 全体の最小値を取得, O(1)
T x = seg.get(i);                // i 番目の値を取得, O(log n)
T x = seg[i];                    // i 番目の値を取得, O(log n)
```

## Notes

- 空区間の `query(l, l)` と空の木の `all_query()` は `std::numeric_limits<T>::max()` を返します。この値は空区間を表すため、初期値や更新後の値には使えません。
- 各要素の値と、遅延中の加算量の合計は `T` の範囲に収めてください。
