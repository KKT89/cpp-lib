# Binary Trie

整数の多重集合を管理する二分 Trie 木

## Interface

```cpp
BinaryTrie<T, LOG> bt;                // 空の多重集合を作成 (T は整数型, LOG はビット幅)
bt.reserve(n);                        // n 要素まで追加できる領域を確保
int n = bt.size();                    // 要素数
bt.insert(x);                         // x を追加
bt.erase(x);                          // 集合に含まれる x を 1 つ削除
T x = bt[k];                          // 小さい順に k 番目の値を取得 (0-indexed)
int cnt = bt.count_xor_leq(val, k);   // x XOR val <= k を満たす x の個数
int c = bt.cnt(idx);                  // idx を根とする部分木の要素数 (-1 なら 0)
auto [l, r] = bt.ch(idx);             // idx の 0 側と 1 側の子
int to = bt.ch(idx, bit);             // idx の bit 側の子
```

## Notes

- 要素 `x` と `count_xor_leq(val, k)` の引数には、`T` で表現できる $0$ 以上 $2^{\mathrm{LOG}}$ 未満の整数を指定します。
- `bt[k]` は重複を含めて昇順に並べたときの $k$ 番目の値を返します。添字は $0$ から始まります。
- 根の番号は `0` です。`ch` は子が存在しない場合に `-1` を返します。
- `erase` はノードを解放しないため、子が存在しても、その部分木の要素数が $0$ の場合があります。
