# Union-Find

集合の併合と同一集合への所属判定を行うデータ構造

## Interface

```cpp
UnionFind uf(n);          // 各要素を別々の集合に入れて初期化 (n 要素)
uf.unite(u, v);           // u と v が属する集合を併合
bool b = uf.same(u, v);   // u と v が同じ集合に属するか
int s = uf.size(v);       // v が属する集合の要素数
int r = uf.find(v);       // v の根を取得
```
