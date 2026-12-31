# Persistent Segment Tree

任意のバージョンに対する一点更新・区間積に対応する永続セグメント木

## Interface

```cpp
PersistentSegmentTree<S, op, e> seg(n);             // 長さ n, 全要素を e() で初期化 (バージョン 0)
PersistentSegmentTree<S, op, e, 10000000> seg(n);   // 構築時に確保するノード数を指定 (デフォルト: 20000000)
PersistentSegmentTree<S, op, e> seg(v);             // 配列 v で初期化 (バージョン 0)

int id = seg.set(root_id, k, x);                    // root_id を基に位置 k を x に更新し、新しいバージョン番号を返す
int id = seg.apply(root_id, k, x);                  // root_id を基に位置 k の値 cur を op(x, cur) に更新
S x = seg.query(root_id, l, r);                     // バージョン root_id の [l, r) の積を取得
S x = seg.get(root_id, k);                          // バージョン root_id の位置 k の値を取得
int vc = seg.version_count();                       // 現在のバージョン数
```

## Notes

- `op` と `e()` でモノイドを定義します。初期状態のバージョン番号は `0` です。
- `set` と `apply` は元のバージョンを変更せず、更新後のバージョン番号を返します。`root_id` を省略すると、最新のバージョンを基に更新します。
- `POOL_SIZE` は構築時に確保するノード数です。必要に応じてプールを拡張するため、この値を超えても更新を続けられます。
- 更新と取得にはそれぞれ $O(\log n)$ 時間、更新 1 回につき $O(\log n)$ の追加領域を使います。
