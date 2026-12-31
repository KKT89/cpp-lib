# Bellman Ford (負閉路検出)

負辺を含むグラフ上の単一始点・複数始点最短路を求めます

## Interface

```cpp
BellmanFord<int> bf(n);                     // 頂点数 n で初期化
bf.add_edge(from, to, cost);                // 有向辺を追加
bf.build(s);                                // 単一始点, O(VE)
bf.build(sources.begin(), sources.end());   // 複数始点, O(VE)

bool ok = bf.valid(v);                      // v までの最短距離が定まるか
bool reach = bf.reachable(v);               // 始点から v に到達できるか
bool neg = bf.on_negative_cycle(v);         // v が負閉路の影響を受けるか
int d = bf.distance(v);                     // v までの最短距離
```

## Notes

- 複数の始点を指定すると、各始点から頂点 `v` までの距離のうち、最小のものが `v` の最短距離になります。
- `reachable(v)` は、少なくとも 1 つの始点から `v` に到達できるかを判定します。
- `on_negative_cycle(v)` は、始点から到達できる負閉路上の頂点と、そこから到達できるすべての頂点で `true` を返します。
- `distance(v)` を最短距離として使えるのは、`valid(v)` が `true` の場合だけです。
