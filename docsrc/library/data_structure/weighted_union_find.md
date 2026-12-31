# 重み付き Union-Find

要素間の重みの差を管理するように拡張した Union-Find

## Interface

```cpp
WeightedUnionFind<T> uf(n);    // n 要素で初期化
bool ok = uf.unite(x, y, w);   // weight(y) - weight(x) = w を課す (矛盾時 false)
bool con = uf.same(x, y);      // x と y が同じ集合に属するか
T d = uf.diff(x, y);           // weight(y) - weight(x)
T w = uf.weight(x);            // 根を基準とする x の重み
int s = uf.size(x);            // x が属する集合の要素数
int r = uf.find(x);            // x の根
```

## Notes

- `unite(x, y, w)` は、`y` の重みから `x` の重みを引いた値が `w` になるように両者の集合を併合します。
- `x` と `y` がすでに同じ集合に属する場合は、重みの差が `w` と一致すれば `true`、矛盾すれば `false` を返します。
- `diff(x, y)` は `x` と `y` が同じ集合に属する場合にのみ使えます。
