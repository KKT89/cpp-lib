# Lowest Common Ancestor

木上の 2 頂点の最近共通祖先（LCA）と距離を、前処理 $O(N)$、クエリ $O(1)$ で求めます

## Interface

```cpp
LowestCommonAncestor lca(n);   // n 頂点で初期化
lca.add_edge(u, v);            // 頂点 u と v を結ぶ辺を追加
lca.build(root);               // root を根として前処理
int p = lca.lca(u, v);         // u と v の最近共通祖先を取得
int d = lca.distance(u, v);    // u, v 間の距離（辺数）を取得
```

## Notes

- 木の辺をすべて `add_edge` で登録し、根を指定して `build` を呼びます。入力は連結な木とします。
- `lca(u, v)` は指定した根に対する最近共通祖先を返します。`distance(u, v)` は根の選び方によらず、`u` と `v` を結ぶ単純パスの辺数を返します。
