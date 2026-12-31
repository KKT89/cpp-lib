# Segment Tree

モノイド上の一点更新・区間積に対応するセグメント木

## Interface

```cpp
SegmentTree<S, op, e> seg(n);   // 長さ n, 全要素を e() で初期化
SegmentTree<S, op, e> seg(v);   // 配列 v で初期化
S x = seg.query(l, r);          // [l, r) の積を取得, O(log n)
S x = seg[i];                   // i 番目の要素を取得, O(1)
seg.set(i, x);                  // i 番目の要素を x に更新, O(log n)
int r = seg.max_right(l, f);    // f(query(l, r)) を満たす最大 r, O(log n)
int l = seg.min_left(r, f);     // f(query(l, r)) を満たす最小 l, O(log n)
```

## Template

```cpp
#include "segtree/segtree.hpp"

S op(S a, S b) {

}

S e() {

}

using Seg = SegmentTree<S, op, e>;
```

## Notes

- `op` と `e()` でモノイドを定義します。各操作は再帰を使わずに処理します。
- `max_right` と `min_left` には、`f(e()) == true` を満たす判定関数 `f` を指定します。区間を伸ばすにつれて判定が一度 `false` になったら、それ以降も `false` である必要があります。
