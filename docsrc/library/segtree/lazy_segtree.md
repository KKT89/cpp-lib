# Lazy Segment Tree

モノイド上の区間作用・区間積に対応する遅延セグメント木

## Interface

```cpp
using LazySeg = LazySegmentTree<S, op, e, F, mapping, composition, id>;
LazySeg seg(n);                                                           // 長さ n, 全要素を e() で初期化
LazySeg seg(n, x);                                                        // 長さ n, 全要素を x で初期化
LazySeg seg(v);                                                           // 配列 v で初期化
seg.apply(l, r, f);                                                       // [l, r) に作用 f を適用, O(log n)
seg.apply(i, f);                                                          // i 番目に作用 f を適用, O(log n)
seg.set(i, x);                                                            // i 番目の値を x に更新, O(log n)
S x = seg.query(l, r);                                                    // [l, r) の積を取得, O(log n)
S x = seg.all_query();                                                    // 全体の積を取得, O(1)
S x = seg.get(i);                                                         // i 番目の値を取得, O(log n)
S x = seg[i];                                                             // i 番目の値を取得, O(log n)
```

## Template

```cpp
#include "segtree/lazy_segtree.hpp"

S op(S a, S b) {

}

S e() {

}

S mapping(F f, S x) {

}

F composition(F f, F g) {

}

F id() {

}

using LazySeg = LazySegmentTree<S, op, e, F, mapping, composition, id>;
```

## Notes

- `S` は区間積の型、`F` は作用の型です。`op` と `e()` でモノイドを定義します。
- `mapping(f, x)` は区間積 `x` に作用 `f` を適用した結果を返します。`mapping(f, op(x, y)) == op(mapping(f, x), mapping(f, y))` が成り立つように定義してください。
- `composition(f, g)` は `g` を先に、`f` を後に適用する合成を返します。`mapping(composition(f, g), x) == mapping(f, mapping(g, x))` が成り立つように定義してください。
- `id()` は作用の単位元を返します。
- 区間は `0 <= l <= r <= n`、位置は `0 <= i < n` の範囲で指定します。
- 各操作は再帰を使わずに処理します。構築時間と使用領域はいずれも $O(n)$ です。
