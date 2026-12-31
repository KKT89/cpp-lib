# Dual Segment Tree

区間作用・一点取得に対応する双対セグメント木

## Interface

```cpp
DualSegmentTree<S, e, F, mapping, composition, id> seg(n);      // 長さ n, 全要素を e() で初期化
DualSegmentTree<S, e, F, mapping, composition, id> seg(n, x);   // 長さ n, 全要素を x で初期化
DualSegmentTree<S, e, F, mapping, composition, id> seg(v);      // 配列 v で初期化
seg.apply(l, r, f);                                             // [l, r) に作用 f を適用, O(log n)
seg.set(i, x);                                                  // i 番目の値を x に更新, O(log n)
S x = seg.get(i);                                               // i 番目の値を取得, O(log n)
S x = seg[i];                                                   // i 番目の値を取得, O(log n)
```

## Notes

- `S` は要素の型、`F` は作用の型です。`mapping(f, x)` は値 `x` に作用 `f` を適用した結果を返します。
- `composition(f, g)` は `g` を先に、`f` を後に適用する合成を返します。`mapping(composition(f, g), x) == mapping(f, mapping(g, x))` が成り立つように定義してください。
- `id()` は作用の単位元を返します。
